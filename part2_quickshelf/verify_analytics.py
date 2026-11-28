import json

from analytics import get_metrics


def show_metrics(title, metrics):

    print(f"\n========== {title} ==========")

    print(
        json.dumps(
            metrics,
            indent=2
        )
    )


def main():

    sample = get_metrics(
        start_date="2026-11-05",
        end_date="2026-11-05",
        keyword="protein bar",
        store_id="S01"
    )

    show_metrics(
        "KNOWN API SAMPLE",
        sample
    )

    assert sample["visibility"] == 25.0
    assert sample["organic_visibility"] == 25.0
    assert sample["sponsored_visibility"] == 0.0
    assert sample["stock_availability"] == 100.0
    assert sample["observed_slots"] == 8
    assert sample["brand_slots"] == 2

    print("\nKnown sample verification: PASSED")

    historical = get_metrics(
        start_date="2026-11-01",
        end_date="2026-11-14"
    )

    show_metrics(
        "FULL HISTORICAL PERIOD",
        historical
    )

    assert historical["expected_searches"] == 2016
    assert historical["measured_searches"] == 2016
    assert historical["unmeasured_searches"] == 0
    assert historical["empty_searches"] == 70
    assert historical["complete_searches"] == 1961
    assert historical["first_screen_coverage"] == 100.0
    assert historical["complete_search_coverage"] == 97.27

    print("\nHistorical coverage verification: PASSED")

    latest = get_metrics(
        start_date="2026-11-14",
        end_date="2026-11-14"
    )

    show_metrics(
        "LATEST DAY",
        latest
    )

    previous = get_metrics(
        start_date="2026-11-13",
        end_date="2026-11-13"
    )

    show_metrics(
        "PREVIOUS DAY",
        previous
    )

    if (
        latest["visibility"] is not None
        and previous["visibility"] is not None
    ):

        change = round(
            latest["visibility"]
            - previous["visibility"],
            2
        )

        print(
            f"\nDaily visibility change: "
            f"{change:+.2f} percentage points"
        )

    print("\nAnalytics verification completed.")


if __name__ == "__main__":
    main()