"""Cartera de clientes: registro, consulta e historial de compras."""
import sqlite3

import pandas as pd

from app.exceptions import NotFoundError, ValidationError
from app.validators import optional_email, optional_phone, require_text


def add_customer(conn, name, phone=None, email=None) -> int:
    data = (require_text(name, "Nombre del cliente"), optional_phone(phone), optional_email(email))
    try:
        with conn:
            cur = conn.execute("INSERT INTO customers (name, phone, email) VALUES (?,?,?)", data)
    except sqlite3.IntegrityError:
        raise ValidationError(f"Ya existe un cliente con el correo «{data[2]}».") from None
    return cur.lastrowid


def get_customer(conn, customer_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM customers WHERE id = ? AND active = 1", (customer_id,)).fetchone()
    if row is None:
        raise NotFoundError(f"El cliente #{customer_id} no existe.")
    return row


def list_customers(conn) -> pd.DataFrame:
    """Clientes activos con su número de compras, gasto total y última visita."""
    return pd.read_sql_query(
        "SELECT c.id, c.name, c.phone, c.email, COUNT(s.id) AS purchases, "
        "COALESCE(SUM(s.total), 0) AS spent, MAX(s.sold_at) AS last_visit "
        "FROM customers c LEFT JOIN sales s ON s.customer_id = c.id "
        "WHERE c.active = 1 GROUP BY c.id ORDER BY spent DESC, c.name",
        conn,
    )


def purchase_history(conn, customer_id: int) -> pd.DataFrame:
    get_customer(conn, customer_id)
    return pd.read_sql_query(
        "SELECT s.id AS sale, s.sold_at, p.name AS product, si.quantity, si.unit_price, "
        "si.quantity * si.unit_price AS subtotal "
        "FROM sales s JOIN sale_items si ON si.sale_id = s.id JOIN products p ON p.id = si.product_id "
        "WHERE s.customer_id = ? ORDER BY s.sold_at DESC",
        conn,
        params=(customer_id,),
    )


def deactivate_customer(conn, customer_id: int) -> None:
    get_customer(conn, customer_id)
    with conn:
        conn.execute("UPDATE customers SET active = 0 WHERE id = ?", (customer_id,))
