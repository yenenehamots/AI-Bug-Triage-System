
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "github_bug_reports.csv"
)


def check_training_data():

    print("=" * 60)
    print("GITHUB TRAINING DATA QUALITY CHECK")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH)

    print("\n1. DATASET INFORMATION")
    print("-" * 45)

    print("Total records:", len(df))
    print("Total columns:", len(df.columns))
    print("Columns:", list(df.columns))

    print("\n2. MISSING VALUES")
    print("-" * 45)

    print(df.isnull().sum().to_string())

    print("\n3. EMPTY TEXT REPORTS")
    print("-" * 45)

    empty_text = (
        df["text"].fillna("").str.strip() == ""
    ).sum()

    print("Empty text records:", empty_text)

    print("\n4. DUPLICATE TEXT")
    print("-" * 45)

    print(
        "Duplicate text records:",
        df["text"].duplicated().sum()
    )

    print("\n5. SEVERITY DISTRIBUTION")
    print("-" * 45)

    print(df["severity"].value_counts().to_string())

    print("\n6. PRIORITY DISTRIBUTION")
    print("-" * 45)

    print(df["priority"].value_counts().to_string())

    print("\n7. TEXT LENGTH")
    print("-" * 45)

    print(df["text"].str.len().describe().round(2).to_string())

    print("\n" + "=" * 60)
    print("DATA QUALITY CHECK COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    check_training_data()
