
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "github_issues_dataset.parquet"
)


def analyze_dataset():

    print("=" * 60)
    print("GITHUB ISSUES DATASET - LABEL ANALYSIS")
    print("=" * 60)

    df = pd.read_parquet(DATA_PATH)

    # Analyze severity distribution
    print("\n1. SEVERITY DISTRIBUTION")
    print("-" * 40)
    print(df["severity"].value_counts(dropna=False).to_string())

    # Analyze priority distribution
    print("\n2. PRIORITY DISTRIBUTION")
    print("-" * 40)
    print(df["priority"].value_counts(dropna=False).to_string())

    # Show exact unique labels
    print("\n3. UNIQUE SEVERITY LABELS")
    print("-" * 40)
    print(sorted(df["severity"].dropna().unique()))

    print("\n4. UNIQUE PRIORITY LABELS")
    print("-" * 40)
    print(sorted(df["priority"].dropna().unique()))

    # Analyze label combinations
    print("\n5. SEVERITY AND PRIORITY COMBINATIONS")
    print("-" * 40)
    print(
        pd.crosstab(
            df["severity"],
            df["priority"],
            margins=True
        ).to_string()
    )

    # Check duplicate records
    print("\n6. DUPLICATE CHECK")
    print("-" * 40)
    print("Duplicate IDs:", df["id"].duplicated().sum())
    print("Duplicate titles:", df["title"].duplicated().sum())

    # Check missing values
    print("\n7. MISSING VALUES")
    print("-" * 40)
    print(df[["title", "body", "priority", "severity"]].isnull().sum())

    # Check description lengths
    print("\n8. TEXT LENGTH")
    print("-" * 40)

    df["body"] = df["body"].fillna("")
    df["combined_text"] = (
        df["title"].fillna("") + " " + df["body"]
    )

    print(df["combined_text"].str.len().describe())

    print("\n" + "=" * 60)
    print("DATASET LABEL ANALYSIS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    analyze_dataset()
