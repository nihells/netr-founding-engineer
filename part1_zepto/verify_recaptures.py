import json
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent

OLD_DIR = BASE_DIR / "raw_responses"
NEW_DIR = BASE_DIR / "recaptured_responses"

SEARCHES = {
    "whitefield_greek_yogurt": "e58fff62",
    "whitefield_peanut_butter": "e58fff62",
    "whitefield_protein_bar": "e58fff62",
    "yelahanka_protein_bar": "99949ff5",
}


def inspect_search(folder, search):
    files = sorted(folder.glob(f"{search}_page_*.json"))

    stores = Counter()
    pages = []
    reached_end = False
    total_products = 0

    for file in files:
        with file.open(encoding="utf-8") as f:
            data = json.load(f)

        pages.append(data.get("currentPage"))

        if data.get("hasReachedEnd") is True:
            reached_end = True

        for widget in data.get("layout", []):
            widget_data = widget.get("data") or {}
            resolver = widget_data.get("resolver") or {}
            resolver_data = resolver.get("data") or {}
            items = resolver_data.get("items") or []

            for item in items:
                response = item.get("productResponse") or {}

                if not response.get("product"):
                    continue

                store_id = response.get("storeId")

                if store_id:
                    stores[store_id] += 1
                    total_products += 1

    return {
        "pages": pages,
        "stores": stores,
        "total_products": total_products,
        "reached_end": reached_end,
    }


def print_result(label, result):
    print(f"\n{label}")
    print(f"Pages: {result['pages']}")
    print(f"Product items: {result['total_products']}")
    print(f"Reached end: {result['reached_end']}")

    for store, count in result["stores"].most_common():
        print(f"  {store}: {count} records")


def main():
    print("========== RECAPTURE VERIFICATION ==========")

    for search, expected_prefix in SEARCHES.items():
        print(f"\n{'=' * 60}")
        print(f"Search: {search}")
        print(f"Expected primary store prefix: {expected_prefix}")

        old = inspect_search(OLD_DIR, search)
        new = inspect_search(NEW_DIR, search)

        print_result("OLD CAPTURE", old)
        print_result("NEW CAPTURE", new)

        expected_count = sum(
            count
            for store, count in new["stores"].items()
            if store.startswith(expected_prefix)
        )

        total = new["total_products"]

        percentage = (
            expected_count / total * 100
            if total else 0
        )

        print(f"\nExpected primary store records: {expected_count}")
        print(f"Expected primary store percentage: {percentage:.2f}%")

        if not total:
            print("STATUS: NO PRODUCT DATA")

        elif not new["reached_end"]:
            print("STATUS: PAGINATION INCOMPLETE")

        elif percentage >= 50:
            print("STATUS: EXPECTED STORE IS MAJORITY")

        else:
            print("STATUS: NEEDS FURTHER VERIFICATION")

    print("\n========== VERIFICATION FINISHED ==========")


if __name__ == "__main__":
    main()