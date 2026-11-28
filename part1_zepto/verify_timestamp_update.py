import csv
import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

OLD_CSV = (
    BASE_DIR / "backup" / "before_timestamp_update"
    / "zepto_products.csv"
)

NEW_CSV = BASE_DIR / "output" / "zepto_products.csv"
COVERAGE_PATH = BASE_DIR / "output" / "coverage_report.json"
MANIFEST_PATH = BASE_DIR / "output" / "capture_timestamps.json"


def read_csv(path):
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)
        return reader.fieldnames, list(reader)


def product_signature(row):
    return tuple(
        sorted(
            (key, value)
            for key, value in row.items()
            if key != "crawled_at"
        )
    )


def main():
    old_columns, old_rows = read_csv(OLD_CSV)
    new_columns, new_rows = read_csv(NEW_CSV)

    if old_columns != new_columns:
        raise AssertionError("CSV columns changed.")

    print("PASS: CSV columns unchanged.")

    if len(old_rows) != len(new_rows):
        raise AssertionError("Product row count changed.")

    print("PASS: Product row count unchanged.")

    old_products = Counter(
        product_signature(row) for row in old_rows
    )

    new_products = Counter(
        product_signature(row) for row in new_rows
    )

    if old_products != new_products:
        raise AssertionError(
            "Non-timestamp product data changed."
        )

    print("PASS: All non-timestamp product data unchanged.")

    manifest = json.loads(
        MANIFEST_PATH.read_text(encoding="utf-8")
    )

    allowed_timestamps = {
        record["crawled_at"]
        for record in manifest["responses"].values()
        if record["status"] == "verified"
    }

    verified_rows = 0
    missing_rows = 0

    for row in new_rows:
        timestamp = row["crawled_at"]

        if not timestamp:
            missing_rows += 1
            continue

        parsed = datetime.fromisoformat(timestamp)

        if parsed.utcoffset() != timedelta(0):
            raise AssertionError("Timestamp is not UTC.")

        if timestamp not in allowed_timestamps:
            raise AssertionError(
                "Timestamp not present in verified manifest."
            )

        verified_rows += 1

    print("PASS: Populated timestamps are verified UTC values.")

    coverage = json.loads(
        COVERAGE_PATH.read_text(encoding="utf-8")
    )

    verified_pages = sum(
        item["verified_timestamp_pages"]
        for item in coverage
    )

    ambiguous_pages = sum(
        item["ambiguous_timestamp_pages"]
        for item in coverage
    )

    missing_pages = sum(
        item["missing_timestamp_pages"]
        for item in coverage
    )

    summary = manifest["summary"]

    if verified_pages != summary["verified_timestamps"]:
        raise AssertionError("Verified page count mismatch.")

    if ambiguous_pages != summary["ambiguous_timestamps"]:
        raise AssertionError("Ambiguous page count mismatch.")

    if missing_pages != summary["timestamps_not_found"]:
        raise AssertionError("Missing page count mismatch.")

    print("PASS: Timestamp coverage matches manifest.")

    print("\n========== FINAL VERIFICATION ==========")
    print("Original product rows:", len(old_rows))
    print("Updated product rows:", len(new_rows))
    print("Verified timestamp rows:", verified_rows)
    print("Unavailable timestamp rows:", missing_rows)
    print("Verified timestamp pages:", verified_pages)
    print("Ambiguous timestamp pages:", ambiguous_pages)
    print("Missing timestamp pages:", missing_pages)

    print(
        "Timestamp row coverage:",
        f"{verified_rows / len(new_rows) * 100:.2f}%"
    )

    print("\nALL VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()