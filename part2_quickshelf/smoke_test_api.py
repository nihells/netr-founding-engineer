import asyncio
from contextlib import closing

from api_client import QuickShelfClient
from database import get_connection


async def main():

    print("========== LIVE API TEST ==========")

    async with QuickShelfClient() as client:

        first_page, _ = await client.fetch_page(
            store_id="S01",
            keyword="protein bar",
            day="2026-11-05",
            page=1
        )

        print(f"\nStore: {first_page.store_id}")
        print(f"Keyword: {first_page.keyword}")
        print(f"Date: {first_page.day}")
        print(f"Reported total: {first_page.total}")

        all_results = list(first_page.results)

        print(
            f"Page 1: {len(first_page.results)} products"
        )

        current_page = first_page

        while current_page.has_next:

            current_page, _ = await client.fetch_page(
                store_id="S01",
                keyword="protein bar",
                day="2026-11-05",
                page=current_page.page + 1,
                expected_total=first_page.total
            )

            all_results.extend(current_page.results)

            print(
                f"Page {current_page.page}: "
                f"{len(current_page.results)} products"
            )

        print("\n========== VALIDATION ==========")

        print(f"Expected products: {first_page.total}")
        print(f"Received products: {len(all_results)}")

        positions = [
            product.position
            for product in all_results
        ]

        assert len(all_results) == first_page.total

        assert positions == list(
            range(1, first_page.total + 1)
        )

        print("Product count: PASSED")
        print("Position sequence: PASSED")

        print("\n========== PEAKFUEL PRODUCTS ==========")

        peakfuel = [
            product for product in all_results
            if product.brand.casefold() == "peakfuel"
        ]

        for product in peakfuel:
            print(
                f"Position {product.position} | "
                f"{product.title} | "
                f"Price: Rs.{product.price} | "
                f"In stock: {product.in_stock} | "
                f"Sponsored: {product.sponsored}"
            )

        print(f"\nPeakfuel products: {len(peakfuel)}")

    with closing(get_connection()) as conn:

        print("\n========== REQUEST HISTORY ==========")

        rows = conn.execute("""
            SELECT outcome, COUNT(*) AS count
            FROM crawl_attempts
            GROUP BY outcome
            ORDER BY outcome
        """).fetchall()

        for row in rows:
            print(f"{row['outcome']}: {row['count']}")

    print("\nLive API test completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())