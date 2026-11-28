from contextlib import closing
from datetime import date

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from database import get_connection

from config import (
    START_DATE,
    END_DATE,
    TARGET_BRAND,
)

from analytics import get_metrics
from insights import build_dashboard
from storage import get_summary
from ai_routes import router as ai_router


app = FastAPI(
    title="Peakfuel Intelligence API",
    description=(
        "QuickShelf search visibility, "
        "stock and competitor intelligence"
    ),
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


def validate_dates(start_date, end_date):

    if start_date > end_date:

        raise HTTPException(
            status_code=400,
            detail="Start date cannot exceed end date",
        )

    if start_date < START_DATE or end_date > END_DATE:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Available historical dates: "
                f"{START_DATE} to {END_DATE}"
            ),
        )


def validate_filters(
    city=None,
    keyword=None,
    store_id=None,
):

    with closing(get_connection()) as conn:

        if city is not None:

            exists = conn.execute("""
                SELECT 1 FROM stores
                WHERE city = ?
                LIMIT 1
            """, (city,)).fetchone()

            if not exists:

                raise HTTPException(
                    status_code=400,
                    detail="Unknown city",
                )

        if keyword is not None:

            exists = conn.execute("""
                SELECT 1 FROM keywords
                WHERE keyword = ?
            """, (keyword,)).fetchone()

            if not exists:

                raise HTTPException(
                    status_code=400,
                    detail="Unknown keyword",
                )

        if store_id is not None:

            store = conn.execute("""
                SELECT city FROM stores
                WHERE store_id = ?
            """, (store_id,)).fetchone()

            if not store:

                raise HTTPException(
                    status_code=400,
                    detail="Unknown store",
                )

            if (
                city is not None
                and store["city"] != city
            ):

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Store does not belong "
                        "to selected city"
                    ),
                )


@app.get("/")
def root():

    return {
        "service": "Peakfuel Intelligence API",
        "status": "running",
        "brand": TARGET_BRAND,
        "documentation": "/docs",
    }


@app.get("/api/health")
def health():

    with closing(get_connection()) as conn:

        conn.execute("SELECT 1").fetchone()

        jobs = conn.execute("""
            SELECT COUNT(*) FROM crawl_jobs
        """).fetchone()[0]

    return {
        "status": "ok",
        "database": "connected",
        "crawl_jobs": jobs,
    }


@app.get("/api/metadata")
def metadata():

    with closing(get_connection()) as conn:

        stores = conn.execute("""
            SELECT store_id, name, city, lat, lng
            FROM stores
            ORDER BY city, name
        """).fetchall()

        keywords = conn.execute("""
            SELECT keyword, monthly_searches
            FROM keywords
            ORDER BY monthly_searches DESC
        """).fetchall()

        cities = conn.execute("""
            SELECT DISTINCT city
            FROM stores
            ORDER BY city
        """).fetchall()

    return {
        "brand": TARGET_BRAND,

        "start_date": START_DATE.isoformat(),

        "end_date": END_DATE.isoformat(),

        "default_reporting_day": (
            END_DATE.isoformat()
        ),

        "cities": [
            row["city"]
            for row in cities
        ],

        "stores": [
            dict(row)
            for row in stores
        ],

        "keywords": [
            dict(row)
            for row in keywords
        ],
    }


@app.get("/api/dashboard")
def dashboard(
    reporting_day: date = Query(default=END_DATE),
    city: str | None = None,
    keyword: str | None = None,
    store_id: str | None = None,
):

    validate_dates(
        reporting_day,
        reporting_day,
    )

    validate_filters(
        city=city,
        keyword=keyword,
        store_id=store_id,
    )

    return build_dashboard(
        reporting_day=reporting_day.isoformat(),
        city=city,
        keyword=keyword,
        store_id=store_id,
    )


@app.get("/api/metrics")
def metrics(
    start_date: date = Query(default=START_DATE),
    end_date: date = Query(default=END_DATE),
    city: str | None = None,
    keyword: str | None = None,
    store_id: str | None = None,
):

    validate_dates(
        start_date,
        end_date,
    )

    validate_filters(
        city=city,
        keyword=keyword,
        store_id=store_id,
    )

    result = get_metrics(
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        city=city,
        keyword=keyword,
        store_id=store_id,
    )

    return {
        "start_date": start_date.isoformat(),

        "end_date": end_date.isoformat(),

        "filters": {
            "city": city,
            "keyword": keyword,
            "store_id": store_id,
        },

        "metrics": result,
    }


@app.get("/api/data-quality")
def data_quality():

    summary = get_summary()

    # Use the same integrity-aware analytics
    # calculations as the dashboard and AI.

    coverage = get_metrics(
        start_date=START_DATE.isoformat(),
        end_date=END_DATE.isoformat(),
    )

    with closing(get_connection()) as conn:

        failures = conn.execute("""
            SELECT
                day,
                store_id,
                COUNT(*) AS affected_searches

            FROM crawl_jobs

            WHERE status IN ('partial', 'failed')

            GROUP BY day, store_id

            ORDER BY day, store_id
        """).fetchall()

        attempts = conn.execute("""
            SELECT
                outcome,
                http_status,
                COUNT(*) AS count

            FROM crawl_attempts

            GROUP BY outcome, http_status

            ORDER BY count DESC
        """).fetchall()

    return {
        **summary,

        "expected_searches": (
            coverage["expected_searches"]
        ),

        "measured_searches": (
            coverage["measured_searches"]
        ),

        "unmeasured_searches": (
            coverage["unmeasured_searches"]
        ),

        "measured_empty_searches": (
            coverage["empty_searches"]
        ),

        "invalid_first_screens": (
            coverage["invalid_first_screens"]
        ),

        "complete_searches": (
            coverage["complete_searches"]
        ),

        "first_screen_coverage": (
            coverage["first_screen_coverage"]
        ),

        "complete_search_coverage": (
            coverage["complete_search_coverage"]
        ),

        "affected_stores": [
            dict(row)
            for row in failures
        ],

        "request_outcomes": [
            dict(row)
            for row in attempts
        ],
    }


app.include_router(ai_router)