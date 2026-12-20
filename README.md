# AI-Powered Bug Triage and Duplicate Issue Detector

## 1. Project Overview

The AI-Powered Bug Triage and Duplicate Issue Detector is a web-based application designed to help software development teams manage bug reports.

The system uses machine learning and text similarity techniques to predict bug severity, estimate priority, and identify potentially similar bug reports.

## 2. Project Objectives

- Automatically classify bug severity.
- Predict bug priority.
- Identify potentially similar bug reports.
- Store submitted bug reports in a database.
- Provide a simple interface for bug submission and management.

## 3. Technologies Used

- **Python:** Main programming language.
- **Flask:** Web application framework.
- **Pandas and NumPy:** Data processing.
- **Scikit-learn:** Machine learning and text similarity.
- **SQLite:** Database management.
- **Joblib:** Saving and loading trained models.
- **HTML/CSS:** Web interface.

## 4. Machine Learning Models

The project uses two trained classification models:

- **Severity Model:** Predicts whether a bug is Critical, Major, or Minor.
- **Priority Model:** Predicts whether a bug has Low, Medium, or High priority.

TF-IDF and Logistic Regression are used for text-based classification.

## 5. Duplicate Issue Detection

The system uses TF-IDF vectorization and cosine similarity to compare a newly submitted bug report with existing reports.

It displays potentially similar reports to help users identify possible duplicates. Similarity scores do not confirm actual duplicates.

## 6. Dataset

The project uses a GitHub issues dataset containing bug reports and related information.

The dataset is processed and prepared before training the machine learning models.

## 7. Main Features

1. Submit new bug reports.
2. Predict bug severity.
3. Predict bug priority.
4. Identify potentially similar reports.
5. Save bug reports in SQLite.
6. View submitted bug reports.

## 8. Project Structure

```text
AI-Bug-Triage-System/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── models/
│   ├── severity_model.pkl
│   └── priority_model.pkl
├── src/
├── static/
├── templates/
├── tests/
├── app.py
├── bug_triage.db
├── requirements.txt
└── README.md
```

## 9. Installation and Execution

1. Install Python.
2. Open the project directory in PowerShell.
3. Create and activate a virtual environment.
4. Install the required libraries:

```bash
pip install -r requirements.txt
```

5. Start the application:

```bash
python app.py
```

6. Open the application in a web browser:

```text
http://127.0.0.1:5000
```

## 10. Deploying on Render

Set the web service build command to:

```bash
pip install -r requirements.txt && python -m src.build_duplicate_index
```

Set the start command to:

```bash
gunicorn app:app
```

The build command prepares the duplicate-detection index before the service starts, avoiding a long delay on the first bug submission.

## 11. Conclusion

The project demonstrates how machine learning and text similarity techniques can support software bug management. It provides automated predictions and similarity suggestions to help development teams organize and review bug reports.