
from pathlib import Path
from functools import lru_cache

import joblib
from sklearn.metrics.pairwise import linear_kernel

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_PATH = BASE_DIR / "data" / "processed" / "duplicate_index.joblib"


@lru_cache(maxsize=1)
def load_index():
    """Load the prepared duplicate detection index."""

    if not INDEX_PATH.exists():
        print("WARNING: Duplicate detection index not found.")
        return None

    return joblib.load(INDEX_PATH)


def find_duplicates(new_bug_text, top_n=5):
    """Find similar GitHub bug reports."""

    index_data = load_index()

    if index_data is None:
        return []

    df, vectorizer, vectors = index_data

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
