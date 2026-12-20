
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "github_issues_dataset.parquet"
)


def check_label_quality():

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

    labels = bug_reports["labels"].fillna("").str.lower()

    print("=" * 60)
    print("ORIGINAL LABEL QUALITY CHECK")
    print("=" * 60)

    patterns = {
        "Severity S1": r"sev:s1",
        "Severity S2": r"sev:s2",
        "Severity S3": r"sev:s3",
        "Severity S4": r"sev:s4",
        "Priority High": r"p-high|priority-high",
        "Priority Medium": r"p-medium|priority-medium",
        "Priority Low": r"p-low|priority-low"
    }

    for name, pattern in patterns.items():

        matching = bug_reports[
            labels.str.contains(pattern, regex=True)
        ]

        print(f"\n{name}: {len(matching):,} reports")

        if len(matching) > 0:

            print(
                matching["severity"]
                .value_counts()
                .to_string()
            )

            print(
                matching["priority"]
                .value_counts()
                .to_string()
            )

    print("\n" + "=" * 60)
    print("LABEL QUALITY CHECK COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    check_label_quality()
