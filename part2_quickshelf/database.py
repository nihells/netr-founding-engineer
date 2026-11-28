import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "quickshelf.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS stores (
    store_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    lat REAL NOT NULL,
    lng REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS keywords (
    keyword TEXT PRIMARY KEY,
    monthly_searches INTEGER NOT NULL
        CHECK (monthly_searches >= 0)
);

CREATE TABLE IF NOT EXISTS crawl_jobs (
    store_id TEXT NOT NULL,
    keyword TEXT NOT NULL,
    day TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN (
            'pending',
            'in_progress',
            'complete',
            'partial',
            'failed'
        )),
    expected_total INTEGER
        CHECK (expected_total >= 0),
    last_error TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TEXT,

    PRIMARY KEY (store_id, keyword, day),

    FOREIGN KEY (store_id) REFERENCES stores(store_id),
    FOREIGN KEY (keyword) REFERENCES keywords(keyword)
);

CREATE TABLE IF NOT EXISTS crawl_pages (
    store_id TEXT NOT NULL,
    keyword TEXT NOT NULL,
    day TEXT NOT NULL,
    page INTEGER NOT NULL CHECK (page BETWEEN 1 AND 3),
    reported_total INTEGER NOT NULL
        CHECK (reported_total >= 0),
    result_count INTEGER NOT NULL
        CHECK (result_count BETWEEN 0 AND 8),
    has_next INTEGER NOT NULL CHECK (has_next IN (0, 1)),
    raw_json TEXT NOT NULL,
    fetched_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (store_id, keyword, day, page),

    FOREIGN KEY (store_id, keyword, day)
        REFERENCES crawl_jobs(store_id, keyword, day)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS search_results (
    store_id TEXT NOT NULL,
    keyword TEXT NOT NULL,
    day TEXT NOT NULL,
    page INTEGER NOT NULL,
    position INTEGER NOT NULL
        CHECK (position BETWEEN 1 AND 24),
    product_id TEXT NOT NULL,
    title TEXT NOT NULL,
    brand TEXT NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    mrp REAL NOT NULL CHECK (mrp >= 0),
    in_stock INTEGER NOT NULL CHECK (in_stock IN (0, 1)),
    sponsored INTEGER NOT NULL CHECK (sponsored IN (0, 1)),
    crawled_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (store_id, keyword, day, position),

    FOREIGN KEY (store_id, keyword, day, page)
        REFERENCES crawl_pages(store_id, keyword, day, page)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS crawl_attempts (
    attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
    store_id TEXT NOT NULL,
    keyword TEXT NOT NULL,
    day TEXT NOT NULL,
    page INTEGER NOT NULL CHECK (page BETWEEN 1 AND 3),
    attempt_number INTEGER NOT NULL,
    http_status INTEGER,
    outcome TEXT NOT NULL,
    error_message TEXT,
    response_body TEXT,
    duration_ms REAL,
    attempted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (store_id, keyword, day)
        REFERENCES crawl_jobs(store_id, keyword, day)
);

CREATE INDEX IF NOT EXISTS idx_jobs_status
ON crawl_jobs(status);

CREATE INDEX IF NOT EXISTS idx_results_brand_day
ON search_results(brand, day);

CREATE INDEX IF NOT EXISTS idx_results_keyword_day
ON search_results(keyword, day);

CREATE INDEX IF NOT EXISTS idx_results_product
ON search_results(product_id);

CREATE INDEX IF NOT EXISTS idx_attempts_search
ON crawl_attempts(store_id, keyword, day, page);
"""


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH, timeout=30)

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = FULL")

    return conn


def init_database():
    conn = get_connection()

    try:
        conn.executescript(SCHEMA)
        conn.commit()

        tables = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        print("========== DATABASE INITIALIZED ==========")
        print(f"Database: {DB_PATH}")

        print("\nTables created:")

        for table in tables:
            print(f"  - {table['name']}")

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

        print("Database setup completed successfully.")

    finally:
        conn.close()


if __name__ == "__main__":
    init_database()