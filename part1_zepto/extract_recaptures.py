import json
import base64
import re
from pathlib import Path
from urllib.parse import urlparse, parse_qs


BASE_DIR = Path(__file__).resolve().parent
HAR_DIR = BASE_DIR / "recaptures"
RAW_DIR = BASE_DIR / "recaptured_responses"

LOCALITIES = {
    "koramangala",
    "whitefield",
    "yelahanka",
}

SENSITIVE_KEYS = {
    "usersessionid",
    "sessionid",
    "userid",
    "deviceid",
    "authorization",
    "cookie",
    "setcookie",
    "csrftoken",
    "accesstoken",
    "refreshtoken",
    "authtoken",
    "signature",
    "password",
    "email",
    "phonenumber",
    "mobile",
    "address",
    "addressid",
    "latitude",
    "longitude",
}


def redact_sensitive(data):
    if isinstance(data, dict):
        result = {}

        for key, value in data.items():
            normalized = re.sub(
                r"[^a-z0-9]", "", key.lower()
            )

            if normalized in SENSITIVE_KEYS:
                result[key] = "[REDACTED]"
            else:
                result[key] = redact_sensitive(value)

        return result

    if isinstance(data, list):
        return [
            redact_sensitive(item)
            for item in data
        ]

    return data


def extract_har(path):
    locality, separator, keyword = path.stem.partition("_")

    if not separator or locality not in LOCALITIES:
        print("Invalid HAR filename:", path.name)
        return 0

    expected_keyword = keyword.replace("_", " ").casefold()

    with path.open("r", encoding="utf-8-sig") as file:
        har = json.load(file)

    entries = har.get("log", {}).get("entries", [])

    pages = {}
    duplicates = 0
    skipped = 0

    print("\nProcessing:", path.name)
    print("Total network entries:", len(entries))

    for entry in entries:
        request = entry.get("request", {})
        response = entry.get("response", {})

        url = urlparse(request.get("url", ""))

        if url.hostname != "bff-gateway.zepto.com":
            continue

        if url.path != (
            "/search-federator-service/api/v1/search"
        ):
            continue

        if request.get("method") != "GET":
            continue

        if response.get("status") != 200:
            skipped += 1
            continue

        params = parse_qs(url.query)

        query = params.get("query", [""])[0]

        if query.strip().casefold() != expected_keyword:
            continue

        content = response.get("content", {})
        body = content.get("text")

        if not body:
            skipped += 1
            continue

        try:
            if content.get("encoding") == "base64":
                body = base64.b64decode(body).decode("utf-8")

            data = json.loads(body)

        except (ValueError, UnicodeError):
            skipped += 1
            continue

        if not isinstance(data, dict):
            skipped += 1
            continue

        if not isinstance(data.get("layout"), list):
            skipped += 1
            continue

        if data.get("isProductGridEnabled") is not True:
            skipped += 1
            continue

        page = data.get("currentPage")

        if not isinstance(page, int) or page < 0:
            skipped += 1
            continue

        requested_page = params.get(
            "pageNumber", [None]
        )[0]

        if requested_page is not None:
            if requested_page != str(page):
                skipped += 1
                continue

        if page in pages:
            duplicates += 1

        # Keep the latest matching response for each page.
        pages[page] = data

    saved = 0

    for page, data in sorted(pages.items()):
        filename = (
            f"{locality}_{keyword}_page_{page}.json"
        )

        destination = RAW_DIR / filename

        if destination.exists():
            print("Already exists, skipping:", filename)
            continue

        clean_data = redact_sensitive(data)

        destination.write_text(
            json.dumps(
                clean_data,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        saved += 1

        print(
            f"Saved page {page} | "
            f"Products: {data.get('pageProductCount')} | "
            f"End: {data.get('hasReachedEnd')}"
        )

    print("Matching pages:", len(pages))
    print("Duplicate page responses:", duplicates)
    print("Skipped invalid responses:", skipped)
    print("New JSON files saved:", saved)

    return saved


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    files = sorted(HAR_DIR.glob("*.har"))

    if not files:
        print("No HAR files found.")
        return

    total_saved = 0

    for path in files:
        total_saved += extract_har(path)

    print("\n========== EXTRACTION SUMMARY ==========")
    print("HAR files processed:", len(files))
    print("New JSON files saved:", total_saved)


if __name__ == "__main__":
    main()