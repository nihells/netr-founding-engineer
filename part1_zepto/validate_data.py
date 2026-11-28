import csv
from pathlib import Path
from collections import Counter, defaultdict


BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "output" / "zepto_products.csv"

with CSV_FILE.open(
    "r", encoding="utf-8-sig", newline=""
) as file:
    rows = list(csv.DictReader(file))

locality_counts = Counter()
locality_stores = defaultdict(Counter)
store_localities = defaultdict(set)
combinations = defaultdict(list)
brand_products = []

for row in rows:
    locality = row["locality"]
    keyword = row["keyword"]
    store_id = row["store_id"]

    locality_counts[locality] += 1

    if store_id:
        locality_stores[locality][store_id] += 1
        store_localities[store_id].add(locality)

    combinations[(locality, keyword)].append(row)

    if row["brand"].strip().casefold() == "the whole truth":
        brand_products.append(row)


print("\n========== LOCALITY SUMMARY ==========")

for locality, count in sorted(locality_counts.items()):
    print(f"\nLocality: {locality}")
    print("Product records:", count)
    print("Unique stores:", len(locality_stores[locality]))

    for store_id, products in locality_stores[locality].items():
        print(f"  {store_id}: {products} records")


print("\n========== SHARED STORES ==========")

shared_stores = 0

for store_id, localities in store_localities.items():
    if len(localities) > 1:
        shared_stores += 1
        print(store_id, ":", ", ".join(sorted(localities)))

if shared_stores == 0:
    print("No store IDs shared across localities.")


print("\n========== KEYWORD COVERAGE ==========")

expected_keywords = {
    "protein bar",
    "peanut butter",
    "greek yogurt",
    "cold coffee",
    "energy drink",
    "dark chocolate",
    "muesli",
    "ice cream",
    "chips",
    "paneer",
}

expected_localities = {
    "Koramangala 5th Block",
    "Whitefield ITPL Main Road",
    "Yelahanka New Town",
}

for locality in sorted(expected_localities):
    captured = {
        keyword
        for loc, keyword in combinations
        if loc == locality
    }

    missing = expected_keywords - captured

    print(f"\n{locality}:")
    print("Keywords captured:", len(captured & expected_keywords))
    print("Missing keywords:", sorted(missing))


print("\n========== THE WHOLE TRUTH ==========")

for row in brand_products:
    print(
        f"{row['locality']} | "
        f"{row['keyword']} | "
        f"{row['product']} | "
        f"Position: {row['position'] or 'Unknown'} | "
        f"Price: Rs.{row['price']} | "
        f"In stock: {row['in stock']} | "
        f"Store: {row['store_id']}"
    )


print("\n========== DATA QUALITY ==========")

for column in [
    "position",
    "product",
    "brand",
    "sponsored",
    "price",
    "in stock",
    "units available",
    "store_id",
    "crawled_at",
]:
    missing = sum(
        not row.get(column, "").strip()
        for row in rows
    )

    print(f"{column}: {missing} missing values")


print("\n========== FINAL SUMMARY ==========")
print("Total records:", len(rows))
print("Search combinations:", len(combinations))
print("Unique stores:", len(store_localities))
print("Shared stores:", shared_stores)
print("The Whole Truth records:", len(brand_products))