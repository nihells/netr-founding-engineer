import json

from ai_assistant import ask_question


def run_question(question):

    print("\n" + "=" * 75)
    print("QUESTION:")
    print(question)

    result = ask_question(
        question=question,
        reporting_day="2026-11-14",
    )

    print("\nAI ANSWER:")
    print(result["answer"])

    print("\nSTATUS:")
    print(result["status"])

    print("\nQUERY PLAN:")
    print(
        json.dumps(
            result["query_plan"],
            indent=2,
        )
    )

    print("\nEVIDENCE REFERENCES:")
    print(result["evidence_ids"])

    print("\nRESPONSE TIME:")
    print(
        f"{result['response_time_ms'] / 1000:.2f} seconds"
    )

    return result


def main():

    result = run_question(
        "What was Peakfuel's overall visibility "
        "on November 14, 2026?"
    )

    assert result["status"] == "ok"
    assert "E1" in result["evidence_ids"]

    metrics = result["evidence"]["E1"]["data"]

    assert metrics["visibility"] == 26.30

    assert (
        "26.30" in result["answer"]
        or "26.3" in result["answer"]
    )

    print("\nTEST 1: PASSED")

    result = run_question(
        "Can I trust the first-screen data "
        "for November 9, 2026? "
        "How many searches were incomplete?"
    )

    assert result["status"] == "ok"
    assert "E10" in result["evidence_ids"]

    quality = result["evidence"]["E10"]["data"]

    assert quality["incomplete_search_count"] == 55
    assert quality["first_screen_coverage"] == 100.0

    assert "55" in result["answer"]
    assert "100" in result["answer"]

    print("\nTEST 2: PASSED")

    result = run_question(
        "What was our sales revenue yesterday?"
    )

    assert result["status"] == "unsupported"
    assert result["evidence"] == {}

    print("\nTEST 3: PASSED")

    print("\n" + "=" * 75)
    print("All AI assistant integration tests passed.")


if __name__ == "__main__":
    main()