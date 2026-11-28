from contextlib import closing
from database import get_connection


def print_rows(conn, title, query):

    print(f"\n========== {title} ==========")

    rows = conn.execute(query).fetchall()

    if not rows:
        print("No records found")
        return

    for row in rows:
        print(" | ".join(
            f"{key}: {row[key]}"
            for key in row.keys()
        ))


def main():

    with closing(get_connection()) as conn:

        print("========== DATABASE INTEGRITY ==========")

        integrity = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_keys = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        print(f"Integrity check: {integrity}")
        print(f"Foreign key violations: {len(foreign_keys)}")

        print_rows(
            conn,
            "JOB STATUS",
            """
            SELECT status, COUNT(*) AS count
            FROM crawl_jobs
            GROUP BY status
            """
        )

        print_rows(
            conn,
            "REQUEST OUTCOMES",
            """
            SELECT
                outcome,
                http_status,
                COUNT(*) AS count
            FROM crawl_attempts
            GROUP BY outcome, http_status
            ORDER BY count DESC
            """
        )

        print_rows(
            conn,
            "PARTIAL AND FAILED SEARCHES",
            """
            SELECT
                store_id,
                keyword,
                day,
                status,
                expected_total,
                last_error
            FROM crawl_jobs
            WHERE status IN ('partial', 'failed')
            ORDER BY day, store_id, keyword
            """
        )

        print_rows(
            conn,
            "FIRST SCREEN COVERAGE",
            """
            SELECT
                COUNT(*) AS total_searches,

                SUM(CASE WHEN p.page IS NOT NULL
                    THEN 1 ELSE 0 END)
                    AS measured_searches,

                SUM(CASE WHEN p.page IS NULL
                    THEN 1 ELSE 0 END)
                    AS unmeasured_searches,

                SUM(CASE WHEN p.reported_total = 0
                    THEN 1 ELSE 0 END)
                    AS measured_empty_searches

            FROM crawl_jobs j

            LEFT JOIN crawl_pages p
                ON j.store_id = p.store_id
                AND j.keyword = p.keyword
                AND j.day = p.day
                AND p.page = 1
            """
        )

        print_rows(
            conn,
            "COVERAGE BY DATE",
            """
            SELECT
                day,
                COUNT(*) AS total_jobs,

                SUM(CASE WHEN status = 'complete'
                    THEN 1 ELSE 0 END) AS complete,

                SUM(CASE WHEN status = 'partial'
                    THEN 1 ELSE 0 END) AS partial,

                SUM(CASE WHEN status = 'failed'
                    THEN 1 ELSE 0 END) AS failed

            FROM crawl_jobs
            GROUP BY day
            ORDER BY day
            """
        )

        print_rows(
            conn,
            "DUPLICATE PRODUCT POSITIONS",
            """
            SELECT
                store_id,
                keyword,
                day,
                position,
                COUNT(*) AS duplicates
            FROM search_results
            GROUP BY store_id, keyword, day, position
            HAVING COUNT(*) > 1
            """
        )

        print_rows(
            conn,
            "COMPLETE SEARCH COUNT MISMATCHES",
            """
            SELECT
                j.store_id,
                j.keyword,
                j.day,
                j.expected_total,
                COUNT(r.position) AS actual_total

            FROM crawl_jobs j

            LEFT JOIN search_results r
                ON j.store_id = r.store_id
                AND j.keyword = r.keyword
                AND j.day = r.day

            WHERE j.status = 'complete'

            GROUP BY
                j.store_id,
                j.keyword,
                j.day,
                j.expected_total

            HAVING j.expected_total IS NULL
                OR COUNT(r.position) != j.expected_total
            """
        )

        print_rows(
            conn,
            "PAGE COUNT MISMATCHES",
            """
            SELECT
                p.store_id,
                p.keyword,
                p.day,
                p.page,
                p.result_count,
                COUNT(r.position) AS actual_count

            FROM crawl_pages p

            LEFT JOIN search_results r
                ON p.store_id = r.store_id
                AND p.keyword = r.keyword
                AND p.day = r.day
                AND p.page = r.page

            GROUP BY
                p.store_id,
                p.keyword,
                p.day,
                p.page,
                p.result_count

            HAVING COUNT(r.position) != p.result_count
            """
        )

        print_rows(
            conn,
            "RAW BRAND DISTRIBUTION",
            """
            SELECT
                brand,
                COUNT(*) AS product_records
            FROM search_results
            GROUP BY brand
            ORDER BY product_records DESC
            """
        )

        print_rows(
            conn,
            "PRODUCT STOCK DISTRIBUTION",
            """
            SELECT
                in_stock,
                COUNT(*) AS count
            FROM search_results
            GROUP BY in_stock
            """
        )

        print_rows(
            conn,
            "SPONSORED DISTRIBUTION",
            """
            SELECT
                sponsored,
                COUNT(*) AS count
            FROM search_results
            GROUP BY sponsored
            """
        )

        print_rows(
            conn,
            "PEAKFUEL BRAND VARIANTS",
            """
            SELECT
                brand,
                COUNT(*) AS count
            FROM search_results
            WHERE LOWER(brand) LIKE '%peak%'
            GROUP BY brand
            ORDER BY count DESC
            """
        )

        print("\n========== AUDIT FINISHED ==========")


if __name__ == "__main__":
    main()