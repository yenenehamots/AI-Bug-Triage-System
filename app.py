
from flask import Flask, render_template, request, redirect, url_for, flash
from pathlib import Path
import joblib

from src.database import get_connection, initialize_database
from src.duplicate_detection import find_duplicates


# Project paths
BASE_DIR = Path(__file__).resolve().parent

SEVERITY_PATH = BASE_DIR / "models" / "severity_model.pkl"
PRIORITY_PATH = BASE_DIR / "models" / "priority_model.pkl"


# Load trained ML models
severity_model = joblib.load(SEVERITY_PATH)
priority_model = joblib.load(PRIORITY_PATH)


# Create Flask application
app = Flask(__name__)
app.secret_key = "bug-triage-development-key"


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------
@app.route("/")
def home():

    connection = get_connection()

    total_bugs = connection.execute(
        "SELECT COUNT(*) FROM bugs"
    ).fetchone()[0]

    severity_data = connection.execute(
        """
        SELECT severity, COUNT(*)
        FROM bugs
        GROUP BY severity
        """
    ).fetchall()

    priority_data = connection.execute(
        """
        SELECT priority, COUNT(*)
        FROM bugs
        GROUP BY priority
        """
    ).fetchall()

    daily_data = connection.execute(
        """
        SELECT DATE(created_at), COUNT(*)
        FROM bugs
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at) ASC
        LIMIT 7
        """
    ).fetchall()

    critical_bugs = connection.execute(
        "SELECT COUNT(*) FROM bugs WHERE LOWER(severity) = 'critical'"
    ).fetchone()[0]

    high_priority = connection.execute(
        "SELECT COUNT(*) FROM bugs WHERE LOWER(priority) = 'high'"
    ).fetchone()[0]

    recent_bugs = connection.execute(
        "SELECT * FROM bugs ORDER BY id DESC LIMIT 5"
    ).fetchall()

    connection.close()

    severity_labels = [row[0] for row in severity_data]
    severity_values = [row[1] for row in severity_data]

    priority_labels = [row[0] for row in priority_data]
    priority_values = [row[1] for row in priority_data]

    daily_labels = [row[0] for row in daily_data]
    daily_values = [row[1] for row in daily_data]

    return render_template(
        "index.html",
        total_bugs=total_bugs,
        critical_bugs=critical_bugs,
        high_priority=high_priority,
        severity_labels=severity_labels,
        severity_values=severity_values,
        priority_labels=priority_labels,
        priority_values=priority_values,
        daily_labels=daily_labels,
        daily_values=daily_values,
        recent_bugs=recent_bugs
    )


# --------------------------------------------------
# AI ANALYTICS
# --------------------------------------------------
@app.route("/analytics")
def analytics():

    connection = get_connection()

    # Severity distribution
    severity_data = connection.execute(
        """
        SELECT severity, COUNT(*)
        FROM bugs
        GROUP BY severity
        """
    ).fetchall()

    # Priority distribution
    priority_data = connection.execute(
        """
        SELECT priority, COUNT(*)
        FROM bugs
        GROUP BY priority
        """
    ).fetchall()

    # Total submitted bugs
    total_bugs = connection.execute(
        "SELECT COUNT(*) FROM bugs"
    ).fetchone()[0]

    # Total possible duplicate matches
    total_duplicate_matches = connection.execute(
        "SELECT COUNT(*) FROM duplicate_matches"
    ).fetchone()[0]

    # Latest duplicate matches
    duplicate_matches = connection.execute(
        """
        SELECT
            bugs.title AS submitted_title,
            duplicate_matches.matched_title,
            duplicate_matches.repository,
            duplicate_matches.similarity,
            duplicate_matches.created_at
        FROM duplicate_matches
        JOIN bugs ON bugs.id = duplicate_matches.bug_id
        ORDER BY duplicate_matches.id DESC
        LIMIT 10
        """
    ).fetchall()

    # Recent AI predictions
    recent_predictions = connection.execute(
        """
        SELECT id, title, severity, priority, created_at
        FROM bugs
        ORDER BY id DESC
        LIMIT 10
        """
    ).fetchall()

    connection.close()

    return render_template(
        "analytics.html",
        severity_data=severity_data,
        priority_data=priority_data,
        total_bugs=total_bugs,
        total_duplicate_matches=total_duplicate_matches,
        duplicate_matches=duplicate_matches,
        recent_predictions=recent_predictions
    )


# --------------------------------------------------
# SUBMIT A NEW BUG REPORT
# --------------------------------------------------
@app.route("/submit", methods=["GET", "POST"])
def submit_bug():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        if not title or not description:
            flash("Please enter both title and description.", "error")
            return redirect(url_for("submit_bug"))

        bug_text = title + " " + description

        # Persist first so optional ML/index failures cannot discard a report.
        connection = get_connection()
        try:
            cursor = connection.execute(
                """
                INSERT INTO bugs (title, description)
                VALUES (?, ?)
                """,
                (title, description)
            )
            new_bug_id = cursor.lastrowid
            connection.commit()
        finally:
            connection.close()

        severity = "Not predicted"
        priority = "Not predicted"
        try:
            severity = str(severity_model.predict([bug_text])[0])
            priority = str(priority_model.predict([bug_text])[0]).capitalize()
            connection = get_connection()
            try:
                connection.execute(
                    "UPDATE bugs SET severity = ?, priority = ? WHERE id = ?",
                    (severity, priority, new_bug_id)
                )
                connection.commit()
            finally:
                connection.close()
        except Exception:
            app.logger.exception("Could not predict bug severity/priority")

        # Similarity detection is optional; a missing deployment index must not
        # prevent the submitted report from being saved.
        try:
            duplicates = find_duplicates(bug_text, top_n=3)
        except Exception:
            app.logger.exception("Could not find duplicate bug reports")
            duplicates = []

        if duplicates:
            connection = get_connection()
            try:
                for bug in duplicates:
                    connection.execute(
                        """
                        INSERT INTO duplicate_matches
                        (bug_id, matched_title, repository, similarity)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            new_bug_id,
                            bug["title"],
                            bug["repository"],
                            bug["similarity"]
                        )
                    )
                connection.commit()
            except Exception:
                connection.rollback()
                app.logger.exception("Could not save duplicate matches")
            finally:
                connection.close()

        # Display prediction result
        flash(
            f"Bug submitted! Predicted Severity: {severity} | "
            f"Predicted Priority: {priority}",
            "success"
        )

        # Display duplicate suggestions
        if duplicates:

            flash("Possible similar bug reports:", "info")

            for bug in duplicates:

                flash(
                    f"{bug['title']} "
                    f"({bug['similarity']}% similarity)",
                    "info"
                )

        else:
            flash("No similar bug reports found.", "info")

        return redirect(url_for("view_bugs"))

    return render_template("submit_bug.html")


# --------------------------------------------------
# DISPLAY ALL BUG REPORTS
# --------------------------------------------------
@app.route("/bugs")
def view_bugs():

    connection = get_connection()

    bugs = connection.execute(
        "SELECT * FROM bugs ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return render_template("bugs.html", bugs=bugs)


# --------------------------------------------------
# START APPLICATION
# --------------------------------------------------
initialize_database()

if __name__ == "__main__":
    app.run(debug=True)