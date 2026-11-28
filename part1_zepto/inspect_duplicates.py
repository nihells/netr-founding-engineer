import json
from pathlib import Path
from collections import defaultdict


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw_responses"

files = sorted(
    RAW_DIR.glob("whitefield_chips_page_*.json")
)

positions = defaultdict(list)

for path in files:
    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    page = data.get("currentPage")

    print("\nPage:", page)
    print("Reported count:", data.get("pageProductCount"))

    page_positions = []
    recommendation_section = False

    for widget in data.get("layout", []):
        widget_name = widget.get("widgetName", "")

        if widget_name in (
            "SPACER_More to Explore",
            "RELATED_PRODUCT_WIDGET",
        ):
            recommendation_section = True

        if recommendation_section:
            continue

        if widget.get("widgetId") != "PRODUCT_GRID":
            continue

        if not widget_name.startswith("SEARCHED_PRODUCTS_"):
            continue

        items = widget["data"]["resolver"]["data"]["items"]

        for item in items:
            response = item["productResponse"]
            product = response["product"]

            position = item.get("position")

            if not isinstance(position, int):
                continue

            page_positions.append(position)

            positions[position].append({
                "page": page,
                "widget": widget_name,
                "index": item.get("index"),
                "product": product.get("name"),
                "brand": product.get("brand"),
                "store_id": response.get("storeId"),
            })

    print("Positions:", page_positions)


print("\n========== DUPLICATE POSITIONS ==========")

duplicates = {
    position: products
    for position, products in positions.items()
    if len(products) > 1
}

for position, products in sorted(duplicates.items()):
    print("\nDuplicate position:", position)

    for product in products:
        print(product)

print("\n========== SUMMARY ==========")
print("Pages inspected:", len(files))
print("Total ranked rows:", sum(
    len(products) for products in positions.values()
))
print("Unique positions:", len(positions))
print("Duplicate positions:", len(duplicates))