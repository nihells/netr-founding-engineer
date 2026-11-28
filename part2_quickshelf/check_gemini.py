import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


def main():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("ERROR: GEMINI_API_KEY is missing.")
        return

    print("API key loaded successfully.")
    print("Connecting to Gemini...")

    try:
        with genai.Client(api_key=api_key) as client:
            models = []

            for model in client.models.list():
                actions = model.supported_actions or []

                if "generateContent" in actions:
                    models.append(model.name)

            print("\nAvailable generation models:")
            print("-" * 50)

            for name in models:
                print(name)

            print("-" * 50)
            print(f"Available models: {len(models)}")
            print("Gemini model discovery successful.")

    except Exception as error:
        print("Gemini connection failed.")
        print(f"Error type: {type(error).__name__}")

        code = getattr(error, "code", None)

        if code is not None:
            print(f"Error code: {code}")


if __name__ == "__main__":
    main()