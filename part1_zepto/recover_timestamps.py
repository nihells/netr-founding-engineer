import base64
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import ijson

from extract_har import redact_sensitive


BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "raw_responses"
HAR_DIR = BASE_DIR / "har_captures"
RECAPTURE_DIR = BASE_DIR / "recaptures"
OUTPUT_DIR = BASE_DIR / "output"

MANIFEST_PATH = OUTPUT_DIR / "capture_timestamps.json"

SEARCH_HOST = "bff-gateway.zepto.com"

SEARCH_PATH = (
    "/search-federator-service/api/v1/search"
)

LOCALITIES = {
    "koramangala",
    "whitefield",
    "yelahanka",
}


def response_hash(data):
    canonical = json.dumps(
        data,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )

    return hashlib.sha256(
        canonical.encode("utf-8")
    ).hexdigest()


def normalize_timestamp(value):
    if not isinstance(value, str):
        return None

    try:
        timestamp = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if timestamp.tzinfo is None:
            return None

        return timestamp.astimezone(
            timezone.utc
        ).isoformat()

    except ValueError:
        return None


def load_raw_responses():
    records = {}
    lookup = defaultdict(list)

    for path in sorted(RAW_DIR.glob("*.json")):
        locality, separator, remainder = (
            path.stem.partition("_")
        )

        if not separator or locality not in LOCALITIES:
            continue

        keyword, separator, page_text = (
            remainder.rpartition("_page_")
        )

        if not separator or not page_text.isdigit():
            continue

        with path.open(
            "r", encoding="utf-8"
        ) as file:
            data = json.load(file)

        page = int(page_text)

        if data.get("currentPage") != page:
            raise ValueError(
                f"Page mismatch: {path.name}"
            )

        digest = response_hash(data)

        normalized_keyword = (
            keyword.replace("_", " ").casefold()
        )

        key = (
            locality,
            normalized_keyword,
            page,
            digest,
        )

        records[path.name] = {
            "locality": locality,
            "keyword": normalized_keyword,
            "page": page,
            "sha256": digest,
            "candidates": [],
        }

        lookup[key].append(path.name)

    if not records:
        raise RuntimeError(
            "No existing raw responses found."
        )

    return records, lookup


def read_search_response(entry):
    request = entry.get("request", {})
    response = entry.get("response", {})

    url = urlparse(
        request.get("url", "")
    )

    if url.hostname != SEARCH_HOST:
        return None

    if url.path != SEARCH_PATH:
        return None

    if request.get("method") != "GET":
        return None

    if response.get("status") != 200:
        return None

    params = parse_qs(url.query)

    keyword = params.get(
        "query", [""]
    )[0].strip().casefold()

    if not keyword:
        return None

    content = response.get("content", {})
    body = content.get("text")

    if not isinstance(body, str) or not body:
        return None

    try:
        if content.get("encoding") == "base64":
            body = base64.b64decode(
                body
            ).decode("utf-8")

        data = json.loads(body)

    except (ValueError, UnicodeError):
        return None

    if not isinstance(data, dict):
        return None

    if not isinstance(data.get("layout"), list):
        return None

    if data.get("isProductGridEnabled") is not True:
        return None

    page = data.get("currentPage")

    if type(page) is not int or page < 0:
        return None

    requested_page = params.get(
        "pageNumber", [None]
    )[0]

    if (
        requested_page is not None
        and requested_page != str(page)
    ):
        return None

    timestamp = normalize_timestamp(
        entry.get("startedDateTime")
    )

    if timestamp is None:
        return None

    clean_data = redact_sensitive(data)

    return {
        "keyword": keyword,
        "page": page,
        "sha256": response_hash(clean_data),
        "timestamp": timestamp,
    }


