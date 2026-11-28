import csv
import json
import re
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
from collections import defaultdict

from recover_timestamps import response_hash, normalize_timestamp


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw_responses"
OUTPUT_DIR = BASE_DIR / "output"

TIMESTAMP_MANIFEST = OUTPUT_DIR / "capture_timestamps.json"

LOCALITIES = {
    "koramangala": "Koramangala 5th Block",
    "whitefield": "Whitefield ITPL Main Road",
    "yelahanka": "Yelahanka New Town",
}

CSV_COLUMNS = [
    "locality",
    "keyword",
    "position",
    "product",
    "brand",
    "sponsored",
    "price",
    "in stock",
    "units available",
    "store_id",
    "crawled_at",
]

FILENAME_PATTERN = re.compile(
    r"^(koramangala|whitefield|yelahanka)_(.+)_page_(\d+)\.json$"
)


def load_timestamp_manifest():
    if not TIMESTAMP_MANIFEST.exists():
        raise FileNotFoundError(
            "Timestamp manifest missing. "
            "Run recover_timestamps.py first."
        )

    with TIMESTAMP_MANIFEST.open(
        "r", encoding="utf-8"
    ) as file:
        manifest = json.load(file)

    responses = manifest.get("responses")

    if not isinstance(responses, dict):
        raise ValueError("Invalid timestamp manifest.")

    return responses


def get_capture_timestamp(path, data, manifest):
    record = manifest.get(path.name)

    if record is None:
        return "", "manifest_missing"

    if response_hash(data) != record.get("sha256"):
        raise ValueError(
            f"Response hash mismatch: {path.name}"
        )

    status = record.get("status")

    if status == "verified":
        timestamp = normalize_timestamp(
            record.get("crawled_at")
        )

        if timestamp is None:
            raise ValueError(
                f"Invalid verified timestamp: {path.name}"
            )

        return timestamp, "verified"

    if status in ("ambiguous", "not_found"):
        return "", status

    raise ValueError(
        f"Unknown timestamp status: {path.name}"
    )


def get_items(widget):
    return (
        widget.get("data", {})
        .get("resolver", {})
        .get("data", {})
        .get("items", [])
    )


