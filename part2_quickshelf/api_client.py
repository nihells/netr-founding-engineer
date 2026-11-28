import asyncio
import random
import time
from contextlib import closing

import httpx

from config import (
    API_BASE_URL,
    REQUESTS_PER_SECOND,
    MAX_CONCURRENT_REQUESTS,
    MAX_RETRIES,
    REQUEST_TIMEOUT,
    BACKOFF_BASE
)

from database import get_connection

from validators import (
    validate_search_page,
    DataValidationError
)


class CrawlRequestError(Exception):
    pass


class RateLimiter:

    def __init__(self, requests_per_second):
        if requests_per_second <= 0:
            raise ValueError("Rate must be positive")

        self.interval = 1.0 / requests_per_second
        self.next_allowed = 0.0
        self.lock = asyncio.Lock()

    async def acquire(self):
        async with self.lock:
            now = time.monotonic()

            wait_time = self.next_allowed - now

            if wait_time > 0:
                await asyncio.sleep(wait_time)

            self.next_allowed = (
                time.monotonic() + self.interval
            )

    async def pause(self, seconds):
        async with self.lock:
            self.next_allowed = max(
                self.next_allowed,
                time.monotonic() + seconds
            )


def record_attempt(
    store_id,
    keyword,
    day,
    page,
    attempt_number,
    http_status,
    outcome,
    error_message,
    response_body,
    duration_ms
):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                INSERT INTO crawl_attempts (
                    store_id,
                    keyword,
                    day,
                    page,
                    attempt_number,
                    http_status,
                    outcome,
                    error_message,
                    response_body,
                    duration_ms
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                store_id,
                keyword,
                day,
                page,
                attempt_number,
                http_status,
                outcome,
                error_message,
                response_body,
                duration_ms
            ))


class QuickShelfClient:

    def __init__(self):
        self.rate_limiter = RateLimiter(
            REQUESTS_PER_SECOND
        )

        self.semaphore = asyncio.Semaphore(
            MAX_CONCURRENT_REQUESTS
        )

        self.client = None

    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            base_url=API_BASE_URL,
            timeout=REQUEST_TIMEOUT,
            limits=httpx.Limits(
                max_connections=MAX_CONCURRENT_REQUESTS,
                max_keepalive_connections=MAX_CONCURRENT_REQUESTS
            )
        )

        return self

    async def __aexit__(
        self, exc_type, exc_value, traceback
    ):
        if self.client is not None:
            await self.client.aclose()

    @staticmethod
    def backoff(attempt):
        delay = BACKOFF_BASE * (2 ** (attempt - 1))

        return min(delay, 30) + random.uniform(0, 0.5)

    @staticmethod
    def retry_after(response):
        try:
            return max(
                0.0,
                float(response.headers.get("Retry-After", "1"))
            )

        except (ValueError, TypeError):
            return 1.0

    async def fetch_page(
        self,
        store_id,
        keyword,
        day,
        page,
        expected_total=None
    ):
        if self.client is None:
            raise RuntimeError(
                "Use QuickShelfClient as an async context manager"
            )

        last_error = None

        for attempt in range(1, MAX_RETRIES + 2):

            http_status = None
            response_body = None
            error_message = None
            outcome = "unknown_error"
            retryable = True
            validated = None
            payload = None

            delay = self.backoff(attempt)

            async with self.semaphore:
                await self.rate_limiter.acquire()

                started = time.monotonic()

                try:
                    response = await self.client.get(
                        "/v1/search",
                        params={
                            "store": store_id,
                            "keyword": keyword,
                            "day": day,
                            "page": page
                        }
                    )

                    http_status = response.status_code
                    response_body = response.text

                    if http_status == 429:
                        outcome = "rate_limited"

                        retry_seconds = self.retry_after(
                            response
                        )

                        delay = max(delay, retry_seconds)

                        error_message = (
                            f"HTTP 429; Retry-After: "
                            f"{retry_seconds} seconds"
                        )

                        await self.rate_limiter.pause(
                            retry_seconds
                        )

                    elif http_status >= 500:
                        outcome = "server_error"

                        error_message = (
                            f"HTTP {http_status}"
                        )

                    elif http_status != 200:
                        outcome = "http_error"

                        error_message = (
                            f"Unexpected HTTP {http_status}"
                        )

                        retryable = http_status == 408

                    else:
                        try:
                            payload = response.json()

                            validated = validate_search_page(
                                payload,
                                store_id=store_id,
                                keyword=keyword,
                                day=day,
                                page=page,
                                expected_total=expected_total
                            )

                            outcome = "success"

                        except (
                            ValueError,
                            DataValidationError
                        ) as exc:
                            outcome = "validation_error"
                            error_message = str(exc)

                except httpx.TimeoutException as exc:
                    outcome = "timeout"
                    error_message = str(exc)

                except httpx.RequestError as exc:
                    outcome = "network_error"
                    error_message = str(exc)

                duration_ms = round(
                    (time.monotonic() - started) * 1000,
                    2
                )

            record_attempt(
                store_id=store_id,
                keyword=keyword,
                day=day,
                page=page,
                attempt_number=attempt,
                http_status=http_status,
                outcome=outcome,
                error_message=error_message,
                response_body=response_body,
                duration_ms=duration_ms
            )

            if outcome == "success":
                return validated, payload

            last_error = error_message or outcome

            if not retryable:
                break

            if attempt <= MAX_RETRIES:
                print(
                    f"[RETRY] {store_id} | {keyword} | "
                    f"{day} | page {page} | "
                    f"{outcome} | waiting {delay:.2f}s"
                )

                await asyncio.sleep(delay)

        raise CrawlRequestError(
            f"{store_id} | {keyword} | {day} | "
            f"page {page}: {last_error}"
        )