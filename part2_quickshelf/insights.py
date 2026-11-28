from collections import defaultdict
from datetime import date, timedelta
from fractions import Fraction

from analytics import (
    load_searches,
    calculate_metrics,
    normalize_brand,
)

from config import (
    TARGET_BRAND,
    START_DATE,
    END_DATE,
)


METRIC_COMPONENTS = {
    "visibility": (
        "weighted_brand_slots",
        "weighted_slots",
    ),

    "organic_visibility": (
        "weighted_organic_slots",
        "weighted_slots",
    ),

    "sponsored_visibility": (
        "weighted_sponsored_slots",
        "weighted_slots",
    ),

    "stock_availability": (
        "weighted_in_stock_slots",
        "weighted_brand_slots",
    ),

    "unweighted_visibility": (
        "brand_slots",
        "observed_slots",
    ),

    "first_screen_coverage": (
        "measured_searches",
        "expected_searches",
    ),

    "complete_search_coverage": (
        "complete_searches",
        "expected_searches",
    ),
}


def metric_change(current, previous):

    if current is None or previous is None:
        return None

    return round(
        current - previous,
        2,
    )


def exact_metric_value(metrics, metric):

    if metric not in METRIC_COMPONENTS:

        raise ValueError(
            f"Unsupported metric: {metric}"
        )

    numerator_key, denominator_key = (
        METRIC_COMPONENTS[metric]
    )

    numerator = metrics[numerator_key]
    denominator = metrics[denominator_key]

    if denominator == 0:
        return None

    return Fraction(
        numerator * 100,
        denominator,
    )


def calculate_metric_change(
    current_metrics,
    previous_metrics,
    metric,
):

    current = exact_metric_value(
        current_metrics,
        metric,
    )

    previous = exact_metric_value(
        previous_metrics,
        metric,
    )

    if current is None or previous is None:
        return None

    return float(
        round(current - previous, 2)
    )


def daily_trends(
    searches,
    brand=TARGET_BRAND,
):

    groups = defaultdict(list)

    for search in searches:

        groups[search["day"]].append(search)

    return [
        {
            "day": day,

            **calculate_metrics(
                groups[day],
                brand=brand,
            ),
        }

        for day in sorted(groups)
    ]


def compare_groups(
    current_searches,
    previous_searches,
    group_by,
    brand=TARGET_BRAND,
):

    allowed_groups = {
        "keyword",
        "store_id",
        "city",
    }

    if group_by not in allowed_groups:

        raise ValueError(
            "Invalid grouping field"
        )

    current_groups = defaultdict(list)
    previous_groups = defaultdict(list)

    for search in current_searches:

        current_groups[
            search[group_by]
        ].append(search)

    for search in previous_searches:

        previous_groups[
            search[group_by]
        ].append(search)

    keys = (
        set(current_groups)
        | set(previous_groups)
    )

    results = []

    for key in sorted(keys):

        current = calculate_metrics(
            current_groups[key],
            brand=brand,
        )

        previous = calculate_metrics(
            previous_groups[key],
            brand=brand,
        )

        result = {
            group_by: key,

            "visibility": current["visibility"],

            "previous_visibility": (
                previous["visibility"]
            ),

            "visibility_change": (
                calculate_metric_change(
                    current,
                    previous,
                    "visibility",
                )
            ),

            "organic_visibility": (
                current["organic_visibility"]
            ),

            "previous_organic_visibility": (
                previous["organic_visibility"]
            ),

            "organic_change": (
                calculate_metric_change(
                    current,
                    previous,
                    "organic_visibility",
                )
            ),

            "sponsored_visibility": (
                current["sponsored_visibility"]
            ),

            "previous_sponsored_visibility": (
                previous["sponsored_visibility"]
            ),

            "sponsored_change": (
                calculate_metric_change(
                    current,
                    previous,
                    "sponsored_visibility",
                )
            ),

            "stock_availability": (
                current["stock_availability"]
            ),

            "previous_stock_availability": (
                previous["stock_availability"]
            ),

            "stock_change": (
                calculate_metric_change(
                    current,
                    previous,
                    "stock_availability",
                )
            ),

            "out_of_stock_slots": (
                current["out_of_stock_slots"]
            ),

            "coverage": (
                current["first_screen_coverage"]
            ),

            "previous_coverage": (
                previous["first_screen_coverage"]
            ),

            "complete_search_coverage": (
                current["complete_search_coverage"]
            ),

            "previous_complete_search_coverage": (
                previous["complete_search_coverage"]
            ),

            "measured_searches": (
                current["measured_searches"]
            ),

            "expected_searches": (
                current["expected_searches"]
            ),

            "unmeasured_searches": (
                current["unmeasured_searches"]
            ),
        }

        samples = (
            current_groups[key]
            or previous_groups[key]
        )

        if group_by == "store_id":

            result["store_name"] = (
                samples[0]["store_name"]
            )

            result["city"] = samples[0]["city"]

        if group_by == "keyword":

            result["monthly_searches"] = (
                samples[0]["weight"]
            )

        results.append(result)

    results.sort(
        key=lambda item: (
            item["visibility_change"] is None,

            item["visibility_change"]
            if item["visibility_change"] is not None
            else 0,
        )
    )

    return results


