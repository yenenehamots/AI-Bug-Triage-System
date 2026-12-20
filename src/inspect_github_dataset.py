
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "github_issues_dataset.parquet"
)


def inspect_dataset():

    print("=" * 60)
    print("GITHUB ISSUES DATASET INSPECTION")
    print("=" * 60)

    print("\nLoading dataset...")

    df = pd.read_parquet(DATA_PATH)

    print("\nDATASET SIZE")
    print("-" * 40)
    print("Total records:", len(df))
    print("Total columns:", len(df.columns))

    print("\nCOLUMN NAMES")
    print("-" * 40)

    for column in df.columns:
        print(column)

    print("\nDATA TYPES")
    print("-" * 40)
    print(df.dtypes.to_string())

    print("\nMISSING VALUES")
    print("-" * 40)
    print(df.isnull().sum().to_string())

    print("\nFIRST 5 RECORDS")
    print("-" * 40)
    print(df.head().to_string())

    print("\n" + "=" * 60)
    print("DATASET INSPECTION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    inspect_dataset()
