"""Pronóstico de demanda con machine learning (scikit-learn).

Modelo: regresión Ridge sobre tendencia lineal + día de la semana (one-hot).
Se valida con un hold-out de los últimos 14 días y se reportan MAE y MAPE.
"""
import math
from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

from app.exceptions import ValidationError

MIN_DAYS = 28
HOLDOUT = 14


@dataclass
class ForecastResult:
    history: pd.DataFrame   # date, revenue
    forecast: pd.DataFrame  # date, predicted, lower, upper
    mae: float
    mape: float


def _features(dates: pd.DatetimeIndex, origin: pd.Timestamp) -> np.ndarray:
    t = np.asarray((dates - origin).days, dtype=float)
    return np.column_stack([t, np.eye(7)[np.asarray(dates.day_of_week)]])


def forecast_revenue(daily: pd.DataFrame, horizon: int = 14) -> ForecastResult:
    if not 1 <= horizon <= 90:
        raise ValidationError("El horizonte debe estar entre 1 y 90 días.")
    if daily.empty:
        raise ValidationError("No hay ventas para pronosticar.")
    series = daily.set_index("date")["revenue"].astype(float)
    series = series.reindex(pd.date_range(series.index.min(), series.index.max()), fill_value=0.0)
    if len(series) < MIN_DAYS:
        raise ValidationError(f"Se necesitan al menos {MIN_DAYS} días de historial (hay {len(series)}).")

    origin = series.index[0]
    X, y = _features(series.index, origin), series.to_numpy()

    # Validación hold-out: entrenar sin los últimos 14 días y predecirlos.
    probe = Ridge(alpha=1.0).fit(X[:-HOLDOUT], y[:-HOLDOUT])
    pred = probe.predict(X[-HOLDOUT:])
    err = y[-HOLDOUT:] - pred
    mae = float(np.mean(np.abs(err)))
    nonzero = y[-HOLDOUT:] > 0
    mape = float(np.mean(np.abs(err[nonzero]) / y[-HOLDOUT:][nonzero]) * 100) if nonzero.any() else math.nan

    # Modelo final con todo el historial y banda de confianza (~90 %).
    model = Ridge(alpha=1.0).fit(X, y)
    sigma = float(np.std(y - model.predict(X)))
    future = pd.date_range(series.index[-1] + pd.Timedelta(days=1), periods=horizon)
    yhat = np.clip(model.predict(_features(future, origin)), 0, None)
    forecast = pd.DataFrame(
        {"date": future, "predicted": yhat, "lower": np.clip(yhat - 1.645 * sigma, 0, None), "upper": yhat + 1.645 * sigma}
    )
    history = series.rename("revenue").rename_axis("date").reset_index()
    return ForecastResult(history, forecast, mae, mape)


def reorder_suggestions(conn, horizon: int = 7, lookback: int = 28, as_of: date | None = None) -> pd.DataFrame:
    """Sugiere cuánto reabastecer según la rotación reciente de cada producto."""
    end = pd.Timestamp(as_of or date.today()).date()
    start = end - pd.Timedelta(days=lookback - 1)
    df = pd.read_sql_query(
        "SELECT p.id, p.sku, p.name AS product, p.stock, p.min_stock, COALESCE(x.q, 0) AS sold "
        "FROM products p LEFT JOIN (SELECT si.product_id, SUM(si.quantity) q FROM sale_items si "
        "JOIN sales s ON s.id = si.sale_id WHERE date(s.sold_at) BETWEEN ? AND ? GROUP BY si.product_id) x "
        "ON x.product_id = p.id WHERE p.active = 1",
        conn,
        params=(start.isoformat(), end.isoformat()),
    )
    df["daily_avg"] = df["sold"] / lookback
    df["days_left"] = np.where(df["daily_avg"] > 0, df["stock"] / df["daily_avg"].replace(0, np.nan), np.inf)
    need = np.ceil(df["daily_avg"] * horizon) + df["min_stock"] - df["stock"]
    df["suggested"] = np.clip(need, 0, None).astype(int)
    df["urgency"] = pd.cut(df["days_left"], [-1, 3, 7, np.inf], labels=["Crítico", "Atención", "OK"])
    return df.sort_values("days_left").reset_index(drop=True)