def scan_har(path, records, lookup):
    locality = path.stem.partition("_")[0]

    if locality not in LOCALITIES:
        return 0

    source = path.relative_to(
        BASE_DIR
    ).as_posix()

    print(f"\nScanning: {source}")

    entries_seen = 0
    matches = 0

    with path.open("rb") as file:
        prefix = file.read(3)

        if prefix != b"\xef\xbb\xbf":
            file.seek(0)

        entries = ijson.items(
            file,
            "log.entries.item",
            use_float=True,
        )

        for entry in entries:
            entries_seen += 1

            result = read_search_response(entry)

            if result is None:
                continue

            key = (
                locality,
                result["keyword"],
                result["page"],
                result["sha256"],
            )

            for filename in lookup.get(key, []):
                candidate = {
                    "timestamp": result["timestamp"],
                    "source": source,
                }

                if candidate not in records[
                    filename
                ]["candidates"]:
                    records[filename][
                        "candidates"
                    ].append(candidate)

                    matches += 1

    print("Network entries scanned:", entries_seen)
    print("Matching responses:", matches)

    return matches


def resolve_timestamps(records):
    manifest = {}

    for filename, record in sorted(
        records.items()
    ):
        candidates = record["candidates"]

        timestamps = sorted({
            candidate["timestamp"]
            for candidate in candidates
        })

        if len(timestamps) == 1:
            timestamp = timestamps[0]
            status = "verified"
            timestamp_source = "har_startedDateTime"

        elif len(timestamps) > 1:
            timestamp = None
            status = "ambiguous"
            timestamp_source = "unavailable"

        else:
            timestamp = None
            status = "not_found"
            timestamp_source = "unavailable"

        manifest[filename] = {
            "sha256": record["sha256"],
            "crawled_at": timestamp,
            "status": status,
            "timestamp_source": timestamp_source,
            "candidate_count": len(candidates),
            "distinct_timestamp_count": len(timestamps),
            "sources": sorted({
                candidate["source"]
                for candidate in candidates
            }),
            "candidate_timestamps": timestamps,
        }

    return manifest


def main():
    OUTPUT_DIR.mkdir(
        parents=True, exist_ok=True
    )

    records, lookup = load_raw_responses()

    print("Raw response files:", len(records))

    har_files = (
        sorted(RECAPTURE_DIR.glob("*.har"))
        + sorted(HAR_DIR.glob("*.har"))
    )

    if not har_files:
        raise RuntimeError(
            "No HAR files available."
        )

    print("HAR files available:", len(har_files))

    total_matches = 0
    failed_files = []

    for path in har_files:
        try:
            total_matches += scan_har(
                path,
                records,
                lookup,
            )

        except (
            OSError,
            ValueError,
            ijson.JSONError,
            OverflowError,
        ) as error:
            failed_files.append({
                "file": path.relative_to(
                    BASE_DIR
                ).as_posix(),
                "error_type": type(error).__name__,
            })

            print(
                "Unable to finish scanning:",
                path.name,
                type(error).__name__,
            )

    manifest = resolve_timestamps(records)

    verified = sum(
        record["status"] == "verified"
        for record in manifest.values()
    )

    ambiguous = sum(
        record["status"] == "ambiguous"
        for record in manifest.values()
    )

    not_found = sum(
        record["status"] == "not_found"
        for record in manifest.values()
    )

    summary = {
        "raw_response_files": len(records),
        "har_files": len(har_files),
        "matching_entries": total_matches,
        "verified_timestamps": verified,
        "ambiguous_timestamps": ambiguous,
        "timestamps_not_found": not_found,
        "failed_har_files": failed_files,
    }

    output = {
        "summary": summary,
        "responses": manifest,
    }

    temporary_path = MANIFEST_PATH.with_suffix(
        ".json.tmp"
    )

    temporary_path.write_text(
        json.dumps(output, indent=2),
        encoding="utf-8",
    )

    temporary_path.replace(MANIFEST_PATH)

    print("\n========== TIMESTAMP RECOVERY ==========")

    print("Raw responses:", len(records))
    print("Verified timestamps:", verified)
    print("Ambiguous timestamps:", ambiguous)
    print("Timestamps not found:", not_found)
    print("Failed HAR files:", len(failed_files))

    print("\nUnresolved responses:")

    for filename, record in manifest.items():
        if record["status"] != "verified":
            print(filename, "|", record["status"])

    print("\nManifest saved to:", MANIFEST_PATH)

    if failed_files:
        print(
            "WARNING: Some HAR files could not "
            "be fully scanned."
        )


if __name__ == "__main__":
    main()