import json
import re
from collections import Counter, defaultdict
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw_responses"

PATTERN = re.compile(
    r"sponsor|advert|promotion|fly.?wheel|"
    r"campaign|paid|organic|ad.?type|"
    r"^is.?ad$|^ad$|ad.?label|ad.?id",
    re.IGNORECASE,
)

field_counts = Counter()
field_values = defaultdict(Counter)
field_files = defaultdict(set)


def inspect(data, filename, path=""):
    if isinstance(data, dict):
        for key, value in data.items():
            current_path = (
                f"{path}.{key}" if path else key
            )

            if PATTERN.search(key):
                field_counts[current_path] += 1
                field_files[current_path].add(filename)

                if isinstance(value, bool):
                    label = str(value)

                elif value is None:
                    label = "null"

                elif isinstance(value, (int, float)):
                    label = "<numeric value>"

                elif isinstance(value, str):
                    label = "<string value>"

                elif isinstance(value, list):
                    label = "<list>"

                else:
                    label = "<object>"

                field_values[current_path][label] += 1

            inspect(value, filename, current_path)

    elif isinstance(data, list):
        for item in data:
            inspect(item, filename, f"{path}[]")


def main():
    files = sorted(RAW_DIR.glob("*.json"))

    print("Inspecting local API responses...")
    print("Response files:", len(files))

    for file in files:
        data = json.loads(
            file.read_text(encoding="utf-8")
        )

        inspect(data, file.name)

    print("\n========== ADVERTISING FIELD AUDIT ==========")

    for path, count in field_counts.most_common():
        print("\nField:", path)
        print("Occurrences:", count)
        print("Files:", len(field_files[path]))
        print("Value types:", dict(field_values[path]))

    print("\n========== SUMMARY ==========")
    print("Files inspected:", len(files))
    print("Candidate fields:", len(field_counts))
    print("No API requests made.")
    print("Original data unchanged.")


if __name__ == "__main__":
    main()