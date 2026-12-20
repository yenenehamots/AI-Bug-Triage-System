
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "github_bug_reports.csv.gz"
INDEX_PATH = BASE_DIR / "data" / "processed" / "duplicate_index.joblib"


def build_index():

    print("Reading a limited dataset...")

    df = pd.read_csv(
        DATA_PATH,
        usecols=["text", "title", "repo"],
        nrows=15000
    )

    df = df.fillna("")
    df = df.drop_duplicates(subset=["text"])

    print("Preparing text data...")

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=5000,
        ngram_range=(1, 2),
        dtype=np.float32
    )

    vectors = vectorizer.fit_transform(df["text"])

    print("Saving compact duplicate index...")

    joblib.dump(
        (df, vectorizer, vectors),
        INDEX_PATH,
        compress=3
    )

    print("Index created successfully!")
    print("Number of bug reports:", len(df))
    print("Saved to:", INDEX_PATH)


if __name__ == "__main__":
    build_index()
