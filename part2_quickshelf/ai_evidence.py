from datetime import timedelta

from config import START_DATE, TARGET_BRAND

from analytics import (
    load_searches,
    calculate_metrics,
)

from insights import (
    daily_trends,
    compare_groups,
    competitor_comparison,
    stock_alerts,
    calculate_metric_change,
)


MAX_EVIDENCE_EXAMPLES = 20


def get_comparison_period(start_date, end_date):

    duration = (end_date - start_date).days + 1

    previous_end = start_date - timedelta(days=1)

    previous_start = previous_end - timedelta(
        days=duration - 1
    )

    if previous_start < START_DATE:
        return None, None

    return previous_start, previous_end


def retrieve_evidence(plan):

    if plan.intent in ("unsupported", "clarification"):

        return {
            "status": plan.intent,
            "reason": plan.reason,
            "query_plan": plan.model_dump(mode="json"),
            "evidence": {},
        }

    selected_brand = plan.brand or TARGET_BRAND

    start_date = plan.start_date
    end_date = plan.end_date

    filters = {
        "city": plan.city,
        "keyword": plan.keyword,
        "store_id": plan.store_id,
    }

    current_searches = load_searches(
        start_date.isoformat(),
        end_date.isoformat(),
        **filters,
    )

    explicit_comparison = (
        plan.comparison_start_date is not None
        and plan.comparison_end_date is not None
    )

    if explicit_comparison:

        previous_start = plan.comparison_start_date
        previous_end = plan.comparison_end_date

    else:

        previous_start, previous_end = get_comparison_period(
            start_date,
            end_date,
        )

    comparison_available = (
        previous_start is not None
    )

    previous_searches = []

    if comparison_available:

        previous_searches = load_searches(
            previous_start.isoformat(),
            previous_end.isoformat(),
            **filters,
        )

    current_metrics = calculate_metrics(
        current_searches,
        selected_brand,
    )

    previous_metrics = calculate_metrics(
        previous_searches,
        selected_brand,
    )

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

    evidence = {
        "E1": {
            "description": "Current-period verified metrics",
            "data": current_metrics,
        },

        "E2": {
            "description": (
                "Explicit comparison-period metrics"
                if explicit_comparison
                else "Previous equal-length period metrics"
            ),
            "data": (
                previous_metrics
                if comparison_available
                else None
            ),
        },

        "E3": {
            "description": (
                "Percentage-point changes calculated "
                "before rounding"
            ),
            "data": changes,
        },
    }

    intent = plan.intent

    # ----------------------------------------
    # Daily trends
    # ----------------------------------------

    if intent in (
        "visibility",
        "trend",
        "diagnosis",
    ):

        evidence["E4"] = {
            "description": (
                "Daily visibility and stock trends"
            ),
            "data": daily_trends(
                current_searches,
                selected_brand,
            ),
        }

    # ----------------------------------------
    # Keyword performance
    # ----------------------------------------

    if intent in (
        "keyword_performance",
        "diagnosis",
    ):

        evidence["E5"] = {
            "description": (
                "Keyword-level performance and "
                "previous-period comparisons"
            ),
            "data": compare_groups(
                current_searches,
                previous_searches,
                "keyword",
                selected_brand,
            ),
        }

    # ----------------------------------------
    # Store and city performance
    # ----------------------------------------

    if intent in (
        "store_performance",
        "diagnosis",
    ):

        evidence["E6"] = {
            "description": (
                "Store-level performance and "
                "previous-period comparisons"
            ),
            "data": compare_groups(
                current_searches,
                previous_searches,
                "store_id",
                selected_brand,
            ),
        }

        evidence["E7"] = {
            "description": (
                "City-level performance and "
                "previous-period comparisons"
            ),
            "data": compare_groups(
                current_searches,
                previous_searches,
                "city",
                selected_brand,
            ),
        }

    # ----------------------------------------
    # Competitor intelligence
    # ----------------------------------------

    if intent in (
        "competitors",
        "diagnosis",
    ):

        evidence["E8"] = {
            "description": (
                "Competitor first-screen visibility, "
                "organic and sponsored visibility, "
                "stock availability and "
                "previous-period changes"
            ),
            "data": competitor_comparison(
                current_searches,
                previous_searches,
            ),
        }

    # ----------------------------------------
    # Stock alerts
    # ----------------------------------------

    if intent in (
        "stock",
        "diagnosis",
    ):

        alerts = stock_alerts(
            current_searches,
            selected_brand,
        )

        evidence["E9"] = {
            "description": (
                "First-screen stock alerts grouped "
                "by product, store and day"
            ),

            "data": {
                "total_alerts": len(alerts),

                "returned_alerts": min(
                    len(alerts),
                    MAX_EVIDENCE_EXAMPLES,
                ),

                "out_of_stock_alerts": sum(
                    alert["status"] == "out_of_stock"
                    for alert in alerts
                ),

                "conflicting_stock_alerts": sum(
                    alert["status"] == (
                        "conflicting_observations"
                    )
                    for alert in alerts
                ),

                "examples_truncated": (
                    len(alerts) > MAX_EVIDENCE_EXAMPLES
                ),

                "alerts": alerts[
                    :MAX_EVIDENCE_EXAMPLES
                ],
            },
        }

    # ----------------------------------------
    # Data quality
    # ----------------------------------------

    if intent == "data_quality":

        incomplete = []
        invalid_first_screens = []

        for search in current_searches:

            integrity_error = search.get(
                "integrity_error",
                False,
            )

            search_details = {
                "day": search["day"],
                "store_id": search["store_id"],
                "store_name": search["store_name"],
                "keyword": search["keyword"],
                "status": search["status"],

                "first_screen_measured": (
                    search["measured"]
                ),

                "first_screen_integrity_error": (
                    integrity_error
                ),
            }

            if (
                search["status"] != "complete"
                or not search["measured"]
            ):

                incomplete.append(
                    search_details
                )

            if integrity_error:

                invalid_first_screens.append(
                    search_details
                )

        evidence["E10"] = {
            "description": (
                "Measurement coverage, incomplete "
                "searches and first-screen integrity"
            ),

            "data": {
                "expected_searches": current_metrics[
                    "expected_searches"
                ],

                "measured_searches": current_metrics[
                    "measured_searches"
                ],

                "unmeasured_searches": current_metrics[
                    "unmeasured_searches"
                ],

                "empty_searches": current_metrics[
                    "empty_searches"
                ],

                "complete_searches": current_metrics[
                    "complete_searches"
                ],

                "invalid_first_screens": current_metrics[
                    "invalid_first_screens"
                ],

                "first_screen_coverage": current_metrics[
                    "first_screen_coverage"
                ],

                "complete_search_coverage": current_metrics[
                    "complete_search_coverage"
                ],

                "incomplete_search_count": len(
                    incomplete
                ),

                "returned_incomplete_searches": min(
                    len(incomplete),
                    MAX_EVIDENCE_EXAMPLES,
                ),

                "incomplete_search_examples": incomplete[
                    :MAX_EVIDENCE_EXAMPLES
                ],

                "incomplete_examples_truncated": (
                    len(incomplete) > MAX_EVIDENCE_EXAMPLES
                ),

                "returned_invalid_first_screens": min(
                    len(invalid_first_screens),
                    MAX_EVIDENCE_EXAMPLES,
                ),

                "invalid_first_screen_examples": (
                    invalid_first_screens[
                        :MAX_EVIDENCE_EXAMPLES
                    ]
                ),
            },
        }

    # ----------------------------------------
    # Final grounded evidence response
    # ----------------------------------------

    return {
        "status": "ok",

        "brand": selected_brand,

        "query_plan": plan.model_dump(mode="json"),

        "current_period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        },

        "comparison_period": (
            {
                "start_date": previous_start.isoformat(),
                "end_date": previous_end.isoformat(),
            }
            if comparison_available
            else None
        ),

        "comparison_available": comparison_available,

        "comparison_mode": (
            "explicit"
            if explicit_comparison
            else "previous_equal_length"
        ),

        "filters": filters,

        "evidence": evidence,

        "methodology": {

            "visibility": (
                "Search-volume-weighted brand share "
                "of observed first-screen slots."
            ),

            "first_screen": (
                "Positions 1 through 8, or fewer "
                "when the reported search total "
                "is below eight."
            ),

            "first_screen_integrity": (
                "A first screen is measured only when "
                "the stored first-page result count "
                "and product positions match the "
                "expected first-page results."
            ),

            "organic_and_sponsored": (
                "Both use the same observed-slot "
                "denominator. Independently rounded "
                "values may not sum exactly to "
                "rounded overall visibility."
            ),

            "stock_availability": (
                "Search-volume-weighted in-stock share "
                "of observed brand slots."
            ),

            "store_weighting": (
                "The same keyword search-volume weight "
                "is applied to each observed slot "
                "across stores. No store-specific "
                "traffic weights are available."
            ),

            "missing_data": (
                "Unmeasured and invalid first-screen "
                "searches are excluded from visibility "
                "calculations and reported separately. "
                "Missing observations are not zero "
                "visibility observations."
            ),

            "empty_searches": (
                "Verified empty searches are measured, "
                "but contribute no occupied slots."
            ),

            "comparison": (
                "Uses explicitly requested comparison "
                "dates when supplied. Otherwise, uses the "
                "previous equal-length calendar period "
                "when available. Metrics use measured "
                "observations, and coverage should be "
                "considered for both periods."
            ),

            "rounding": (
                "Displayed percentages are rounded "
                "to two decimal places. Percentage-point "
                "changes are calculated from unrounded "
                "weighted numerators and denominators "
                "before rounding the final difference."
            ),

            "coverage": (
                "First-screen coverage and complete-search "
                "coverage are separate measurements. "
                "Coverage describes measurement completeness, "
                "not guaranteed source accuracy."
            ),

            "partial_searches": (
                "A search with incomplete pagination "
                "may still contribute to first-screen "
                "metrics when its first page passes "
                "integrity checks."
            ),

            "causality": (
                "Changes in stock, competitors and sponsored "
                "visibility are possible contributors, "
                "not proof of causation."
            ),

            "stock_scope": (
                "Stock alerts cover observed first-screen "
                "products only. Conflicting observations "
                "are reported separately."
            ),

            "advertising_scope": (
                "Sponsored visibility measures observed "
                "sponsored listing share, not advertising "
                "spend, budget or return on investment."
            ),

            "evidence_limits": (
                "Detailed stock and data-quality examples "
                "are limited to 20 records per evidence "
                "category. Aggregate counts describe "
                "all matching records."
            ),
        },
    }