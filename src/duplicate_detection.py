
import pandas as pd
from pathlib import Path
from functools import lru_cache
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "github_bug_reports.csv.gz"
INDEX_PATH = BASE_DIR / "data" / "processed" / "duplicate_index.joblib"


def build_index():
    df = pd.read_csv(DATA_PATH)

    texts = df["text"].fillna("").tolist()

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=20000,
        ngram_range=(1, 2)
    )

    vectors = vectorizer.fit_transform(texts)

    return df, vectorizer, vectors


@lru_cache(maxsize=1)
def load_index():
    """Load the prepared index, or build it once for local development."""
    if INDEX_PATH.exists():
        return joblib.load(INDEX_PATH)

    return build_index()


def find_duplicates(new_bug_text, top_n=5):
    """Find the most similar GitHub bug reports."""

    df, vectorizer, vectors = load_index()

    new_vector = vectorizer.transform([new_bug_text])

    similarities = linear_kernel(
        new_vector, vectors
    ).flatten()

    top_indices = similarities.argsort()[::-1][:top_n]

    results = []

    for index in top_indices:

        if similarities[index] >= 0.10:

            results.append({
                "title": df.iloc[index]["title"],
                "repository": df.iloc[index]["repo"],
                "similarity": round(
                    float(similarities[index]) * 100, 2
                )
            })

    return results
