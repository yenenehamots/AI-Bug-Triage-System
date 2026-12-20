
from duplicate_detection import find_duplicates

new_bug = """
The application crashes when users try to log in.
After entering their password, the login page stops responding.
"""

results = find_duplicates(new_bug)

print("=" * 50)
print("DUPLICATE BUG DETECTION RESULTS")
print("=" * 50)

if results:

    for bug in results:
        print("\nTitle:", bug["title"])
        print("Repository:", bug["repository"])
        print("Similarity:", str(bug["similarity"]) + "%")

else:
    print("No similar bug reports found.")
