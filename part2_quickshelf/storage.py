import json
from contextlib import closing

from database import get_connection
from config import PAGE_SIZE


def get_pending_jobs(limit=None):

    query = """
        SELECT store_id, keyword, day, status
        FROM crawl_jobs
        WHERE status != 'complete'
        ORDER BY day, store_id, keyword
    """

    params = ()

    if limit is not None:
        query += " LIMIT ?"
        params = (limit,)

    with closing(get_connection()) as conn:
        rows = conn.execute(query, params).fetchall()

        return [dict(row) for row in rows]


def recover_interrupted_jobs():

    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute("""
                UPDATE crawl_jobs
                SET status = CASE
                    WHEN EXISTS (
                        SELECT 1
                        FROM crawl_pages AS p
                        WHERE p.store_id = crawl_jobs.store_id
                          AND p.keyword = crawl_jobs.keyword
                          AND p.day = crawl_jobs.day
                    )
                    THEN 'partial'
                    ELSE 'pending'
                END,
                updated_at = CURRENT_TIMESTAMP
                WHERE status = 'in_progress'
            """)

            return cursor.rowcount


def mark_in_progress(store_id, keyword, day):

    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                UPDATE crawl_jobs
                SET status = 'in_progress',
                    last_error = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
                  AND status != 'complete'
            """, (store_id, keyword, day))


def get_checkpoint(store_id, keyword, day):

    with closing(get_connection()) as conn:

        pages = conn.execute("""
            SELECT page, reported_total, has_next
            FROM crawl_pages
            WHERE store_id = ?
              AND keyword = ?
              AND day = ?
            ORDER BY page
        """, (store_id, keyword, day)).fetchall()

        if not pages:
            return {
                "next_page": 1,
                "expected_total": None,
                "finished": False,
                "saved_pages": 0
            }

        page_numbers = [row["page"] for row in pages]

        expected_pages = list(
            range(1, len(pages) + 1)
        )

        if page_numbers != expected_pages:
            raise RuntimeError(
                "Non-contiguous saved pages detected"
            )

        totals = {
            row["reported_total"]
            for row in pages
        }

        if len(totals) != 1:
            raise RuntimeError(
                "Inconsistent saved page totals"
            )

        last_page = pages[-1]

        return {
            "next_page": last_page["page"] + 1,
            "expected_total": last_page["reported_total"],
            "finished": not bool(last_page["has_next"]),
            "saved_pages": len(pages)
        }


def save_page(response, payload):

    store_id = response.store_id
    keyword = response.keyword
    day = response.day
    page = response.page

    with closing(get_connection()) as conn:
        with conn:

            existing = conn.execute("""
                SELECT 1
                FROM crawl_pages
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
                  AND page = ?
            """, (
                store_id, keyword, day, page
            )).fetchone()

            if existing:
                return False

            conn.execute("""
                INSERT INTO crawl_pages (
                    store_id,
                    keyword,
                    day,
                    page,
                    reported_total,
                    result_count,
                    has_next,
                    raw_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                store_id,
                keyword,
                day,
                page,
                response.total,
                len(response.results),
                int(response.has_next),
                json.dumps(payload, ensure_ascii=False)
            ))

            products = [
                (
                    store_id,
                    keyword,
                    day,
                    page,
                    product.position,
                    product.product_id,
                    product.title,
                    product.brand,
                    product.price,
                    product.mrp,
                    int(product.in_stock),
                    int(product.sponsored)
                )
                for product in response.results
            ]

            conn.executemany("""
                INSERT INTO search_results (
                    store_id,
                    keyword,
                    day,
                    page,
                    position,
                    product_id,
                    title,
                    brand,
                    price,
                    mrp,
                    in_stock,
                    sponsored
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?
                )
            """, products)

            conn.execute("""
                UPDATE crawl_jobs
                SET expected_total = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
            """, (
                response.total,
                store_id,
                keyword,
                day
            ))

    return True


