"""Explorador de la base SQLite: tablas, esquema, vista previa y consultas de solo lectura."""
import re
import sqlite3

import pandas as pd

from app.exceptions import ValidationError

MAX_ROWS = 1000
_READ_ONLY = re.compile(r"^\s*(select|with)\b", re.IGNORECASE)


def tables(conn) -> pd.DataFrame:
    names = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    rows = [(n, conn.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0]) for n in names]
    return pd.DataFrame(rows, columns=["table", "rows"])


def schema(conn, table: str) -> pd.DataFrame:
    _check_table(conn, table)
    cols = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
    fks = {r[3]: f"{r[2]}.{r[4]}" for r in conn.execute(f'PRAGMA foreign_key_list("{table}")')}
    return pd.DataFrame(
        [(c[1], c[2], "Sí" if c[5] else "", "Sí" if c[3] else "", fks.get(c[1], ""), c[4]) for c in cols],
        columns=["column", "type", "pk", "not_null", "references", "default"],
    )


def preview(conn, table: str, limit: int = 200) -> pd.DataFrame:
    _check_table(conn, table)
    return pd.read_sql_query(f'SELECT * FROM "{table}" ORDER BY rowid DESC LIMIT ?', conn, params=(int(limit),))


def run_query(conn, sql: str) -> pd.DataFrame:
    """Ejecuta una consulta SELECT. Cualquier intento de modificar datos se rechaza."""
    sql = (sql or "").strip().rstrip(";").strip()
    if not sql:
        raise ValidationError("Escribe una consulta.")
    if ";" in sql or not _READ_ONLY.match(sql):
        raise ValidationError("Solo se permite una consulta SELECT (modo lectura).")
    conn.execute("PRAGMA query_only = ON")  # segunda barrera: SQLite rechaza escrituras
    try:
        return pd.read_sql_query(f"SELECT * FROM ({sql}) LIMIT {MAX_ROWS}", conn)
    except (sqlite3.Error, pd.errors.DatabaseError) as exc:
        raise ValidationError(f"Error en la consulta: {exc}") from None
    finally:
        conn.execute("PRAGMA query_only = OFF")


def _check_table(conn, table: str) -> None:
    if table not in set(tables(conn)["table"]):
        raise ValidationError(f"La tabla «{table}» no existe.")
