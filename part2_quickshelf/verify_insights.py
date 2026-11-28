from insights import build_dashboard


def main():

    dashboard = build_dashboard()

    print("========== DASHBOARD SUMMARY ==========")

    print(
        "Reporting date:",
        dashboard["reporting_day"]
    )

    print(
        "Visibility:",
        dashboard["metrics"]["visibility"]
    )

    print(
        "Visibility change:",
        dashboard["changes"]["visibility"]
    )

    print(
        "Organic change:",
        dashboard["changes"]["organic_visibility"]
    )

    print(
        "Sponsored change:",
        dashboard["changes"]["sponsored_visibility"]
    )

    print(
        "Stock change:",
        dashboard["changes"]["stock_availability"]
    )

    assert dashboard["metrics"]["visibility"] == 26.30

    assert dashboard["changes"]["visibility"] == -0.55

    assert len(dashboard["trends"]) == 14

    assert len(dashboard["keywords"]) == 12

    assert len(dashboard["stores"]) == 12

    assert len(dashboard["cities"]) == 2

    print("\nDashboard summary verification: PASSED")

    print("\n========== DAILY TRENDS ==========")

    for item in dashboard["trends"]:

        print(
            f"{item['day']} | "
            f"Visibility: {item['visibility']}% | "
            f"Organic: {item['organic_visibility']}% | "
            f"Sponsored: {item['sponsored_visibility']}% | "
            f"Coverage: {item['first_screen_coverage']}%"
        )

    print("\n========== KEYWORD PERFORMANCE ==========")

    for item in dashboard["keywords"]:

        print(
            f"{item['keyword']} | "
            f"Volume: {item['monthly_searches']} | "
            f"Visibility: {item['visibility']}% | "
            f"Change: {item['visibility_change']} pp"
        )

    print("\n========== STORE PERFORMANCE ==========")

    for item in dashboard["stores"]:

        print(
            f"{item['store_id']} | "
            f"{item['store_name']} | "
            f"{item['city']} | "
            f"Visibility: {item['visibility']}% | "
            f"Change: {item['visibility_change']} pp"
        )

    print("\n========== COMPETITOR COMPARISON ==========")

    total_share = 0

    for item in dashboard["competitors"]:

        if item["visibility"] is not None:
            total_share += item["visibility"]

        print(
            f"{item['brand']} | "
            f"Visibility: {item['visibility']}% | "
            f"Change: {item['visibility_change']} pp"
        )

    print(
        f"\nCombined brand share: {total_share:.2f}%"
    )

    assert abs(total_share - 100) < 0.1

    print("Competitor share verification: PASSED")

    print("\n========== STOCK ALERTS ==========")

    alerts = dashboard["stock_alerts"]

    print(f"Total unique SKU-store alerts: {len(alerts)}")

    for item in alerts[:10]:

        print(
            f"{item['product_id']} | "
            f"{item['title']} | "
            f"{item['store_name']} | "
            f"{item['status']} | "
            f"Keywords: {item['out_of_stock_keywords']}"
        )

    print("\n========== FILTER VERIFICATION ==========")

    filtered = build_dashboard(
        keyword="protein bar",
        store_id="S01",
        reporting_day="2026-11-05"
    )

    assert filtered["metrics"]["visibility"] == 25.0

    assert filtered["metrics"]["expected_searches"] == 1

    print("Known sample filter verification: PASSED")

    print("\nAll insight verification checks passed.")


if __name__ == "__main__":
    main()