from ai_planner import create_query_plan


def run_test(question, expected, filters=None):

    print("\n" + "=" * 65)
    print("Question:", question)

    plan = create_query_plan(
        question=question,
        reporting_day="2026-11-14",
        filters=filters,
    )

    print("\nGenerated query plan:")
    print(plan.model_dump_json(indent=2))

    actual = plan.model_dump(mode="json")

    for field, expected_value in expected.items():

        actual_value = actual[field]

        assert actual_value == expected_value, (
            f"{field}: expected {expected_value!r}, "
            f"received {actual_value!r}"
        )

    print("PASS")


def main():

    run_test(
        "How did we do on protein bar this week?",
        {
            "intent": "visibility",
            "keyword": "protein bar",
            "start_date": "2026-11-08",
            "end_date": "2026-11-14",
        },
    )

    run_test(
        "Which competitor performed best yesterday?",
        {
            "intent": "competitors",
            "start_date": "2026-11-13",
            "end_date": "2026-11-13",
        },
    )

    run_test(
        "Which products are out of stock in Pune?",
        {
            "intent": "stock",
            "city": "Pune",
            "start_date": "2026-11-14",
            "end_date": "2026-11-14",
        },
    )

    run_test(
        "What was our total sales revenue yesterday?",
        {
            "intent": "unsupported",
        },
    )

    run_test(
        "Can I trust the data for November 9, 2026?",
        {
            "intent": "data_quality",
            "start_date": "2026-11-09",
            "end_date": "2026-11-09",
        },
    )

    run_test(
        "What was our visibility?",
        {
            "intent": "visibility",
            "city": "Bengaluru",
            "keyword": "protein bar",
        },
        filters={
            "city": "Bengaluru",
            "keyword": "protein bar",
        },
    )

    print("\n" + "=" * 65)
    print("All query planner tests passed.")


if __name__ == "__main__":
    main()