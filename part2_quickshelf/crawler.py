import argparse
import asyncio
import time

from api_client import (
    QuickShelfClient,
    CrawlRequestError
)

from config import (
    MAX_CONCURRENT_REQUESTS,
    MAX_PAGES
)

from storage import (
    get_pending_jobs,
    recover_interrupted_jobs,
    mark_in_progress,
    get_checkpoint,
    save_page,
    mark_complete,
    mark_failed,
    get_summary
)


async def crawl_job(client, job):

    store_id = job["store_id"]
    keyword = job["keyword"]
    day = job["day"]

    mark_in_progress(store_id, keyword, day)

    checkpoint = get_checkpoint(
        store_id, keyword, day
    )

    page = checkpoint["next_page"]
    expected_total = checkpoint["expected_total"]

    if checkpoint["saved_pages"] > 0:
        print(
            f"[RESUME] {store_id} | {keyword} | "
            f"{day} | saved pages: "
            f"{checkpoint['saved_pages']}"
        )

    try:

        if checkpoint["finished"]:
            mark_complete(store_id, keyword, day)
            return "complete"

        while page <= MAX_PAGES:

            response, payload = await client.fetch_page(
                store_id=store_id,
                keyword=keyword,
                day=day,
                page=page,
                expected_total=expected_total
            )

            save_page(response, payload)

            expected_total = response.total

            if not response.has_next:

                mark_complete(
                    store_id, keyword, day
                )

                return "complete"

            page += 1

        raise RuntimeError(
            "Maximum page limit reached before search ended"
        )

    except (CrawlRequestError, RuntimeError) as exc:

        status = mark_failed(
            store_id,
            keyword,
            day,
            exc
        )

        print(
            f"[{status.upper()}] "
            f"{store_id} | {keyword} | "
            f"{day} | {exc}"
        )

        return status


def print_summary():

    summary = get_summary()

    print("\n========== CRAWL SUMMARY ==========")

    print(f"Total jobs: {summary['total_jobs']}")
    print(f"Complete: {summary['complete']}")
    print(f"Partial: {summary['partial']}")
    print(f"Failed: {summary['failed']}")
    print(f"Pending: {summary['pending']}")
    print(f"In progress: {summary['in_progress']}")
    print(f"Saved pages: {summary['saved_pages']}")
    print(f"Saved products: {summary['saved_products']}")
    print(f"Valid empty searches: {summary['empty_searches']}")

    if summary["total_jobs"]:

        coverage = (
            summary["complete"]
            / summary["total_jobs"]
        ) * 100

        print(f"Complete-search coverage: {coverage:.2f}%")


async def run_crawler(limit=None):

    started = time.monotonic()

    recovered = recover_interrupted_jobs()

    jobs = get_pending_jobs(limit)

    print("========== QUICKSHELF CRAWLER ==========")

    print(f"Recovered interrupted jobs: {recovered}")
    print(f"Jobs selected: {len(jobs)}")
    print(f"Concurrent workers: {MAX_CONCURRENT_REQUESTS}")

    if not jobs:

        print("No remaining jobs to crawl.")

        print_summary()

        return

    queue = asyncio.Queue()

    for job in jobs:
        queue.put_nowait(job)

    progress = {
        "processed": 0,
        "complete": 0,
        "partial": 0,
        "failed": 0
    }

    async with QuickShelfClient() as client:

        async def worker():

            while True:

                try:
                    job = queue.get_nowait()

                except asyncio.QueueEmpty:
                    return

                try:

                    status = await crawl_job(
                        client, job
                    )

                    progress["processed"] += 1
                    progress[status] += 1

                    processed = progress["processed"]

                    if (
                        processed % 25 == 0
                        or processed == len(jobs)
                    ):

                        elapsed = (
                            time.monotonic() - started
                        )

                        print(
                            f"[PROGRESS] "
                            f"{processed}/{len(jobs)} | "
                            f"Complete: "
                            f"{progress['complete']} | "
                            f"Partial: "
                            f"{progress['partial']} | "
                            f"Failed: "
                            f"{progress['failed']} | "
                            f"Elapsed: {elapsed:.1f}s"
                        )

                finally:
                    queue.task_done()

        workers = [
            asyncio.create_task(worker())
            for _ in range(
                min(
                    MAX_CONCURRENT_REQUESTS,
                    len(jobs)
                )
            )
        ]

        try:
            await asyncio.gather(*workers)

        finally:
            for task in workers:
                if not task.done():
                    task.cancel()

            await asyncio.gather(
                *workers,
                return_exceptions=True
            )

    print_summary()

    elapsed = time.monotonic() - started

    print(f"\nTotal execution time: {elapsed:.2f}s")


def main():

    parser = argparse.ArgumentParser(
        description="Resumable QuickShelf crawler"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of unfinished jobs to process"
    )

    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show database summary without crawling"
    )

    args = parser.parse_args()

    if args.summary:
        print_summary()
        return

    if args.limit is not None and args.limit <= 0:
        parser.error("--limit must be positive")

    try:
        asyncio.run(
            run_crawler(limit=args.limit)
        )

    except KeyboardInterrupt:

        print("\nCrawler interrupted.")
        print("Committed pages are preserved.")
        print("Run the crawler again to resume.")

        print_summary()


if __name__ == "__main__":
    main()