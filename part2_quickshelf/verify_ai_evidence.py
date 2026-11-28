from ai_planner import QueryPlan
from ai_evidence import retrieve_evidence


def main():

    print("=" * 65)
    print("TEST 1: Latest-day visibility")

    plan = QueryPlan(
        intent="visibility",
        start_date="2026-11-14",
        end_date="2026-11-14",
    )

    result = retrieve_evidence(plan)

    metrics = result["evidence"]["E1"]["data"]
    changes = result["evidence"]["E3"]["data"]

    print("Visibility:", metrics["visibility"])
    print("Organic:", metrics["organic_visibility"])
    print("Sponsored:", metrics["sponsored_visibility"])
    print("Stock:", metrics["stock_availability"])
    print("Daily change:", changes["visibility"])

    assert metrics["visibility"] == 26.30
    assert metrics["organic_visibility"] == 24.68
    assert metrics["sponsored_visibility"] == 1.62
    assert metrics["stock_availability"] == 90.39
    assert changes["visibility"] == -0.55

    print("PASS")

    print("\n" + "=" * 65)
    print("TEST 2: Specific keyword and store")

    plan = QueryPlan(
        intent="visibility",
        start_date="2026-11-05",
        end_date="2026-11-05",
        keyword="protein bar",
        city="Bengaluru",
        store_id="S01",
    )

    result = retrieve_evidence(plan)

    metrics = result["evidence"]["E1"]["data"]

    print("Visibility:", metrics["visibility"])
    print("Stock:", metrics["stock_availability"])
    print("Measured searches:", metrics["measured_searches"])

    assert metrics["visibility"] == 25.0
    assert metrics["stock_availability"] == 100.0
    assert metrics["measured_searches"] == 1
    assert metrics["observed_slots"] == 8
    assert metrics["brand_slots"] == 2

    print("PASS")

    print("\n" + "=" * 65)
    print("TEST 3: November 9 data quality")

    plan = QueryPlan(
        intent="data_quality",
        start_date="2026-11-09",
        end_date="2026-11-09",
    )

    result = retrieve_evidence(plan)

    quality = result["evidence"]["E10"]["data"]

    print("Expected searches:", quality["expected_searches"])
    print("Measured searches:", quality["measured_searches"])
    print("Complete searches:", quality["complete_searches"])
    print("Incomplete:", quality["incomplete_search_count"])
    print("First-screen coverage:", quality["first_screen_coverage"])
    print("Complete coverage:", quality["complete_search_coverage"])

    assert quality["expected_searches"] == 144
    assert quality["measured_searches"] == 144
    assert quality["complete_searches"] == 89
    assert quality["incomplete_search_count"] == 55
    assert quality["first_screen_coverage"] == 100.0
    assert quality["complete_search_coverage"] == 61.81

    print("PASS")

    print("\n" + "=" * 65)
    print("TEST 4: Competitor comparison")

    plan = QueryPlan(
        intent="competitors",
        start_date="2026-11-14",
        end_date="2026-11-14",
    )

    result = retrieve_evidence(plan)

    competitors = result["evidence"]["E8"]["data"]

    for competitor in competitors:
        print(
            competitor["brand"],
            competitor["visibility"],
        )

    assert competitors[0]["brand"] == "Brawn"
    assert competitors[0]["visibility"] == 29.21

    total_share = sum(
        competitor["visibility"]
        for competitor in competitors
        if competitor["visibility"] is not None
    )

    assert abs(total_share - 100) < 0.1

    print("PASS")

    print("\n" + "=" * 65)
    print("TEST 5: Stock alerts")

    plan = QueryPlan(
        intent="stock",
        start_date="2026-11-14",
        end_date="2026-11-14",
    )

    result = retrieve_evidence(plan)

    stock = result["evidence"]["E9"]["data"]

    print("Total alerts:", stock["total_alerts"])
    print("Returned alerts:", stock["returned_alerts"])

    assert stock["total_alerts"] == 25
    assert stock["returned_alerts"] == 20

    print("PASS")

    print("\n" + "=" * 65)
    print("TEST 6: Unsupported question")

    plan = QueryPlan(
        intent="unsupported",
        start_date="2026-11-14",
        end_date="2026-11-14",
        reason="Sales revenue is not available.",
    )

    result = retrieve_evidence(plan)

    assert result["status"] == "unsupported"
    assert result["evidence"] == {}

    print("PASS")

    print("\n" + "=" * 65)
    print("TEST 7: No previous historical period")

    plan = QueryPlan(
        intent="visibility",
        start_date="2026-11-01",
        end_date="2026-11-01",
    )

    result = retrieve_evidence(plan)

    assert result["comparison_period"] is None
    assert result["evidence"]["E2"]["data"] is None
    assert result["evidence"]["E3"]["data"]["visibility"] is None

    print("PASS")

    print("\n" + "=" * 65)
    print("All evidence retrieval tests passed.")


if __name__ == "__main__":
    main()