def mark_complete(store_id, keyword, day):

    with closing(get_connection()) as conn:
        with conn:

            job = conn.execute("""
                SELECT expected_total
                FROM crawl_jobs
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
            """, (
                store_id, keyword, day
            )).fetchone()

            if job is None:
                raise RuntimeError("Crawl job not found")

            total = job["expected_total"]

            if total is None:
                raise RuntimeError(
                    "Cannot complete an unmeasured search"
                )

            pages = conn.execute("""
                SELECT page, reported_total,
                       result_count, has_next
                FROM crawl_pages
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
                ORDER BY page
            """, (
                store_id, keyword, day
            )).fetchall()

            expected_page_count = max(
                1,
                (total + PAGE_SIZE - 1) // PAGE_SIZE
            )

            expected_pages = list(
                range(1, expected_page_count + 1)
            )

            actual_pages = [
                row["page"] for row in pages
            ]

            if actual_pages != expected_pages:
                raise RuntimeError(
                    "Cannot complete search: missing pages"
                )

            for row in pages:

                if row["reported_total"] != total:
                    raise RuntimeError(
                        "Inconsistent reported totals"
                    )

                offset = (row["page"] - 1) * PAGE_SIZE

                expected_count = min(
                    PAGE_SIZE,
                    max(0, total - offset)
                )

                if row["result_count"] != expected_count:
                    raise RuntimeError(
                        "Incorrect page result count"
                    )

                expected_has_next = (
                    row["page"] < expected_page_count
                )

                if bool(row["has_next"]) != expected_has_next:
                    raise RuntimeError(
                        "Incorrect pagination flags"
                    )

            results = conn.execute("""
                SELECT position, page
                FROM search_results
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
                ORDER BY position
            """, (
                store_id, keyword, day
            )).fetchall()

            positions = [
                row["position"] for row in results
            ]

            if positions != list(range(1, total + 1)):
                raise RuntimeError(
                    "Missing or invalid product positions"
                )

            for row in results:

                expected_page = (
                    (row["position"] - 1) // PAGE_SIZE
                ) + 1

                if row["page"] != expected_page:
                    raise RuntimeError(
                        "Product assigned to incorrect page"
                    )

            conn.execute("""
                UPDATE crawl_jobs
                SET status = 'complete',
                    last_error = NULL,
                    updated_at = CURRENT_TIMESTAMP,
                    completed_at = CURRENT_TIMESTAMP
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
            """, (
                store_id, keyword, day
            ))


def mark_failed(store_id, keyword, day, error):

    with closing(get_connection()) as conn:
        with conn:

            saved_pages = conn.execute("""
                SELECT COUNT(*)
                FROM crawl_pages
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
            """, (
                store_id, keyword, day
            )).fetchone()[0]

            status = (
                "partial" if saved_pages > 0
                else "failed"
            )

            conn.execute("""
                UPDATE crawl_jobs
                SET status = ?,
                    last_error = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE store_id = ?
                  AND keyword = ?
                  AND day = ?
                  AND status != 'complete'
            """, (
                status,
                str(error),
                store_id,
                keyword,
                day
            ))

    return status


def get_summary():

    with closing(get_connection()) as conn:

        statuses = conn.execute("""
            SELECT status, COUNT(*) AS count
            FROM crawl_jobs
            GROUP BY status
        """).fetchall()

        summary = {
            "pending": 0,
            "in_progress": 0,
            "complete": 0,
            "partial": 0,
            "failed": 0
        }

        for row in statuses:
            summary[row["status"]] = row["count"]

        summary["total_jobs"] = sum(summary.values())

        summary["saved_pages"] = conn.execute("""
            SELECT COUNT(*) FROM crawl_pages
        """).fetchone()[0]

        summary["saved_products"] = conn.execute("""
            SELECT COUNT(*) FROM search_results
        """).fetchone()[0]

        summary["empty_searches"] = conn.execute("""
            SELECT COUNT(*)
            FROM crawl_jobs
            WHERE status = 'complete'
              AND expected_total = 0
        """).fetchone()[0]

        return summary