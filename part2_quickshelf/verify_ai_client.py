import json

from ai_client import GeminiClient, AIServiceError


def main():

    client = GeminiClient()

    print("Model:", client.model)

    print("\nTest 1: Plain text generation")

    answer = client.generate(
        "Reply with exactly: AI client ready."
    )

    print(answer)

    assert answer == "AI client ready."

    print("PASS: Text generation")

    print("\nTest 2: Structured JSON generation")

    result = client.generate(
        """
        Return a JSON object containing exactly these fields:

        {
            "intent": "visibility",
            "keyword": "protein bar",
            "start_date": "2026-11-08",
            "end_date": "2026-11-14"
        }

        Return JSON only.
        """,
        json_mode=True,
    )

    print(json.dumps(result, indent=2))

    assert isinstance(result, dict)
    assert result["intent"] == "visibility"
    assert result["keyword"] == "protein bar"
    assert result["start_date"] == "2026-11-08"
    assert result["end_date"] == "2026-11-14"

    print("PASS: Structured JSON generation")

    print("\nAll AI client tests passed.")


if __name__ == "__main__":

    try:
        main()

    except AIServiceError as error:
        print("AI test failed:", error)
        raise SystemExit(1)