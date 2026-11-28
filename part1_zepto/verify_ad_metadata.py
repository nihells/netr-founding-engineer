import json
from collections import Counter
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw_responses"


def as_dict(value):
    return value if isinstance(value, dict) else {}


def as_list(value):
    return value if isinstance(value, list) else []


def safe_value(value):
    if value is None or isinstance(
        value, (bool, int, float)
    ):
        return value

    if isinstance(value, list):
        return f"<list length={len(value)}>"

    if isinstance(value, dict):
        return "<object>"

    return "<string>"


def main():
    old_positions = Counter()
    new_positions = Counter()
    position_pairs = Counter()
    ad_flags = Counter()
    organic_buckets = Counter()
    overlap_fields = Counter()
    ads_meta_fields = Counter()

    total_matches = 0
    total_mismatches = 0
    total_unavailable = 0
    variant_flag_mismatches = 0
    products_inspected = 0
    null_item_widgets = 0

    files = sorted(RAW_DIR.glob("*.json"))

    for path in files:
        data = json.loads(
            path.read_text(encoding="utf-8")
        )

        meta = as_dict(data.get("meta"))

        total = data.get("totalProductCount")
        organic = meta.get("total_organic_products")

        if (
            type(total) is not int
            or type(organic) is not int
        ):
            total_unavailable += 1

        elif total == organic:
            total_matches += 1

        else:
            total_mismatches += 1

        overlap = as_dict(
            meta.get("ads_organic_overlap_meta")
        )

        for key, value in overlap.items():
            overlap_fields[
                (key, safe_value(value))
            ] += 1

        ads_meta = as_dict(meta.get("ads_meta"))

        for key, value in ads_meta.items():
            ads_meta_fields[
                (key, safe_value(value))
            ] += 1

        for widget in as_list(data.get("layout")):
            widget = as_dict(widget)

            widget_data = as_dict(
                widget.get("data")
            )

            resolver = as_dict(
                widget_data.get("resolver")
            )

            resolver_data = as_dict(
                resolver.get("data")
            )

            raw_items = resolver_data.get("items")

            if (
                "items" in resolver_data
                and raw_items is None
            ):
                null_item_widgets += 1

            items = as_list(raw_items)

            for item in items:
                item = as_dict(item)

                response = item.get(
                    "productResponse"
                )

                if not isinstance(response, dict):
                    continue

                products_inspected += 1

                product_meta = as_dict(
                    response.get("meta")
                )

                variant = as_dict(
                    response.get("productVariant")
                )

                variant_meta = as_dict(
                    variant.get("meta")
                )

                old = product_meta.get(
                    "ads_flywheel_old_position"
                )

                new = product_meta.get(
                    "ads_flywheel_new_position"
                )

                flag = product_meta.get(
                    "is_fly_wheel_ad"
                )

                variant_flag = variant_meta.get(
                    "is_fly_wheel_ad"
                )

                old_positions[safe_value(old)] += 1
                new_positions[safe_value(new)] += 1

                position_pairs[
                    (safe_value(old), safe_value(new))
                ] += 1

                ad_flags[safe_value(flag)] += 1

                if flag != variant_flag:
                    variant_flag_mismatches += 1

                ranking = as_dict(
                    response.get("cachedReRankingParams")
                )

                organic_buckets[
                    safe_value(
                        ranking.get("IsOrganicBucket")
                    )
                ] += 1

    print("========== PRODUCT ADVERTISING AUDIT ==========")
    print("Files inspected:", len(files))
    print("Products inspected:", products_inspected)
    print("Null-item widgets skipped:", null_item_widgets)

    print("\nFlywheel ad flags:")
    print(dict(ad_flags))

    print("\nOrganic bucket flags:")
    print(dict(organic_buckets))

    print("\nOld advertising positions:")
    print(dict(old_positions))

    print("\nNew advertising positions:")
    print(dict(new_positions))

    print("\nOld/new position combinations:")
    print(dict(position_pairs))

    print(
        "\nProduct and variant flag mismatches:",
        variant_flag_mismatches,
    )

    print("\n========== ORGANIC TOTAL COMPARISON ==========")
    print("Matching totals:", total_matches)
    print("Different totals:", total_mismatches)
    print("Unavailable totals:", total_unavailable)

    print("\n========== ADS METADATA ==========")

    for (key, value), count in ads_meta_fields.items():
        print(key, "=", value, "| Count:", count)

    print("\n========== ADS ORGANIC OVERLAP ==========")

    for (key, value), count in overlap_fields.items():
        print(key, "=", value, "| Count:", count)

    print("\nAudit completed.")
    print("No API requests made.")
    print("Original data unchanged.")


if __name__ == "__main__":
    main()