import json
from pathlib import Path


RAW_DIR = Path(__file__).resolve().parent / "raw_responses"

all_positions = []

for path in sorted(
    RAW_DIR.glob("koramangala_protein_bar_page_*.json")
):
    data = json.loads(path.read_text(encoding="utf-8"))

    print("\n" + "=" * 50)
    print("Page:", data.get("currentPage"))
    print("Reported page count:", data.get("pageProductCount"))
    print("Reported total:", data.get("totalProductCount"))
    print("Reached end:", data.get("hasReachedEnd"))
    print("Next page:", data.get("nextPageParams"))

    positions = []

    for widget in data.get("layout", []):
        name = widget.get("widgetName", "")
        widget_id = widget.get("widgetId", "")

        print("Widget:", name, "| Type:", widget_id)

        if widget_id != "PRODUCT_GRID":
            continue

        items = (
            widget.get("data", {})
            .get("resolver", {})
            .get("data", {})
            .get("items", [])
        )

        widget_positions = [
            item.get("position")
            for item in items
        ]

        print("  Products:", len(items))
        print("  Positions:", widget_positions)

        if name.startswith("SEARCHED_PRODUCTS_"):
            positions.extend(
                p for p in widget_positions
                if isinstance(p, int)
            )

    print("Search positions:", positions)
    all_positions.extend(positions)


if all_positions:
    missing = sorted(
        set(range(max(all_positions) + 1))
        - set(all_positions)
    )

    print("\n========== FINAL ANALYSIS ==========")
    print("Total positions:", len(all_positions))
    print("Unique positions:", len(set(all_positions)))
    print("First position:", min(all_positions))
    print("Last position:", max(all_positions))
    print("Missing positions:", missing)
    print("Missing position count:", len(missing))