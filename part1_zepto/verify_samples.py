import json
import re
from pathlib import Path

from parser import parse_products, LOCALITIES
from sanitize_samples import sanitize_response


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw_responses"
SAMPLE_DIR = BASE_DIR / "sample_responses"

ALLOWED_KEYS = {
    "pageProductCount",
    "totalProductCount",
    "currentPage",
    "hasReachedEnd",
    "isProductGridEnabled",
    "layout",
    "widgetId",
    "widgetName",
    "data",
    "resolver",
    "items",
    "position",
    "productResponse",
    "sellingPrice",
    "availableQuantity",
    "outOfStock",
    "storeId",
    "product",
    "name",
    "brand",
    "meta",
    "is_fly_wheel_ad",
}

SENSITIVE_PATTERNS = [
    r"(?i)bearer\s+[a-z0-9._-]+",
    r"(?i)[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
    r"(?i)eyJ[a-z0-9_-]+\.[a-z0-9_-]+\.[a-z0-9_-]+",
]


def inspect_fields(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key not in ALLOWED_KEYS:
                raise AssertionError(
                    f"Unexpected field: {key}"
                )

            inspect_fields(item)

    elif isinstance(value, list):
        for item in value:
            inspect_fields(item)

    elif isinstance(value, str):
        for pattern in SENSITIVE_PATTERNS:
            if re.search(pattern, value):
                raise AssertionError(
                    "Potential sensitive value detected."
                )


def main():
    files = sorted(SAMPLE_DIR.glob("*.json"))

    if len(files) != 3:
        raise AssertionError(
            f"Expected 3 samples, found {len(files)}."
        )

    total_products = 0

    for path in files:
        original = json.loads(
            (RAW_DIR / path.name).read_text(
                encoding="utf-8"
            )
        )

        sample = json.loads(
            path.read_text(encoding="utf-8")
        )

        locality_key = path.stem.split("_", 1)[0]
        locality = LOCALITIES[locality_key]

        original_rows, _ = parse_products(
            original,
            locality,
            "peanut butter",
            "",
        )

        sample_rows, _ = parse_products(
            sample,
            locality,
            "peanut butter",
            "",
        )

        if original_rows != sample_rows:
            raise AssertionError(
                f"Product data changed: {path.name}"
            )

        expected_sample, _ = sanitize_response(
            original
        )

        if sample != expected_sample:
            raise AssertionError(
                f"Sample content mismatch: {path.name}"
            )

        inspect_fields(sample)

        total_products += len(sample_rows)

        print("\nFile:", path.name)
        print("PASS: Product data preserved.")
        print("PASS: Sanitized structure verified.")
        print("PASS: Allowed fields only.")
        print("PASS: Basic sensitive-value scan.")
        print("Products verified:", len(sample_rows))

    if total_products != 87:
        raise AssertionError(
            "Unexpected total product count."
        )

    print("\n========== FINAL SAMPLE VERIFICATION ==========")
    print("Sample files:", len(files))
    print("Products verified:", total_products)
    print("ALL SAMPLE VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()