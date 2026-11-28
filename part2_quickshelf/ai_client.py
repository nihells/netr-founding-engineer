import os
import json
import time
import random
from pathlib import Path

import httpx

from dotenv import load_dotenv
from google import genai
from google.genai import types


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

MAX_ATTEMPTS = 3
REQUEST_TIMEOUT_MS = 30000

RETRYABLE_CODES = {
    408,
    429,
    500,
    502,
    503,
    504,
}

RETRYABLE_EXCEPTIONS = (
    httpx.TimeoutException,
    httpx.NetworkError,
    httpx.RemoteProtocolError,
    TimeoutError,
    ConnectionError,
)


class AIServiceError(RuntimeError):
    pass


class AIResponseError(RuntimeError):
    pass


def get_http_status(error):

    candidates = [
        getattr(error, "code", None),
        getattr(error, "status_code", None),
        getattr(
            getattr(error, "response", None),
            "status_code",
            None,
        ),
    ]

    for candidate in candidates:

        try:
            code = int(candidate)

            if 100 <= code <= 599:
                return code

        except (TypeError, ValueError):
            continue

    return None


def is_temporary_error(error, code):

    if code is not None:
        return code in RETRYABLE_CODES

    return isinstance(
        error,
        RETRYABLE_EXCEPTIONS + (AIResponseError,),
    )


def get_retry_delay(attempt, error):

    delay = (2 ** attempt) + random.uniform(0, 1)

    response = getattr(error, "response", None)
    headers = getattr(response, "headers", None)

    if headers is not None:

        retry_after = headers.get("Retry-After")

        if retry_after is not None:

            try:
                delay = max(
                    delay,
                    float(retry_after),
                )

            except (TypeError, ValueError):
                pass

    return min(delay, 30.0)


def get_error_message(error, code):

    if code == 429:

        return (
            "AI request limit reached. "
            "Please try again later."
        )

    if code in (401, 403):

        return (
            "AI authentication failed. "
            "Check the API configuration."
        )

    if code == 400:

        return (
            "The AI provider rejected the request. "
            "Check the model configuration."
        )

    if code == 404:

        return (
            "The configured AI model is unavailable."
        )

    if code in (500, 502, 503, 504):

        return (
            "The AI provider is temporarily unavailable."
        )

    if code == 408 or isinstance(
        error,
        (httpx.TimeoutException, TimeoutError),
    ):

        return "The AI request timed out."

    if isinstance(
        error,
        (
            httpx.NetworkError,
            httpx.RemoteProtocolError,
            ConnectionError,
        ),
    ):

        return (
            "Unable to connect to the AI provider. "
            "Please check the network connection."
        )

    if isinstance(error, AIResponseError):

        return str(error)

    return "Unable to complete the AI request."


class GeminiClient:

    def __init__(self):

        self.api_key = os.getenv("GEMINI_API_KEY")

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.1-flash-lite",
        )

        if not self.api_key:

            raise AIServiceError(
                "Gemini API key is not configured."
            )

    def generate(self, prompt, json_mode=False):

        config = {
            "temperature": 0,
            "max_output_tokens": 4096,
        }

        if json_mode:

            config["response_mime_type"] = (
                "application/json"
            )

        for attempt in range(
            1,
            MAX_ATTEMPTS + 1,
        ):

            try:

                with genai.Client(
                    api_key=self.api_key,
                    http_options=types.HttpOptions(
                        timeout=REQUEST_TIMEOUT_MS,
                        retry_options=types.HttpRetryOptions(
                            attempts=1,
                        ),
                    ),
                ) as client:

                    response = (
                        client.models.generate_content(
                            model=self.model,
                            contents=prompt,
                            config=types.GenerateContentConfig(
                                **config
                            ),
                        )
                    )

                    answer = (
                        response.text or ""
                    ).strip()

                    if not answer:

                        raise AIResponseError(
                            "The AI model returned "
                            "an empty response."
                        )

                    if json_mode:

                        try:
                            return json.loads(answer)

                        except json.JSONDecodeError:

                            raise AIResponseError(
                                "The AI model returned "
                                "invalid JSON."
                            ) from None

                    return answer

            except Exception as error:

                code = get_http_status(error)

                error_type = type(error).__name__

                status = (
                    code
                    if code is not None
                    else "unknown"
                )

                temporary = is_temporary_error(
                    error,
                    code,
                )

                print(
                    f"Gemini request failed. "
                    f"Type: {error_type}. "
                    f"HTTP status: {status}. "
                    f"Attempt: {attempt}/{MAX_ATTEMPTS}. "
                    f"Retryable: {temporary}.",
                    flush=True,
                )

                if (
                    temporary
                    and attempt < MAX_ATTEMPTS
                ):

                    delay = get_retry_delay(
                        attempt,
                        error,
                    )

                    print(
                        f"Retrying in "
                        f"{delay:.1f} seconds.",
                        flush=True,
                    )

                    time.sleep(delay)

                    continue

                message = get_error_message(
                    error,
                    code,
                )

                raise AIServiceError(
                    f"{message} "
                    f"HTTP status: {status}. "
                    f"Error type: {error_type}. "
                    f"Attempts: {attempt}."
                ) from None