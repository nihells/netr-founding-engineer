import csv
from pathlib import Path
from collections import defaultdict, Counter


BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "output" / "zepto_products.csv"

with CSV_FILE.open(
    "r", encoding="utf-8-sig", newline=""
) as file:
    rows = list(csv.DictReader(file))

groups = defaultdict(Counter)

for row in rows:
    key = (row["locality"], row["keyword"])
    groups[key][row["store_id"]] += 1


print("\n========== STORE IDS BY KEYWORD ==========")

previous_locality = None

for (locality, keyword), stores in sorted(groups.items()):

    if locality != previous_locality:
        print(f"\n========== {locality} ==========")
        previous_locality = locality

    print(f"\nKeyword: {keyword}")
    print("Total records:", sum(stores.values()))

    for store_id, count in stores.most_common():
        print(f"  {store_id}: {count} records")


print("\n========== CROSS-LOCALITY COMPARISON ==========")

keywords = sorted({
    row["keyword"] for row in rows
})

localities = sorted({
    row["locality"] for row in rows
})

for keyword in keywords:
    print(f"\nKeyword: {keyword}")

    for locality in localities:
        stores = groups.get((locality, keyword))

        if stores:
            dominant_store, count = stores.most_common(1)[0]

            print(
                f"  {locality}: "
                f"{dominant_store} "
                f"({count}/{sum(stores.values())})"
            )

print("\n========== VERIFICATION FINISHED ==========")