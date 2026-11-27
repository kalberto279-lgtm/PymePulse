"""Análisis de ventas: KPIs, series diarias, ranking y márgenes (pandas)."""
from datetime import date

import pandas as pd

from app.exceptions import ValidationError


def _range(start, end) -> tuple[str, str]:
    start, end = pd.Timestamp(start).date(), pd.Timestamp(end).date()
    if start > end:
        raise ValidationError("La fecha inicial no puede ser posterior a la final.")
    return start.isoformat(), end.isoformat()


def kpis(conn, start, end) -> dict:
    s, e = _range(start, end)
    row = conn.execute(
        "SELECT COUNT(DISTINCT sa.id) tickets, COALESCE(SUM(si.quantity),0) units, "
        "COALESCE(SUM(si.quantity*si.unit_price),0) revenue, "
        "COALESCE(SUM(si.quantity*(si.unit_price-si.unit_cost)),0) profit "
        "FROM sales sa JOIN sale_items si ON si.sale_id = sa.id "
        "WHERE date(sa.sold_at) BETWEEN ? AND ?",
        (s, e),
    ).fetchone()
    revenue, tickets = row["revenue"], row["tickets"]
    return {
        "revenue": revenue,
        "tickets": tickets,
        "units": row["units"],
        "profit": row["profit"],
        "avg_ticket": revenue / tickets if tickets else 0.0,
        "margin_pct": 100 * row["profit"] / revenue if revenue else 0.0,
    }


def daily_sales(conn, start, end) -> pd.DataFrame:
    s, e = _range(start, end)
    df = pd.read_sql_query(
        "SELECT date(sold_at) AS date, SUM(total) AS revenue, COUNT(*) AS tickets "
        "FROM sales WHERE date(sold_at) BETWEEN ? AND ? GROUP BY date(sold_at) ORDER BY 1",
        conn,
        params=(s, e),
    )
    df["date"] = pd.to_datetime(df["date"])
    return df


def top_products(conn, start, end, limit: int = 10) -> pd.DataFrame:
    s, e = _range(start, end)
    return pd.read_sql_query(
        "SELECT p.name AS product, p.category, SUM(si.quantity) AS units, "
        "SUM(si.quantity*si.unit_price) AS revenue, "
        "SUM(si.quantity*(si.unit_price-si.unit_cost)) AS profit "
        "FROM sale_items si JOIN sales sa ON sa.id = si.sale_id JOIN products p ON p.id = si.product_id "
        "WHERE date(sa.sold_at) BETWEEN ? AND ? GROUP BY p.id ORDER BY revenue DESC LIMIT ?",
        conn,
        params=(s, e, limit),
    )


WEEKDAYS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


def weekday_hour(conn, start, end) -> pd.DataFrame:
    """Tickets por día de la semana (filas) y hora (columnas): cuándo se llena el negocio."""
    s, e = _range(start, end)
    df = pd.read_sql_query(
        "SELECT (CAST(strftime('%w', sold_at) AS INTEGER) + 6) % 7 AS wd, "
        "CAST(strftime('%H', sold_at) AS INTEGER) AS hour, COUNT(*) AS tickets "
        "FROM sales WHERE date(sold_at) BETWEEN ? AND ? GROUP BY wd, hour",
        conn,
        params=(s, e),
    )
    grid = df.pivot_table(index="wd", columns="hour", values="tickets", fill_value=0)
    grid = grid.reindex(index=range(7), fill_value=0)
    grid.index = WEEKDAYS
    return grid


def category_breakdown(conn, start, end) -> pd.DataFrame:
    s, e = _range(start, end)
    return pd.read_sql_query(
        "SELECT p.category, SUM(si.quantity*si.unit_price) AS revenue "
        "FROM sale_items si JOIN sales sa ON sa.id = si.sale_id JOIN products p ON p.id = si.product_id "
        "WHERE date(sa.sold_at) BETWEEN ? AND ? GROUP BY p.category ORDER BY revenue DESC",
        conn,
        params=(s, e),
    )
