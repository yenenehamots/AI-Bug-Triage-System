
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "github_issues_dataset.parquet"
)


def inspect_examples():

    print("=" * 65)
    print("GITHUB ISSUE LABEL EXAMPLES")
    print("=" * 65)

    df = pd.read_parquet(DATA_PATH)

    # Show examples from each severity category
    print("\n1. EXAMPLES BY SEVERITY")

    for label in sorted(df["severity"].dropna().unique()):

        print("\nSEVERITY:", label)
        print("-" * 50)

        examples = df[df["severity"] == label].sample(
            n=min(3, len(df[df["severity"] == label])),
            random_state=42
        )

        for _, row in examples.iterrows():
            print("Repository:", row["repo"])
            print("Title:", row["title"])
            print("Priority:", row["priority"])
            print("Description:", str(row["body"])[:300])
            print()

    # Show examples from each priority category
    print("\n2. EXAMPLES BY PRIORITY")

    for label in sorted(df["priority"].dropna().unique()):

        print("\nPRIORITY:", label)
        print("-" * 50)

        examples = df[df["priority"] == label].sample(
            n=min(3, len(df[df["priority"] == label])),
            random_state=42
        )

        for _, row in examples.iterrows():
            print("Repository:", row["repo"])
            print("Title:", row["title"])
            print("Severity:", row["severity"])
            print("Description:", str(row["body"])[:300])
            print()

    # Show repository distribution
    print("\n3. TOP 10 REPOSITORIES")
    print("-" * 50)

    print(
        df["repo"].value_counts().head(10).to_string()
    )

    print("\n" + "=" * 65)
    print("LABEL EXAMPLE INSPECTION COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    inspect_examples()
