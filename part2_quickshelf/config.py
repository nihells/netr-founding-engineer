import os
from datetime import date

from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv(
    "QUICKSHELF_API_URL",
    "http://127.0.0.1:8765"
).rstrip("/")

START_DATE = date(2026, 11, 1)
END_DATE = date(2026, 11, 14)

TARGET_BRAND = "Peakfuel"

PAGE_SIZE = 8
MAX_PAGES = 3

REQUESTS_PER_SECOND = 10
MAX_CONCURRENT_REQUESTS = 8

MAX_RETRIES = 4
REQUEST_TIMEOUT = 15.0
BACKOFF_BASE = 1.0