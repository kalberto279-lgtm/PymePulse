"""Gestión de inventario: alta, edición, ajuste de stock y alertas."""
import sqlite3

import pandas as pd

from app.exceptions import InsufficientStockError, NotFoundError, ValidationError
from app.validators import require_int, require_number, require_text


def add_product(conn, sku, name, category, price, cost, stock, min_stock=5) -> int:
    data = (
        require_text(sku, "SKU", 32).upper(),
        require_text(name, "Nombre"),
        require_text(category, "Categoría", 50),
        require_number(price, "Precio", 0, exclusive=True),
        require_number(cost, "Costo", 0),
        require_int(stock, "Stock inicial"),
        require_int(min_stock, "Stock mínimo"),
    )
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO products (sku, name, category, price, cost, stock, min_stock) "
                "VALUES (?,?,?,?,?,?,?)",
                data,
            )
    except sqlite3.IntegrityError:
        raise ValidationError(f"Ya existe un producto con el SKU «{data[0]}».") from None
    return cur.lastrowid


def get_product(conn, product_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM products WHERE id = ? AND active = 1", (product_id,)).fetchone()
    if row is None:
        raise NotFoundError(f"El producto #{product_id} no existe.")
    return row


def list_products(conn, only_active: bool = True) -> pd.DataFrame:
    sql = "SELECT id, sku, name, category, price, cost, stock, min_stock FROM products"
    if only_active:
        sql += " WHERE active = 1"
    return pd.read_sql_query(sql + " ORDER BY category, name", conn)


def adjust_stock(conn, product_id: int, delta) -> int:
    """Suma (o resta, si es negativo) existencias. Devuelve el nuevo stock."""
    delta = int(require_number(delta, "Ajuste", minimum=-1_000_000))
    product = get_product(conn, product_id)
    new_stock = product["stock"] + delta
    if new_stock < 0:
        raise InsufficientStockError(f"«{product['name']}» solo tiene {product['stock']} unidades.")
    with conn:
        conn.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, product_id))
    return new_stock


def update_price(conn, product_id: int, price, cost) -> None:
    get_product(conn, product_id)
    price = require_number(price, "Precio", 0, exclusive=True)
    cost = require_number(cost, "Costo", 0)
    with conn:
        conn.execute("UPDATE products SET price = ?, cost = ? WHERE id = ?", (price, cost, product_id))


def deactivate_product(conn, product_id: int) -> None:
    get_product(conn, product_id)
    with conn:
        conn.execute("UPDATE products SET active = 0 WHERE id = ?", (product_id,))


def low_stock(conn) -> pd.DataFrame:
    return pd.read_sql_query(
        "SELECT id, sku, name, category, stock, min_stock FROM products "
        "WHERE active = 1 AND stock <= min_stock ORDER BY stock - min_stock",
        conn,
    )
