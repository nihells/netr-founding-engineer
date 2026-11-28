from datetime import date

import pytest

from analytics import (
    percentage,
    normalize_brand,
    validate_first_screen,
    calculate_metrics,
)

from insights import (
    calculate_metric_change,
    compare_groups,
    competitor_comparison,
    stock_alerts,
)

from ai_evidence import get_comparison_period


def make_product(
    position=1,
    brand="Peakfuel",
    sponsored=False,
    in_stock=True,
    product_id="P001",
):

    return {
        "position": position,
        "product_id": product_id,
        "title": f"{brand} Test Product",
        "brand": brand,
        "price": 100,
        "in_stock": in_stock,
        "sponsored": sponsored,
    }


def make_search(
    products=None,
    weight=100,
    measured=True,
    status="complete",
    keyword="protein bar",
    store_id="S01",
    day="2026-11-14",
    reported_total=None,
    reported_page_count=None,
    integrity_error=False,
):

    if products is None:
        products = []

    if reported_total is None:
        reported_total = len(products)

    if reported_page_count is None:
        reported_page_count = len(products)

    return {
        "store_id": store_id,
        "store_name": "Koramangala",
        "city": "Bengaluru",
        "keyword": keyword,
        "day": day,
        "status": status,
        "weight": weight,
        "measured": measured,
        "reported_total": reported_total,
        "reported_page_count": reported_page_count,
        "integrity_error": integrity_error,
        "products": products,
    }


# ----------------------------------------
# Basic calculations
# ----------------------------------------


def test_percentage():

    assert percentage(2, 8) == 25.0


def test_zero_denominator():

    assert percentage(0, 0) is None


def test_brand_normalization():

    assert normalize_brand(
        "  PEAKFUEL  "
    ) == "peakfuel"


def test_empty_dataset():

    result = calculate_metrics([])

    assert result["expected_searches"] == 0
    assert result["visibility"] is None
    assert result["stock_availability"] is None
    assert result["first_screen_coverage"] is None


# ----------------------------------------
# First-screen integrity
# ----------------------------------------


def test_valid_first_screen():

    search = make_search(
        products=[
            make_product(position=1),
            make_product(position=2),
        ]
    )

    assert validate_first_screen(search) is True


def test_valid_empty_first_screen():

    search = make_search(products=[])

    assert validate_first_screen(search) is True


def test_missing_first_screen():

    search = make_search(
        measured=False,
        status="failed",
    )

    assert validate_first_screen(search) is False


def test_missing_product_record():

    search = make_search(
        products=[
            make_product(position=1),
        ],
        reported_total=2,
        reported_page_count=2,
    )

    assert validate_first_screen(search) is False


def test_inconsistent_page_count():

    search = make_search(
        products=[
            make_product(position=1),
            make_product(position=2),
        ],
        reported_total=2,
        reported_page_count=1,
    )

    assert validate_first_screen(search) is False


def test_duplicate_product_positions():

    search = make_search(
        products=[
            make_product(position=1),
            make_product(position=1),
        ]
    )

    assert validate_first_screen(search) is False


def test_non_contiguous_positions():

    search = make_search(
        products=[
            make_product(position=1),
            make_product(position=3),
        ]
    )

    assert validate_first_screen(search) is False


def test_valid_first_page_of_partial_search():

    search = make_search(
        products=[
            make_product(position=i)
            for i in range(1, 9)
        ],
        reported_total=24,
        reported_page_count=8,
        status="partial",
    )

    assert validate_first_screen(search) is True


# ----------------------------------------
# Visibility and weighting
# ----------------------------------------


def test_known_visibility_sample():

    products = [
        make_product(
            position=i,
            brand=(
                "Peakfuel"
                if i <= 2
                else "Brawn"
            ),
        )
        for i in range(1, 9)
    ]

    result = calculate_metrics([
        make_search(products=products)
    ])

    assert result["visibility"] == 25.0
    assert result["organic_visibility"] == 25.0
    assert result["sponsored_visibility"] == 0.0
    assert result["stock_availability"] == 100.0


