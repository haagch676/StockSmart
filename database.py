import sqlite3
import csv
from pathlib import Path
from contextlib import contextmanager


# FILE LOCATIONS

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "stocksmart.db"
CSV_PATH = BASE_DIR / "sample_inventory.csv"


# CONNECT TO THE DATABASE

@contextmanager
def get_connection():

    conn = sqlite3.connect(DB_PATH)

    try:

        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")

        yield conn

        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# CREATE DATABASE TABLES

def initialize_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity >= 0),
                unit_cost REAL NOT NULL CHECK(unit_cost >= 0),
                low_stock_threshold INTEGER NOT NULL
                    CHECK(low_stock_threshold >= 0),
                target_stock INTEGER NOT NULL
                    CHECK(target_stock > low_stock_threshold)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                transaction_type TEXT NOT NULL,
                quantity_change INTEGER NOT NULL,
                previous_quantity INTEGER NOT NULL,
                new_quantity INTEGER NOT NULL,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        # Check whether sample data has already been imported

        imported = conn.execute(
            "SELECT value FROM settings WHERE key = 'initialized'"
        ).fetchone()

        if imported is None:

            if not CSV_PATH.exists():

                raise FileNotFoundError(
                    "sample_inventory.csv not found."
                )

            with open(
                CSV_PATH,
                newline="",
                encoding="utf-8-sig"
            ) as file:

                reader = csv.DictReader(file)
                rows = list(reader)

                if not rows:

                    raise ValueError(
                        "sample_inventory.csv contains no products."
                    )

                for row in rows:

                    conn.execute("""
                        INSERT OR IGNORE INTO products
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        row["product_id"],
                        row["name"],
                        row["category"],
                        int(row["quantity"]),
                        float(row["unit_cost"]),
                        int(row["low_stock_threshold"]),
                        int(row["target_stock"])
                    ))

            conn.execute("""
                INSERT INTO settings (key, value)
                VALUES ('initialized', 'yes')
            """)


# RETRIEVE ALL INVENTORY PRODUCTS

def get_products():

    with get_connection() as conn:

        return conn.execute("""
            SELECT * FROM products
            ORDER BY name
        """).fetchall()


# RETRIEVE TRANSACTION HISTORY

def get_transactions():

    with get_connection() as conn:

        return conn.execute("""
            SELECT * FROM transactions
            ORDER BY transaction_id DESC
        """).fetchall()


# TEST DATABASE SETUP

if __name__ == "__main__":

    initialize_database()

    products = get_products()

    print("StockSmart database initialized successfully!")
    print(f"Total products: {len(products)}")
    print("\nCurrent Inventory:")

    for product in products:

        print(
            f"{product['name']}: "
            f"{product['quantity']} units"
        )