def competitor_comparison(
    current_searches,
    previous_searches,
):

    brands = {}

    for search in (
        current_searches + previous_searches
    ):

        if not search["measured"]:
            continue

        for product in search["products"]:

            name = product["brand"].strip()

            brands.setdefault(
                normalize_brand(name),
                name,
            )

    brands.setdefault(
        normalize_brand(TARGET_BRAND),
        TARGET_BRAND,
    )

    results = []

    for brand in brands.values():

        current = calculate_metrics(
            current_searches,
            brand=brand,
        )

        previous = calculate_metrics(
            previous_searches,
            brand=brand,
        )

        results.append({

            "brand": brand,

            "visibility": (
                current["visibility"]
            ),

            "previous_visibility": (
                previous["visibility"]
            ),

            "visibility_change": (
                calculate_metric_change(
                    current,
                    previous,
                    "visibility",
                )
            ),

            "organic_visibility": (
                current["organic_visibility"]
            ),

            "previous_organic_visibility": (
                previous["organic_visibility"]
            ),

            "organic_change": (
                calculate_metric_change(
                    current,
                    previous,
                    "organic_visibility",
                )
            ),

            "sponsored_visibility": (
                current["sponsored_visibility"]
            ),

            "previous_sponsored_visibility": (
                previous["sponsored_visibility"]
            ),

            "sponsored_change": (
                calculate_metric_change(
                    current,
                    previous,
                    "sponsored_visibility",
                )
            ),

            "stock_availability": (
                current["stock_availability"]
            ),

            "previous_stock_availability": (
                previous["stock_availability"]
            ),

            "stock_change": (
                calculate_metric_change(
                    current,
                    previous,
                    "stock_availability",
                )
            ),

            "observed_brand_slots": (
                current["brand_slots"]
            ),

            "coverage": (
                current["first_screen_coverage"]
            ),

            "previous_coverage": (
                previous["first_screen_coverage"]
            ),
        })

    results.sort(
        key=lambda item: (
            item["visibility"] is None,
            -(item["visibility"] or 0),
            item["brand"].casefold(),
        )
    )

    return results


def stock_alerts(
    searches,
    brand=TARGET_BRAND,
):

    target = normalize_brand(brand)

    products = {}

    for search in searches:

        if not search["measured"]:
            continue

        for product in search["products"]:

            if normalize_brand(
                product["brand"]
            ) != target:
                continue

            key = (
                search["day"],
                search["store_id"],
                product["product_id"],
            )

            if key not in products:

                products[key] = {
                    "day": search["day"],
                    "store_id": search["store_id"],
                    "store_name": search["store_name"],
                    "city": search["city"],
                    "product_id": product["product_id"],
                    "title": product["title"],
                    "stock_states": set(),
                    "keywords": set(),
                    "out_of_stock_keywords": set(),
                    "weighted_exposure": 0,
                }

            entry = products[key]

            entry["stock_states"].add(
                product["in_stock"]
            )

            entry["keywords"].add(
                search["keyword"]
            )

            if not product["in_stock"]:

                if search["keyword"] not in (
                    entry["out_of_stock_keywords"]
                ):

                    entry["weighted_exposure"] += (
                        search["weight"]
                    )

                entry["out_of_stock_keywords"].add(
                    search["keyword"]
                )

    alerts = []

    for entry in products.values():

        states = entry.pop("stock_states")

        if states == {True}:
            continue

        if states == {False}:

            entry["status"] = "out_of_stock"

        else:

            entry["status"] = (
                "conflicting_observations"
            )

        entry["keywords"] = sorted(
            entry["keywords"]
        )

        entry["out_of_stock_keywords"] = sorted(
            entry["out_of_stock_keywords"]
        )

        alerts.append(entry)

    alerts.sort(
        key=lambda item: (
            -item["weighted_exposure"],
            item["store_id"],
            item["product_id"],
        )
    )

    return alerts


def build_dashboard(
    reporting_day=END_DATE.isoformat(),
    city=None,
    keyword=None,
    store_id=None,
):

    current_day = date.fromisoformat(
        reporting_day
    )

    previous_date = (
        current_day - timedelta(days=1)
    )

    previous_day = previous_date.isoformat()

    comparison_available = (
        previous_date >= START_DATE
    )

    trend_start = max(
        START_DATE,
        current_day - timedelta(days=13),
    ).isoformat()

    filters = {
        "city": city,
        "keyword": keyword,
        "store_id": store_id,
    }

    current = load_searches(
        reporting_day,
        reporting_day,
        **filters,
    )

    if comparison_available:

        previous = load_searches(
            previous_day,
            previous_day,
            **filters,
        )

    else:

        previous = []

    historical = load_searches(
        trend_start,
        reporting_day,
        **filters,
    )

    current_metrics = calculate_metrics(current)

    previous_metrics = calculate_metrics(previous)

    changes = {}

    for metric in (
        "visibility",
        "organic_visibility",
        "sponsored_visibility",
        "stock_availability",
    ):

        changes[metric] = calculate_metric_change(
            current_metrics,
            previous_metrics,
            metric,
        )

    return {
        "brand": TARGET_BRAND,

        "reporting_day": reporting_day,

        "comparison_day": previous_day,

        "comparison_available": comparison_available,

        "filters": filters,

        "metrics": current_metrics,

        "previous_metrics": previous_metrics,

        "changes": changes,

        "trends": daily_trends(historical),

        "keywords": compare_groups(
            current,
            previous,
            "keyword",
        ),

        "stores": compare_groups(
            current,
            previous,
            "store_id",
        ),

        "cities": compare_groups(
            current,
            previous,
            "city",
        ),

        "competitors": competitor_comparison(
            current,
            previous,
        ),

        "stock_alerts": stock_alerts(current),
    }