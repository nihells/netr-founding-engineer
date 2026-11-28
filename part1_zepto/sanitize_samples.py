import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw_responses"
SAMPLE_DIR = BASE_DIR / "sample_responses"

SAMPLE_FILES = [
    "koramangala_peanut_butter_page_0.json",
    "whitefield_peanut_butter_page_0.json",
    "yelahanka_peanut_butter_page_0.json",
]

TOP_LEVEL_FIELDS = (
    "pageProductCount",
    "totalProductCount",
    "currentPage",
    "hasReachedEnd",
    "isProductGridEnabled",
)

PRODUCT_FIELDS = (
    "name",
    "brand",
)

RESPONSE_FIELDS = (
    "sellingPrice",
    "availableQuantity",
    "outOfStock",
    "storeId",
)


def select_fields(data, fields):
    return {
        key: data[key]
        for key in fields
        if key in data
        and isinstance(
            data[key],
            (str, int, float, bool, type(None)),
        )
    }


def get_items(widget):
    return (
        widget.get("data", {})
        .get("resolver", {})
        .get("data", {})
        .get("items", [])
    )


def sanitize_item(item):
    response = item["productResponse"]
    product = response["product"]

    clean_response = select_fields(
        response,
        RESPONSE_FIELDS,
    )

    clean_response["product"] = select_fields(
        product,
        PRODUCT_FIELDS,
    )

    meta = response.get("meta") or {}

    clean_response["meta"] = select_fields(
        meta,
        ("is_fly_wheel_ad",),
    )

    clean_item = select_fields(
        item,
        ("position",),
    )

    clean_item["productResponse"] = clean_response

    return clean_item


def sanitize_response(data):
    clean_data = select_fields(
        data,
        TOP_LEVEL_FIELDS,
    )

    clean_layout = []
    recommendation_section = False
    product_count = 0

    for widget in data.get("layout", []):
        widget_id = widget.get("widgetId", "")
        widget_name = widget.get("widgetName", "")

        if widget_name in (
            "SPACER_More to Explore",
            "RELATED_PRODUCT_WIDGET",
        ):
            recommendation_section = True
            continue

        if recommendation_section:
            continue

        is_search_grid = (
            widget_id == "PRODUCT_GRID"
            and widget_name.startswith(
                "SEARCHED_PRODUCTS_"
            )
        )

        is_oos_widget = (
            widget_id == "OOS_SEARCH_WIDGET"
        )

        if not is_search_grid and not is_oos_widget:
            continue

        clean_items = [
            sanitize_item(item)
            for item in get_items(widget)
        ]

        product_count += len(clean_items)

        clean_layout.append({
            "widgetId": widget_id,
            "widgetName": widget_name,
            "data": {
                "resolver": {
                    "data": {
                        "items": clean_items
                    }
                }
            },
        })

    clean_data["layout"] = clean_layout

    return clean_data, product_count


def main():
    SAMPLE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    total_products = 0

    for filename in SAMPLE_FILES:
        source = RAW_DIR / filename

        if not source.exists():
            raise FileNotFoundError(source)

        data = json.loads(
            source.read_text(encoding="utf-8")
        )

        clean_data, product_count = (
            sanitize_response(data)
        )

        destination = SAMPLE_DIR / filename

        destination.write_text(
            json.dumps(
                clean_data,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        total_products += product_count

        print("Saved:", destination.name)
        print("Products retained:", product_count)
        print("Original bytes:", source.stat().st_size)
        print("Sanitized bytes:", destination.stat().st_size)
        print()

    print("========== SANITIZATION SUMMARY ==========")
    print("Sample files:", len(SAMPLE_FILES))
    print("Products retained:", total_products)
    print("Original responses unchanged.")
    print("Output directory:", SAMPLE_DIR)


if __name__ == "__main__":
    main()