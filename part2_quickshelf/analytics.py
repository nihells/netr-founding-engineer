from contextlib import closing

from database import get_connection
from config import TARGET_BRAND


FIRST_SCREEN_SIZE = 8


def percentage(numerator, denominator):

    if denominator == 0:
        return None

    return round(
        numerator / denominator * 100,
        2,
    )


def normalize_brand(brand):

    return brand.strip().casefold()


def validate_first_screen(search):

    if not search["measured"]:
        return False

    total = search["reported_total"]
    stored_count = search["reported_page_count"]

    if total is None or total < 0:
        return False

    expected_count = min(
        total,
        FIRST_SCREEN_SIZE,
    )

    products = search["products"]

    if stored_count != expected_count:
        return False

    if len(products) != expected_count:
        return False

    actual_positions = [
        product["position"]
        for product in products
    ]

    expected_positions = list(
        range(1, expected_count + 1)
    )

    if actual_positions != expected_positions:
        return False

    return True


def load_searches(
    start_date,
    end_date,
    city=None,
    keyword=None,
    store_id=None,
):

    query = """
        SELECT
            j.store_id,
            s.name AS store_name,
            s.city,
            j.keyword,
            j.day,
            j.status,
            k.monthly_searches,
            p.page AS measured_page,
            p.reported_total,
            p.result_count AS reported_page_count,
            r.position,
            r.product_id,
            r.title,
            r.brand,
            r.price,
            r.in_stock,
            r.sponsored

        FROM crawl_jobs j

        JOIN stores s
            ON j.store_id = s.store_id

        JOIN keywords k
            ON j.keyword = k.keyword

        LEFT JOIN crawl_pages p
            ON j.store_id = p.store_id
            AND j.keyword = p.keyword
            AND j.day = p.day
            AND p.page = 1

        LEFT JOIN search_results r
            ON p.store_id = r.store_id
            AND p.keyword = r.keyword
            AND p.day = r.day
            AND r.page = 1

        WHERE j.day BETWEEN ? AND ?
    """

    params = [start_date, end_date]

    if city:
        query += " AND s.city = ?"
        params.append(city)

    if keyword:
        query += " AND j.keyword = ?"
        params.append(keyword)

    if store_id:
        query += " AND j.store_id = ?"
        params.append(store_id)

    query += """
        ORDER BY j.day, j.store_id,
                 j.keyword, r.position
    """

    searches = {}

    with closing(get_connection()) as conn:

        rows = conn.execute(
            query,
            params,
        ).fetchall()

        for row in rows:

            key = (
                row["store_id"],
                row["keyword"],
                row["day"],
            )

            if key not in searches:

                searches[key] = {
                    "store_id": row["store_id"],
                    "store_name": row["store_name"],
                    "city": row["city"],
                    "keyword": row["keyword"],
                    "day": row["day"],
                    "status": row["status"],
                    "weight": row["monthly_searches"],
                    "measured": (
                        row["measured_page"] is not None
                    ),
                    "reported_total": row["reported_total"],
                    "reported_page_count": (
                        row["reported_page_count"]
                    ),
                    "products": [],
                }

            if row["position"] is not None:

                searches[key]["products"].append({
                    "position": row["position"],
                    "product_id": row["product_id"],
                    "title": row["title"],
                    "brand": row["brand"],
                    "price": row["price"],
                    "in_stock": bool(row["in_stock"]),
                    "sponsored": bool(row["sponsored"]),
                })

    for search in searches.values():

        page_exists = search["measured"]

        valid = validate_first_screen(search)

        search["integrity_error"] = (
            page_exists and not valid
        )

        search["measured"] = valid

    return list(searches.values())


def calculate_metrics(
    searches,
    brand=TARGET_BRAND,
):

    target = normalize_brand(brand)

    expected_searches = len(searches)

    measured_searches = 0
    empty_searches = 0
    complete_searches = 0
    invalid_first_screens = 0

    weighted_slots = 0
    weighted_brand_slots = 0
    weighted_organic = 0
    weighted_sponsored = 0
    weighted_in_stock = 0

    observed_slots = 0
    brand_slots = 0
    organic_slots = 0
    sponsored_slots = 0
    in_stock_slots = 0

    for search in searches:

        if search.get("integrity_error", False):
            invalid_first_screens += 1

        if not search["measured"]:
            continue

        measured_searches += 1

        if search["status"] == "complete":
            complete_searches += 1

        products = search["products"]
        weight = search["weight"]

        if not products:
            empty_searches += 1

        for product in products:

            observed_slots += 1
            weighted_slots += weight

            if normalize_brand(
                product["brand"]
            ) != target:
                continue

            brand_slots += 1
            weighted_brand_slots += weight

            if product["sponsored"]:

                sponsored_slots += 1
                weighted_sponsored += weight

            else:

                organic_slots += 1
                weighted_organic += weight

            if product["in_stock"]:

                in_stock_slots += 1
                weighted_in_stock += weight

    return {
        "brand": brand,

        "visibility": percentage(
            weighted_brand_slots,
            weighted_slots,
        ),

        "organic_visibility": percentage(
            weighted_organic,
            weighted_slots,
        ),

        "sponsored_visibility": percentage(
            weighted_sponsored,
            weighted_slots,
        ),

        "unweighted_visibility": percentage(
            brand_slots,
            observed_slots,
        ),

        "stock_availability": percentage(
            weighted_in_stock,
            weighted_brand_slots,
        ),

        "expected_searches": expected_searches,

        "measured_searches": measured_searches,

        "unmeasured_searches": (
            expected_searches - measured_searches
        ),

        "empty_searches": empty_searches,

        "complete_searches": complete_searches,

        "invalid_first_screens": invalid_first_screens,

        "first_screen_coverage": percentage(
            measured_searches,
            expected_searches,
        ),

        "complete_search_coverage": percentage(
            complete_searches,
            expected_searches,
        ),

        "observed_slots": observed_slots,

        "brand_slots": brand_slots,

        "organic_slots": organic_slots,

        "sponsored_slots": sponsored_slots,

        "in_stock_slots": in_stock_slots,

        "out_of_stock_slots": (
            brand_slots - in_stock_slots
        ),

        "weighted_slots": weighted_slots,

        "weighted_brand_slots": weighted_brand_slots,

        "weighted_organic_slots": weighted_organic,

        "weighted_sponsored_slots": weighted_sponsored,

        "weighted_in_stock_slots": weighted_in_stock,
    }


def get_metrics(
    start_date,
    end_date,
    city=None,
    keyword=None,
    store_id=None,
    brand=TARGET_BRAND,
):

    searches = load_searches(
        start_date=start_date,
        end_date=end_date,
        city=city,
        keyword=keyword,
        store_id=store_id,
    )

    return calculate_metrics(
        searches,
        brand=brand,
    )