def test_weighted_visibility():

    searches = [
        make_search(
            products=[
                make_product(brand="Peakfuel")
            ],
            weight=100,
        ),
        make_search(
            products=[
                make_product(brand="Brawn")
            ],
            weight=300,
            keyword="oats",
        ),
    ]

    result = calculate_metrics(searches)

    assert result["visibility"] == 25.0
    assert result["unweighted_visibility"] == 50.0
    assert result["weighted_slots"] == 400
    assert result["weighted_brand_slots"] == 100


def test_organic_and_sponsored_visibility():

    search = make_search(
        products=[
            make_product(
                position=1,
                sponsored=False,
            ),
            make_product(
                position=2,
                sponsored=True,
            ),
            make_product(
                position=3,
                brand="Brawn",
            ),
            make_product(
                position=4,
                brand="Brawn",
            ),
        ]
    )

    result = calculate_metrics([search])

    assert result["visibility"] == 50.0
    assert result["organic_visibility"] == 25.0
    assert result["sponsored_visibility"] == 25.0


def test_brand_absent_from_measured_search():

    search = make_search(
        products=[
            make_product(brand="Brawn")
        ]
    )

    result = calculate_metrics([search])

    assert result["visibility"] == 0.0
    assert result["stock_availability"] is None
    assert result["measured_searches"] == 1


def test_case_insensitive_brand_matching():

    search = make_search(
        products=[
            make_product(brand=" PEAKFUEL ")
        ]
    )

    result = calculate_metrics([search])

    assert result["visibility"] == 100.0


def test_weighted_stock_availability():

    searches = [
        make_search(
            products=[
                make_product(in_stock=True)
            ],
            weight=100,
        ),
        make_search(
            products=[
                make_product(in_stock=False)
            ],
            weight=300,
            keyword="oats",
        ),
    ]

    result = calculate_metrics(searches)

    assert result["stock_availability"] == 25.0
    assert result["in_stock_slots"] == 1
    assert result["out_of_stock_slots"] == 1


# ----------------------------------------
# Coverage and missing data
# ----------------------------------------


def test_unmeasured_search_excluded():

    searches = [
        make_search(
            products=[make_product()],
            weight=100,
        ),
        make_search(
            measured=False,
            status="failed",
            weight=900,
            keyword="oats",
        ),
    ]

    result = calculate_metrics(searches)

    assert result["visibility"] == 100.0
    assert result["expected_searches"] == 2
    assert result["measured_searches"] == 1
    assert result["unmeasured_searches"] == 1
    assert result["first_screen_coverage"] == 50.0


def test_measured_empty_search():

    result = calculate_metrics([
        make_search(products=[])
    ])

    assert result["measured_searches"] == 1
    assert result["empty_searches"] == 1
    assert result["first_screen_coverage"] == 100.0
    assert result["visibility"] is None


def test_partial_search_contributes_visibility():

    search = make_search(
        products=[
            make_product(position=i)
            for i in range(1, 9)
        ],
        reported_total=24,
        status="partial",
    )

    result = calculate_metrics([search])

    assert result["visibility"] == 100.0
    assert result["first_screen_coverage"] == 100.0
    assert result["complete_search_coverage"] == 0.0


def test_invalid_first_screen_excluded():

    search = make_search(
        products=[make_product()],
        measured=False,
        integrity_error=True,
        status="complete",
    )

    result = calculate_metrics([search])

    assert result["invalid_first_screens"] == 1
    assert result["measured_searches"] == 0
    assert result["complete_searches"] == 0
    assert result["visibility"] is None


def test_zero_search_volume():

    search = make_search(
        products=[make_product()],
        weight=0,
    )

    result = calculate_metrics([search])

    assert result["visibility"] is None
    assert result["unweighted_visibility"] == 100.0


# ----------------------------------------
# Precise historical comparisons
# ----------------------------------------


def test_exact_visibility_change():

    current = {
        "weighted_brand_slots": 182,
        "weighted_slots": 672,
    }

    previous = {
        "weighted_brand_slots": 222,
        "weighted_slots": 672,
    }

    result = calculate_metric_change(
        current,
        previous,
        "visibility",
    )

    assert result == -5.95


def test_exact_sponsored_change():

    current = {
        "weighted_sponsored_slots": 4,
        "weighted_slots": 672,
    }

    previous = {
        "weighted_sponsored_slots": 13,
        "weighted_slots": 672,
    }

    result = calculate_metric_change(
        current,
        previous,
        "sponsored_visibility",
    )

    assert result == -1.34


