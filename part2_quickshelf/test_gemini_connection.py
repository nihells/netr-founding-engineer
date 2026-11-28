import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


def main():
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key:
        raise SystemExit("ERROR: GEMINI_API_KEY is missing.")

    print(f"Selected model: {model}")
    print("Testing Gemini generation...")

    started_at = time.perf_counter()

    try:
        with genai.Client(api_key=api_key) as client:
            response = client.models.generate_content(
                model=model,
                contents=(
                    "Reply with exactly this sentence: "
                    "Peakfuel AI connection successful."
                ),
                config=types.GenerateContentConfig(
                    temperature=0,
                    max_output_tokens=1024,
                ),
            )

            answer = (response.text or "").strip()

            elapsed = time.perf_counter() - started_at

            if not answer:
                raise RuntimeError("Model returned an empty response.")

            print("\nModel response:")
            print(answer)

            print(f"\nResponse time: {elapsed:.2f} seconds")

            if answer == "Peakfuel AI connection successful.":
                print("Generation test: PASSED")
            else:
                print("Generation succeeded, but exact response test failed.")

            if response.usage_metadata:
                print("\nToken usage:")
                print(
                    "Input tokens:",
                    response.usage_metadata.prompt_token_count,
                )
                print(
                    "Output tokens:",
                    response.usage_metadata.candidates_token_count,
                )

    except Exception as error:
        print("\nGeneration test: FAILED")
        print("Error type:", type(error).__name__)
        print("Error code:", getattr(error, "code", "N/A"))
        raise SystemExit(1)


if __name__ == "__main__":
    main()