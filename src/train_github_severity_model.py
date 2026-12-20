
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "github_bug_reports.csv"
MODEL_PATH = BASE_DIR / "models" / "severity_model.pkl"


def train_severity_model():

    print("=" * 60)
    print("GITHUB SEVERITY MODEL TRAINING")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH)

    X = df["text"].fillna("")
    y = df["severity"]

    print("\nTotal reports:", len(df))
    print("\nSeverity distribution:")
    print(y.value_counts().to_string())

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print("\nTraining records:", len(X_train))
    print("Testing records:", len(X_test))

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                max_features=20000,
                ngram_range=(1, 2),
                min_df=2,
                sublinear_tf=True,
                stop_words="english"
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    print("\nTraining model...")

    model.fit(X_train, y_train)

    print("\nTesting model...")

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("\nMODEL RESULTS")
    print("=" * 60)

    print(f"\nAccuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)")

    print("\nCLASSIFICATION REPORT")
    print("-" * 60)

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("\nCONFUSION MATRIX")
    print("-" * 60)

    print(confusion_matrix(
        y_test,
        predictions,
        labels=["Critical", "Major", "Minor"]
    ))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    print("\nModel saved to:")
    print(MODEL_PATH)

    print("\n" + "=" * 60)
    print("SEVERITY MODEL TRAINING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    train_severity_model()
