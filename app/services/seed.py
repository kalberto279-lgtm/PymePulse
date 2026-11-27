"""Datos de demostración realistas (reproducibles con semilla fija)."""
from datetime import date, timedelta

import numpy as np

# (sku, nombre, categoría, precio, costo, popularidad relativa)
CATALOG = [
    ("ABA-001", "Arroz blanco 5 lb", "Abarrotes", 3.25, 2.60, 6), ("ABA-002", "Frijol rojo 1 lb", "Abarrotes", 0.95, 0.70, 8),
    ("ABA-003", "Azúcar 2 lb", "Abarrotes", 1.60, 1.25, 7), ("ABA-004", "Aceite vegetal 1 L", "Abarrotes", 2.90, 2.30, 4),
    ("ABA-005", "Sal 1 lb", "Abarrotes", 0.45, 0.30, 5), ("LAC-001", "Leche entera 1 L", "Lácteos", 1.35, 1.05, 9),
    ("LAC-002", "Queso fresco 1 lb", "Lácteos", 3.10, 2.40, 4), ("LAC-003", "Crema 200 g", "Lácteos", 1.25, 0.95, 4),
    ("LAC-004", "Huevos (docena)", "Lácteos", 2.75, 2.20, 7), ("BEB-001", "Agua purificada 1 L", "Bebidas", 0.75, 0.50, 10),
    ("BEB-002", "Gaseosa 2 L", "Bebidas", 1.90, 1.45, 8), ("BEB-003", "Jugo de naranja 1 L", "Bebidas", 1.70, 1.25, 5),
    ("BEB-004", "Café molido 400 g", "Bebidas", 4.50, 3.60, 3), ("PAN-001", "Pan francés (unidad)", "Panadería", 0.15, 0.08, 14),
    ("PAN-002", "Pan dulce (unidad)", "Panadería", 0.35, 0.20, 9), ("SNK-001", "Churritos 150 g", "Snacks", 0.90, 0.62, 8),
    ("SNK-002", "Galletas surtidas", "Snacks", 1.20, 0.85, 6), ("SNK-003", "Chocolate en barra", "Snacks", 0.80, 0.55, 6),
    ("LIM-001", "Detergente 1 kg", "Limpieza", 3.40, 2.70, 3), ("LIM-002", "Jabón de baño", "Limpieza", 0.85, 0.60, 5),
    ("LIM-003", "Papel higiénico (4 u)", "Limpieza", 1.75, 1.30, 5), ("LIM-004", "Cloro 1 L", "Limpieza", 1.10, 0.75, 3),
]
MIN_STOCK = 10
CUSTOMERS = [
    ("María José Hernández", "7012-3344", "majo.hernandez@correo.sv"), ("Carlos Alberto Rivas", "7765-1020", None),
    ("Ana Lucía Martínez", "6123-9087", "analu.mtz@correo.sv"), ("José Roberto Flores", "7450-2211", None),
    ("Gabriela Portillo", "7898-6655", "gaby.portillo@correo.sv"), ("Luis Fernando Chávez", None, "lfchavez@correo.sv"),
    ("Sofía Alvarenga", "6011-4433", None), ("Ricardo Mejía", "7234-8890", "rmejia@correo.sv"),
    ("Daniela Guevara", "7321-0099", "dani.guevara@correo.sv"), ("Óscar Ventura", "6555-7788", None),
]


def load_demo_data(conn, days: int = 120, seed: int = 42) -> dict:
    """Reemplaza todos los datos por un catálogo y un historial de ventas simulados.

    La demanda tiene tendencia creciente, picos de viernes a domingo y ruido aleatorio.
    """
    rng = np.random.default_rng(seed)
    conn.executescript("DELETE FROM sale_items; DELETE FROM sales; DELETE FROM products; DELETE FROM customers;")
    n = len(CATALOG)
    stock = rng.integers(25, 90, size=n)
    stock[rng.choice(n, 4, replace=False)] = rng.integers(0, MIN_STOCK, size=4)  # algunos en alerta
    with conn:
        conn.executemany(
            "INSERT INTO products (id, sku, name, category, price, cost, stock, min_stock) VALUES (?,?,?,?,?,?,?,?)",
            [(i + 1, *c[:5], int(stock[i]), MIN_STOCK) for i, c in enumerate(CATALOG)],
        )
        weights = np.array([c[5] for c in CATALOG], dtype=float)
        weights /= weights.sum()
        today, sale_id, sales, items = date.today(), 0, [], []
        for t in range(days):
            d = today - timedelta(days=days - 1 - t)
            factor = (1 + 0.003 * t) * (1.35 if d.weekday() >= 4 else 1.0) * (0.9 if d.weekday() == 0 else 1.0)
            for _ in range(rng.poisson(28 * factor)):
                sale_id += 1
                ts = f"{d.isoformat()} {int(rng.integers(7, 21)):02d}:{int(rng.integers(0, 60)):02d}:00"
                total = 0.0
                for idx in rng.choice(n, size=int(rng.integers(1, 5)), replace=False, p=weights):
                    qty = int(rng.integers(1, 4))
                    items.append((sale_id, int(idx) + 1, qty, CATALOG[idx][3], CATALOG[idx][4]))
                    total += qty * CATALOG[idx][3]
                sales.append((sale_id, ts, round(total, 2)))
        # Clientes frecuentes: ~35 % de las ventas se asocian a uno (generador aparte para no
        # alterar la serie de ventas). El resto es consumidor final.
        conn.executemany("INSERT INTO customers (id, name, phone, email) VALUES (?,?,?,?)",
                         [(i + 1, *c) for i, c in enumerate(CUSTOMERS)])
        crng = np.random.default_rng(seed + 1)
        loyalty = np.linspace(2, 0.5, len(CUSTOMERS))
        loyalty /= loyalty.sum()
        sales = [(sid, ts, total, int(crng.choice(len(CUSTOMERS), p=loyalty)) + 1 if crng.random() < 0.35 else None)
                 for sid, ts, total in sales]
        conn.executemany("INSERT INTO sales (id, sold_at, total, customer_id) VALUES (?,?,?,?)", sales)
        conn.executemany(
            "INSERT INTO sale_items (sale_id, product_id, quantity, unit_price, unit_cost) VALUES (?,?,?,?,?)", items
        )
    return {"products": n, "sales": len(sales), "items": len(items), "customers": len(CUSTOMERS)}
