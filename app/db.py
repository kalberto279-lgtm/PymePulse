"""Capa de persistencia: SQLite (biblioteca estándar) con esquema relacional."""
import sqlite3
from pathlib import Path

from app import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id        INTEGER PRIMARY KEY,
    sku       TEXT    NOT NULL UNIQUE,
    name      TEXT    NOT NULL,
    category  TEXT    NOT NULL,
    price     REAL    NOT NULL CHECK (price > 0),
    cost      REAL    NOT NULL CHECK (cost >= 0),
    stock     INTEGER NOT NULL CHECK (stock >= 0),
    min_stock INTEGER NOT NULL DEFAULT 5 CHECK (min_stock >= 0),
    active    INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS customers (
    id         INTEGER PRIMARY KEY,
    name       TEXT NOT NULL,
    phone      TEXT,
    email      TEXT UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    active     INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS sales (
    id          INTEGER PRIMARY KEY,
    sold_at     TEXT NOT NULL,
    total       REAL NOT NULL,
    customer_id INTEGER REFERENCES customers(id)
);
CREATE TABLE IF NOT EXISTS sale_items (
    id         INTEGER PRIMARY KEY,
    sale_id    INTEGER NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL    NOT NULL,
    unit_cost  REAL    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(sold_at);
CREATE INDEX IF NOT EXISTS idx_items_sale ON sale_items(sale_id);
CREATE INDEX IF NOT EXISTS idx_items_product ON sale_items(product_id);
"""


def _migrate(conn: sqlite3.Connection) -> None:
    """Actualiza bases creadas con versiones anteriores (sin perder datos)."""
    cols = {row[1] for row in conn.execute("PRAGMA table_info(sales)")}
    if "customer_id" not in cols:
        conn.execute("ALTER TABLE sales ADD COLUMN customer_id INTEGER REFERENCES customers(id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales(customer_id)")
    conn.commit()


def get_connection(path=None) -> sqlite3.Connection:
    """Abre la base (o ':memory:') y garantiza que el esquema exista."""
    path = str(path or config.DB_PATH)
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    _migrate(conn)
    return conn
