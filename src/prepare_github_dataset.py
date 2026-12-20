
import pandas as pd
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "github_issues_dataset.parquet"
)

OUTPUT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "github_bug_reports.csv"
)


def prepare_github_dataset():

    print("=" * 60)
    print("PREPARING GITHUB BUG REPORT DATASET")
    print("=" * 60)

    # 1. Load the original dataset
    df = pd.read_parquet(INPUT_PATH)

    print("\nOriginal records:", len(df))

    # 2. Identify reports with bug-related labels
    labels = df["labels"].fillna("").astype(str).str.lower()

    bug_pattern = (
        r"(?<![a-z])bugs?(?![a-z])|"
        r"(?<![a-z])defects?(?![a-z])|"
        r"(?<![a-z])crashes?(?![a-z])|"
        r"(?<![a-z])regressions?(?![a-z])"
    )

    df = df[
        labels.str.contains(bug_pattern, regex=True)
    ].copy()

    print("Matching bug reports:", len(df))

    # 3. Handle missing text
    df["title"] = df["title"].fillna("").astype(str)
    df["body"] = df["body"].fillna("").astype(str)
    df["labels"] = df["labels"].fillna("").astype(str)

    # 4. Remove reports without a title
    df = df[df["title"].str.strip() != ""].copy()

    # 5. Create combined text
    df["text"] = (
        df["title"].str.strip()
        + "\n\n"
        + df["body"].str.strip()
    )

    # Normalize excessive whitespace
    df["text"] = df["text"].apply(
        lambda value: re.sub(r"\s+", " ", value).strip()
    )

    # Limit text length for manageable TF-IDF processing
    df["text"] = df["text"].str.slice(0, 4000)

    # 6. Remove duplicate titles within the same repository
    df["normalized_title"] = (
        df["title"]
        .str.lower()
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

    before = len(df)

    df = df.drop_duplicates(
        subset=["repo", "normalized_title"]
    ).copy()

    print("Duplicate title records removed:", before - len(df))

    # 7. Keep required columns
    df = df[
        [
            "id",
            "repo",
            "title",
            "body",
            "labels",
            "text",
            "severity",
            "priority"
        ]
    ]

    # 8. Save prepared dataset
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nFINAL DATASET SUMMARY")
    print("-" * 45)

    print("Total prepared reports:", len(df))

    print("\nSeverity distribution:")
    print(df["severity"].value_counts().to_string())

    print("\nPriority distribution:")
    print(df["priority"].value_counts().to_string())

    print("\nSaved to:")
    print(OUTPUT_PATH)

    print("\n" + "=" * 60)
    print("DATASET PREPARATION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    prepare_github_dataset()