def test_missing_previous_metric():

    current = calculate_metrics([
        make_search(products=[make_product()])
    ])

    previous = calculate_metrics([])

    assert calculate_metric_change(
        current,
        previous,
        "visibility",
    ) is None


def test_invalid_comparison_metric():

    with pytest.raises(ValueError):

        calculate_metric_change(
            {},
            {},
            "revenue",
        )


def test_equal_length_comparison_period():

    start, end = get_comparison_period(
        date(2026, 11, 8),
        date(2026, 11, 14),
    )

    assert start == date(2026, 11, 1)
    assert end == date(2026, 11, 7)


def test_unavailable_comparison_period():

    start, end = get_comparison_period(
        date(2026, 11, 1),
        date(2026, 11, 1),
    )

    assert start is None
    assert end is None


# ----------------------------------------
# Group and competitor comparisons
# ----------------------------------------


def test_keyword_group_comparison():

    current = [
        make_search(
            products=[
                make_product(brand="Peakfuel")
            ]
        )
    ]

    previous = [
        make_search(
            products=[
                make_product(brand="Brawn")
            ]
        )
    ]

    result = compare_groups(
        current,
        previous,
        "keyword",
    )

    assert len(result) == 1
    assert result[0]["visibility"] == 100.0
    assert result[0]["previous_visibility"] == 0.0
    assert result[0]["visibility_change"] == 100.0


def test_invalid_group_field():

    with pytest.raises(ValueError):

        compare_groups([], [], "revenue")


def test_competitor_shares():

    searches = [
        make_search(
            products=[
                make_product(
                    position=1,
                    brand="Peakfuel",
                ),
                make_product(
                    position=2,
                    brand="Brawn",
                ),
            ]
        )
    ]

    results = competitor_comparison(
        searches,
        [],
    )

    assert len(results) == 2

    assert sum(
        item["visibility"]
        for item in results
    ) == 100.0


def test_competitor_sponsored_change():

    current = [
        make_search(
            products=[
                make_product(
                    brand="Brawn",
                    sponsored=True,
                )
            ]
        )
    ]

    previous = [
        make_search(
            products=[
                make_product(
                    brand="Brawn",
                    sponsored=False,
                )
            ]
        )
    ]

    results = competitor_comparison(
        current,
        previous,
    )

    brawn = next(
        item
        for item in results
        if item["brand"] == "Brawn"
    )

    assert brawn["sponsored_visibility"] == 100.0
    assert brawn["previous_sponsored_visibility"] == 0.0
    assert brawn["sponsored_change"] == 100.0


# ----------------------------------------
# Stock alert tests
# ----------------------------------------


def test_out_of_stock_alert():

    searches = [
        make_search(
            products=[
                make_product(in_stock=False)
            ]
        )
    ]

    alerts = stock_alerts(searches)

    assert len(alerts) == 1
    assert alerts[0]["status"] == "out_of_stock"


def test_in_stock_no_alert():

    searches = [
        make_search(
            products=[
                make_product(in_stock=True)
            ]
        )
    ]

    assert stock_alerts(searches) == []


def test_conflicting_stock_observations():

    searches = [
        make_search(
            products=[
                make_product(in_stock=True)
            ]
        ),
        make_search(
            products=[
                make_product(in_stock=False)
            ],
            keyword="energy bar",
        ),
    ]

    alerts = stock_alerts(searches)

    assert len(alerts) == 1

    assert alerts[0]["status"] == (
        "conflicting_observations"
    )


def test_stock_exposure_not_double_counted():

    searches = [
        make_search(
            products=[
                make_product(
                    position=1,
                    in_stock=False,
                ),
                make_product(
                    position=2,
                    in_stock=False,
                ),
            ],
            weight=100,
        )
    ]

    alerts = stock_alerts(searches)

    assert len(alerts) == 1
    assert alerts[0]["weighted_exposure"] == 100


def test_unmeasured_stock_excluded():

    searches = [
        make_search(
            products=[
                make_product(in_stock=False)
            ],
            measured=False,
            status="failed",
        )
    ]

    assert stock_alerts(searches) == []