def parse_products(data, locality, keyword, captured_at):
    rows = []
    recommendation_section = False

    stats = {
        "grid_products": 0,
        "ranked_products": 0,
        "oos_products": 0,
        "excluded_recommendations": 0,
    }

    for widget in data.get("layout", []):
        widget_id = widget.get("widgetId", "")
        widget_name = widget.get("widgetName", "")

        if widget_name in (
            "SPACER_More to Explore",
            "RELATED_PRODUCT_WIDGET",
        ):
            recommendation_section = True
            continue

        is_search_grid = (
            widget_id == "PRODUCT_GRID"
            and widget_name.startswith("SEARCHED_PRODUCTS_")
        )

        is_oos_widget = (
            widget_id == "OOS_SEARCH_WIDGET"
        )

        if not is_search_grid and not is_oos_widget:
            continue

        items = get_items(widget)

        if is_search_grid:
            stats["grid_products"] += len(items)

        if recommendation_section:
            stats["excluded_recommendations"] += len(items)
            continue

        for item in items:
            response = item["productResponse"]
            product = response["product"]
            meta = response.get("meta") or {}

            # Do not assume a false advertising flag means organic.
            ad_flag = meta.get("is_fly_wheel_ad")
            sponsored = "yes" if ad_flag is True else ""

            stock = response.get("outOfStock")

            if stock is True:
                in_stock = "no"
            elif stock is False:
                in_stock = "yes"
            else:
                in_stock = ""

            price = response.get("sellingPrice")

            if price is not None:
                price = f"{Decimal(price) / 100:.2f}"
            else:
                price = ""

            raw_position = item.get("position")

            # Preserve API ranking for regular search products.
            # OOS widget positions are not global search ranks.
            if is_search_grid and isinstance(raw_position, int):
                position = raw_position + 1
                stats["ranked_products"] += 1
            else:
                position = ""

            if is_oos_widget:
                stats["oos_products"] += 1

            rows.append({
                "locality": locality,
                "keyword": keyword,
                "position": position,
                "product": product["name"],
                "brand": product.get("brand"),
                "sponsored": sponsored,
                "price": price,
                "in stock": in_stock,
                "units available": response.get(
                    "availableQuantity"
                ),
                "store_id": response.get("storeId"),
                "crawled_at": captured_at,
            })

    return rows, stats


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp_manifest = load_timestamp_manifest()

    groups = defaultdict(list)

    for path in RAW_DIR.glob("*.json"):
        match = FILENAME_PATTERN.fullmatch(path.name)

        if not match:
            print("Skipping unrecognized file:", path.name)
            continue

        locality_key, keyword_key, page = match.groups()

        groups[(locality_key, keyword_key)].append(
            (int(page), path)
        )

    if not groups:
        raise RuntimeError("No matching JSON files found.")

    all_rows = []
    coverage = []

    for (locality_key, keyword_key), files in sorted(
        groups.items()
    ):
        locality = LOCALITIES[locality_key]
        keyword = keyword_key.replace("_", " ")

        files.sort(key=lambda entry: entry[0])

        group_rows = []
        captured_pages = []
        reported_totals = []
        warnings = []
        reached_end = False

        timestamp_counts = defaultdict(int)
        timestamp_page_details = []

        total_grid_products = 0
        total_ranked_products = 0
        total_oos_products = 0
        total_excluded_recommendations = 0

        print(f"\nProcessing: {locality} | {keyword}")

        for page, path in files:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if data.get("currentPage") != page:
                raise ValueError(
                    f"Page number mismatch: {path.name}"
                )

            if reached_end:
                warnings.append(
                    f"Page {page} appears after an end-of-results page"
                )

            captured_at, timestamp_status = (
                get_capture_timestamp(
                    path,
                    data,
                    timestamp_manifest,
                )
            )

            timestamp_counts[timestamp_status] += 1

            timestamp_page_details.append({
                "page": page,
                "file": path.name,
                "status": timestamp_status,
                "crawled_at": captured_at or None,
            })

            rows, stats = parse_products(
                data,
                locality,
                keyword,
                captured_at,
            )

            expected = data.get("pageProductCount")
            grid_count = stats["grid_products"]

            # Validate raw grid count before excluding recommendations
            # or adding separately returned out-of-stock products.
            if expected is None:
                warnings.append(
                    f"Missing product count on page {page}"
                )

            elif grid_count != expected:
                warnings.append(
                    f"Page {page}: expected {expected}, "
                    f"found {grid_count} grid products"
                )

            total_grid_products += grid_count

            total_ranked_products += stats[
                "ranked_products"
            ]

            total_oos_products += stats[
                "oos_products"
            ]

            total_excluded_recommendations += stats[
                "excluded_recommendations"
            ]

            group_rows.extend(rows)
            captured_pages.append(page)

            total = data.get("totalProductCount")

            if total is not None:
                reported_totals.append(total)

            reached_end = data.get("hasReachedEnd") is True

            print(
                f"Page {page}: "
                f"{stats['ranked_products']} ranked | "
                f"{stats['oos_products']} OOS | "
                f"{stats['excluded_recommendations']} excluded | "
                f"Reached end: {reached_end}"
            )

        # Keep ranked products first and unranked products last.
        group_rows.sort(
            key=lambda row: (
                row["position"] == "",
                row["position"]
            )
        )

        positions = [
            row["position"]
            for row in group_rows
            if isinstance(row["position"], int)
        ]

        # Detect duplicate positions without discarding products.
        # The API can return different products with the same rank.
        position_counts = defaultdict(int)

        for position in positions:
            position_counts[position] += 1

        duplicate_positions = sorted(
            position
            for position, count in position_counts.items()
            if count > 1
        )

        if duplicate_positions:
            warnings.append(
                f"Duplicate API positions (1-based): "
                f"{duplicate_positions}. "
                "Original product rows retained."
            )

        missing_positions = []

        if positions:
            missing_positions = sorted(
                set(range(1, max(positions) + 1))
                - set(positions)
            )

        if missing_positions:
            warnings.append(
                f"Non-contiguous product positions: "
                f"{len(missing_positions)} gaps"
            )

        expected_pages = list(
            range(max(captured_pages) + 1)
        )

        pages_contiguous = (
            captured_pages == expected_pages
        )

        if not pages_contiguous:
            warnings.append("Missing pages detected")

        if not reached_end:
            warnings.append(
                "End of search results not captured"
            )

        if len(set(reported_totals)) > 1:
            warnings.append(
                "Reported total changed between pages"
            )

        reported_total = (
            reported_totals[-1]
            if reported_totals
            else None
        )

        if reported_total is None:
            warnings.append("Reported total unavailable")

        elif len(group_rows) != reported_total:
            warnings.append(
                f"Captured {len(group_rows)} search rows "
                f"against {reported_total} reported products"
            )

        unknown_rank_count = sum(
            row["position"] == ""
            for row in group_rows
        )

        unknown_sponsorship_count = sum(
            row["sponsored"] == ""
            for row in group_rows
        )

        pagination_complete = (
            reached_end and pages_contiguous
        )

        structural_complete = (
            pagination_complete and not warnings
        )

        timestamp_complete = (
            timestamp_counts["verified"]
            == len(captured_pages)
        )

        sponsorship_complete = (
            unknown_sponsorship_count == 0
        )

        complete = (
            structural_complete
            and unknown_rank_count == 0
            and sponsorship_complete
            and timestamp_complete
        )

        coverage.append({
            "locality": locality,
            "keyword": keyword,
            "captured_pages": captured_pages,
            "raw_grid_products": total_grid_products,
            "ranked_products": total_ranked_products,
            "oos_products": total_oos_products,
            "excluded_recommendations": (
                total_excluded_recommendations
            ),
            "products_captured": len(group_rows),
            "reported_total": reported_total,
            "missing_positions": missing_positions,
            "duplicate_positions": duplicate_positions,
            "duplicate_position_count": len(
                duplicate_positions
            ),
            "unknown_rank_count": unknown_rank_count,
            "unknown_sponsorship_count": (
                unknown_sponsorship_count
            ),
            "reached_end": reached_end,
            "pagination_complete": pagination_complete,
            "structural_complete": structural_complete,
            "sponsorship_complete": sponsorship_complete,
            "timestamp_complete": timestamp_complete,
            "complete": complete,
            "warnings": warnings,
            "collection_method": "browser_captured_api_response",
            "timestamp_source": (
                "har_startedDateTime_when_verified"
            ),
            "verified_timestamp_pages": (
                timestamp_counts["verified"]
            ),
            "ambiguous_timestamp_pages": (
                timestamp_counts["ambiguous"]
            ),
            "missing_timestamp_pages": (
                timestamp_counts["not_found"]
                + timestamp_counts["manifest_missing"]
            ),
            "timestamp_page_details": (
                timestamp_page_details
            ),
        })

        all_rows.extend(group_rows)

        print("\nSearch combination summary:")
        print("Ranked products:", total_ranked_products)
        print("OOS products:", total_oos_products)

        print(
            "Excluded recommendations:",
            total_excluded_recommendations
        )

        print("Products captured:", len(group_rows))
        print("Reported total:", reported_total)
        print("Unknown ranks:", unknown_rank_count)

        print(
            "Duplicate positions:",
            len(duplicate_positions)
        )

        print(
            "Unknown sponsorship:",
            unknown_sponsorship_count
        )

        print("Pagination complete:", pagination_complete)
        print("Data complete:", complete)

        for warning in warnings:
            print("WARNING:", warning)

    output_file = OUTPUT_DIR / "zepto_products.csv"

    with output_file.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=CSV_COLUMNS,
        )

        writer.writeheader()
        writer.writerows(all_rows)

    coverage_file = OUTPUT_DIR / "coverage_report.json"

    coverage_file.write_text(
        json.dumps(coverage, indent=2),
        encoding="utf-8",
    )

    print("\n========== SUMMARY ==========")

    print("Search combinations:", len(groups))

    print("Total products extracted:", len(all_rows))

    print("Ranked products:", sum(
        isinstance(row["position"], int)
        for row in all_rows
    ))

    print("Out-of-stock products:", sum(
        row["in stock"] == "no"
        for row in all_rows
    ))

    print("Unknown ranks:", sum(
        row["position"] == ""
        for row in all_rows
    ))

    print("Unique stores:", len({
        row["store_id"]
        for row in all_rows
        if row["store_id"]
    }))

    print("Unknown sponsorship:", sum(
        row["sponsored"] == ""
        for row in all_rows
    ))

    print("The Whole Truth products:", sum(
        (row["brand"] or "").strip().casefold()
        == "the whole truth"
        for row in all_rows
    ))

    print(
        "Searches with duplicate positions:",
        sum(
            entry["duplicate_position_count"] > 0
            for entry in coverage
        )
    )

    print(
        "Pagination complete:",
        sum(
            entry["pagination_complete"]
            for entry in coverage
        ),
        "/",
        len(groups)
    )

    print(
        "Data complete:",
        sum(
            entry["complete"]
            for entry in coverage
        ),
        "/",
        len(groups)
    )

    print(
        "Verified timestamp pages:",
        sum(
            entry["verified_timestamp_pages"]
            for entry in coverage
        )
    )

    print(
        "Ambiguous timestamp pages:",
        sum(
            entry["ambiguous_timestamp_pages"]
            for entry in coverage
        )
    )

    print(
        "Missing timestamp pages:",
        sum(
            entry["missing_timestamp_pages"]
            for entry in coverage
        )
    )

    print(
        "Product rows with verified timestamps:",
        sum(
            bool(row["crawled_at"])
            for row in all_rows
        )
    )

    print(
        "Product rows without verified timestamps:",
        sum(
            not row["crawled_at"]
            for row in all_rows
        )
    )

    print(
        "Structurally complete searches:",
        sum(
            entry["structural_complete"]
            for entry in coverage
        )
    )

    print("CSV saved to:", output_file)
    print("Coverage report saved to:", coverage_file)


if __name__ == "__main__":
    main()