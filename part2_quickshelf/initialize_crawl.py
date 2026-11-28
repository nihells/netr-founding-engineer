from datetime import timedelta
from contextlib import closing

import httpx

from database import get_connection
from config import API_BASE_URL, START_DATE, END_DATE


def get_dates():
    current = START_DATE

    while current <= END_DATE:
        yield current.isoformat()
        current += timedelta(days=1)


def fetch_metadata():
    with httpx.Client(
        base_url=API_BASE_URL,
        timeout=15.0
    ) as client:

        stores_response = client.get("/v1/stores")
        stores_response.raise_for_status()

        keywords_response = client.get("/v1/keywords")
        keywords_response.raise_for_status()

        stores = stores_response.json()["stores"]
        keywords = keywords_response.json()["keywords"]

    if not stores or not keywords:
        raise ValueError("API returned empty metadata")

    store_ids = [store["store_id"] for store in stores]
    keyword_names = [item["keyword"] for item in keywords]

    if len(store_ids) != len(set(store_ids)):
        raise ValueError("Duplicate store IDs detected")

    if len(keyword_names) != len(set(keyword_names)):
        raise ValueError("Duplicate keywords detected")

    return stores, keywords


def initialize_jobs():
    print("========== CRAWLER INITIALIZATION ==========")

    stores, keywords = fetch_metadata()
    dates = list(get_dates())

    expected_jobs = len(stores) * len(keywords) * len(dates)

    print(f"API: {API_BASE_URL}")
    print(f"Stores received: {len(stores)}")
    print(f"Keywords received: {len(keywords)}")
    print(f"Historical days: {len(dates)}")
    print(f"Expected crawl jobs: {expected_jobs}")

    with closing(get_connection()) as conn:
        with conn:

            conn.executemany("""
                INSERT INTO stores (
                    store_id, name, city, lat, lng
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(store_id) DO UPDATE SET
                    name = excluded.name,
                    city = excluded.city,
                    lat = excluded.lat,
                    lng = excluded.lng
            """, [
                (
                    store["store_id"],
                    store["name"],
                    store["city"],
                    store["lat"],
                    store["lng"]
                )
                for store in stores
            ])

            conn.executemany("""
                INSERT INTO keywords (
                    keyword, monthly_searches
                )
                VALUES (?, ?)
                ON CONFLICT(keyword) DO UPDATE SET
                    monthly_searches = excluded.monthly_searches
            """, [
                (
                    item["keyword"],
                    item["monthly_searches"]
                )
                for item in keywords
            ])

            jobs = [
                (store["store_id"], item["keyword"], day)
                for day in dates
                for store in stores
                for item in keywords
            ]

            before = conn.total_changes

            conn.executemany("""
                INSERT INTO crawl_jobs (
                    store_id, keyword, day
                )
                VALUES (?, ?, ?)
                ON CONFLICT(store_id, keyword, day)
                DO NOTHING
            """, jobs)

            inserted = conn.total_changes - before

        print(f"\nNew jobs inserted: {inserted}")

        print("\n========== DATABASE SUMMARY ==========")

        for table in ["stores", "keywords", "crawl_jobs"]:
            count = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count}")

        print("\n========== JOB STATUS ==========")

        statuses = conn.execute("""
            SELECT status, COUNT(*) AS count
            FROM crawl_jobs
            GROUP BY status
            ORDER BY status
        """).fetchall()

        for row in statuses:
            print(f"{row['status']}: {row['count']}")

        integrity = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_key_errors = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        print(f"\nIntegrity check: {integrity}")
        print(f"Foreign key violations: {len(foreign_key_errors)}")

        if integrity != "ok" or foreign_key_errors:
            raise RuntimeError("Database validation failed")

    print("\nCrawler initialization completed successfully.")


if __name__ == "__main__":
    initialize_jobs()