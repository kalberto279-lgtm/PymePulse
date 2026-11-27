"""Registro de ventas con transacción atómica y control de stock."""
import logging
from collections import Counter
from datetime import datetime

import pandas as pd

from app.exceptions import InsufficientStockError, ValidationError
from app.services.customers import get_customer
from app.services.inventory import get_product
from app.validators import require_int

log = logging.getLogger(__name__)


def register_sale(conn, items, sold_at: datetime | None = None, customer_id: int | None = None) -> int:
    """Registra una venta. `items` es una lista de (product_id, cantidad).

    `customer_id` es opcional (venta a consumidor final si es None).
    Todo ocurre en una sola transacción: si algo falla, no se guarda nada.
    """
    if not items:
        raise ValidationError("La venta debe tener al menos un producto.")
    if customer_id is not None:
        get_customer(conn, customer_id)
    needed = Counter()
    for product_id, qty in items:
        needed[int(product_id)] += require_int(qty, "Cantidad", minimum=1)

    sold_at = (sold_at or datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
    with conn:  # commit si todo sale bien, rollback si hay excepción
        lines, total = [], 0.0
        for product_id, qty in needed.items():
            product = get_product(conn, product_id)
            if product["stock"] < qty:
                raise InsufficientStockError(
                    f"Stock insuficiente de «{product['name']}»: hay {product['stock']}, se pidieron {qty}."
                )
            lines.append((product_id, qty, product["price"], product["cost"]))
            total += qty * product["price"]
        sale_id = conn.execute(
            "INSERT INTO sales (sold_at, total, customer_id) VALUES (?, ?, ?)", (sold_at, round(total, 2), customer_id)
        ).lastrowid
        conn.executemany(
            "INSERT INTO sale_items (sale_id, product_id, quantity, unit_price, unit_cost) VALUES (?,?,?,?,?)",
            [(sale_id, *line) for line in lines],
        )
        conn.executemany(
            "UPDATE products SET stock = stock - ? WHERE id = ?", [(qty, pid) for pid, qty, *_ in lines]
        )
    log.info("Venta #%s registrada por $%.2f (%d líneas)", sale_id, total, len(lines))
    return sale_id


def recent_sales(conn, limit: int = 15):
    """Últimas ventas con el nombre del cliente (o «Consumidor final»)."""
    return pd.read_sql_query(
        "SELECT s.id, s.sold_at, COALESCE(c.name, 'Consumidor final') AS customer, "
        "(SELECT SUM(quantity) FROM sale_items WHERE sale_id = s.id) AS units, s.total "
        "FROM sales s LEFT JOIN customers c ON c.id = s.customer_id ORDER BY s.sold_at DESC, s.id DESC LIMIT ?",
        conn,
        params=(int(limit),),
    )
