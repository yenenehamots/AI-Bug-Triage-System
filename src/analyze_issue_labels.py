
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw" / "github_issues_dataset.parquet"


def analyze_label_relationship():

    df = pd.read_parquet(DATA_PATH)

    labels = df["labels"].fillna("").str.lower()

    bug_pattern = (
        r"(?<![a-z])bugs?(?![a-z])|"
        r"(?<![a-z])defects?(?![a-z])|"
        r"(?<![a-z])crashes?(?![a-z])|"
        r"(?<![a-z])regressions?(?![a-z])"
    )

    bug_reports = df[
        labels.str.contains(bug_pattern, regex=True)
    ].copy()

    print("=" * 60)
    print("SEVERITY AND PRIORITY RELATIONSHIP")
    print("=" * 60)

    print("\n1. SEVERITY VS PRIORITY")
    print("-" * 45)

    print(
        pd.crosstab(
            bug_reports["severity"],
            bug_reports["priority"],
            margins=True
        ).to_string()
    )

    print("\n2. PRIORITY PERCENTAGES WITHIN EACH SEVERITY")
    print("-" * 45)

    percentages = pd.crosstab(
        bug_reports["severity"],
        bug_reports["priority"],
        normalize="index"
    ) * 100

    print(percentages.round(2).to_string())

    print("\n3. SEVERITY AND PRIORITY COMBINATIONS")
    print("-" * 45)

    print(
        bug_reports.groupby(
            ["severity", "priority"]
        ).size().sort_values(ascending=False).to_string()
    )

    print("\n" + "=" * 60)
    print("RELATIONSHIP ANALYSIS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    analyze_label_relationship()
