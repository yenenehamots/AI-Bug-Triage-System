import joblib

from src.duplicate_detection import INDEX_PATH, build_index


def main():
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(build_index(), INDEX_PATH, compress=1)
    print(f"Duplicate detection index saved to {INDEX_PATH}")


if __name__ == "__main__":
    main()
