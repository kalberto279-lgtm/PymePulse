"""Pruebas del núcleo (unittest: compatible con `python -m unittest` y con pytest)."""
import unittest
from datetime import date, timedelta

from app.db import get_connection
from app.exceptions import InsufficientStockError, NotFoundError, ValidationError
from app.services import analytics, customers, explorer, forecast, inventory, reports, sales, seed


class BaseCase(unittest.TestCase):
    def setUp(self):
        self.db = get_connection(":memory:")
        self.pid = inventory.add_product(self.db, "tst-1", "Producto prueba", "Pruebas", 2.50, 1.50, 10, 3)

    def tearDown(self):
        self.db.close()


class InventoryTests(BaseCase):
    def test_add_normalizes_sku(self):
        self.assertEqual(inventory.get_product(self.db, self.pid)["sku"], "TST-1")

    def test_duplicate_sku_rejected(self):
        with self.assertRaises(ValidationError):
            inventory.add_product(self.db, "TST-1", "Otro", "X", 1, 0.5, 1)

    def test_invalid_inputs_rejected(self):
        bad = [("", "n", "c", 1, 1, 1), ("S", "n", "c", 0, 1, 1), ("S", "n", "c", "abc", 1, 1),
               ("S", "n", "c", 1, -1, 1), ("S", "n", "c", 1, 1, 1.5), ("S", "n", "c", float("nan"), 1, 1)]
        for args in bad:
            with self.subTest(args=args), self.assertRaises(ValidationError):
                inventory.add_product(self.db, *args)

    def test_adjust_stock_and_floor(self):
        self.assertEqual(inventory.adjust_stock(self.db, self.pid, 5), 15)
        with self.assertRaises(InsufficientStockError):
            inventory.adjust_stock(self.db, self.pid, -99)

    def test_missing_product(self):
        with self.assertRaises(NotFoundError):
            inventory.get_product(self.db, 999)

    def test_low_stock_alert(self):
        inventory.adjust_stock(self.db, self.pid, -8)
        self.assertEqual(list(inventory.low_stock(self.db)["sku"]), ["TST-1"])


class SalesTests(BaseCase):
    def test_sale_updates_stock_and_total(self):
        sale_id = sales.register_sale(self.db, [(self.pid, 2), (self.pid, 1)])
        self.assertEqual(inventory.get_product(self.db, self.pid)["stock"], 7)
        self.assertEqual(self.db.execute("SELECT total FROM sales WHERE id=?", (sale_id,)).fetchone()[0], 7.5)

    def test_insufficient_stock_is_atomic(self):
        other = inventory.add_product(self.db, "TST-2", "Otro", "Pruebas", 1, 0.5, 1)
        with self.assertRaises(InsufficientStockError):
            sales.register_sale(self.db, [(self.pid, 2), (other, 5)])
        self.assertEqual(inventory.get_product(self.db, self.pid)["stock"], 10)  # rollback
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM sales").fetchone()[0], 0)

    def test_empty_and_bad_quantity(self):
        for items in ([], [(self.pid, 0)], [(self.pid, -1)], [(self.pid, "x")]):
            with self.subTest(items=items), self.assertRaises(ValidationError):
                sales.register_sale(self.db, items)


class CustomerTests(BaseCase):
    def test_add_and_history(self):
        cid = customers.add_customer(self.db, "Ana López", "7777-8888", "ANA@correo.sv")
        self.assertEqual(customers.get_customer(self.db, cid)["email"], "ana@correo.sv")
        sales.register_sale(self.db, [(self.pid, 2)], customer_id=cid)
        row = customers.list_customers(self.db).iloc[0]
        self.assertEqual((row["purchases"], row["spent"]), (1, 5.0))
        self.assertEqual(len(customers.purchase_history(self.db, cid)), 1)

    def test_invalid_customer_data(self):
        for args in (("",), ("Ana", "12"), ("Ana", None, "no-es-correo")):
            with self.subTest(args=args), self.assertRaises(ValidationError):
                customers.add_customer(self.db, *args)

    def test_duplicate_email(self):
        customers.add_customer(self.db, "Ana", email="a@b.com")
        with self.assertRaises(ValidationError):
            customers.add_customer(self.db, "Otra Ana", email="A@B.com")

    def test_sale_with_unknown_customer_is_rejected(self):
        with self.assertRaises(NotFoundError):
            sales.register_sale(self.db, [(self.pid, 1)], customer_id=999)
        self.assertEqual(inventory.get_product(self.db, self.pid)["stock"], 10)


class ExplorerTests(BaseCase):
    def test_tables_and_schema(self):
        t = explorer.tables(self.db).set_index("table")["rows"]
        self.assertEqual(t["products"], 1)
        self.assertIn("customer_id", set(explorer.schema(self.db, "sales")["column"]))

    def test_select_query(self):
        df = explorer.run_query(self.db, "SELECT sku, stock FROM products;")
        self.assertEqual(df.iloc[0]["sku"], "TST-1")

    def test_writes_are_blocked(self):
        for sql in ("DELETE FROM products", "SELECT 1; DROP TABLE products", "UPDATE products SET stock=0"):
            with self.subTest(sql=sql), self.assertRaises(ValidationError):
                explorer.run_query(self.db, sql)
        self.assertEqual(inventory.get_product(self.db, self.pid)["stock"], 10)

    def test_unknown_table(self):
        with self.assertRaises(ValidationError):
            explorer.preview(self.db, "usuarios")


class AnalyticsForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = get_connection(":memory:")
        cls.info = seed.load_demo_data(cls.db, days=90, seed=1)
        cls.end, cls.start = date.today(), date.today() - timedelta(days=89)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_seed_counts(self):
        self.assertEqual(self.info["products"], len(seed.CATALOG))
        self.assertGreater(self.info["sales"], 1500)
        linked = self.db.execute("SELECT COUNT(*) FROM sales WHERE customer_id IS NOT NULL").fetchone()[0]
        self.assertTrue(0.25 < linked / self.info["sales"] < 0.45)

    def test_kpis_consistent(self):
        k = analytics.kpis(self.db, self.start, self.end)
        daily = analytics.daily_sales(self.db, self.start, self.end)
        self.assertAlmostEqual(k["revenue"], daily["revenue"].sum(), places=1)
        self.assertEqual(k["tickets"], daily["tickets"].sum())
        self.assertTrue(0 < k["margin_pct"] < 60)

    def test_bad_date_range(self):
        with self.assertRaises(ValidationError):
            analytics.kpis(self.db, self.end, self.start)

    def test_top_and_categories(self):
        self.assertLessEqual(len(analytics.top_products(self.db, self.start, self.end, 5)), 5)
        self.assertEqual(set(analytics.category_breakdown(self.db, self.start, self.end)["category"]),
                         {c[2] for c in seed.CATALOG})

    def test_weekday_hour_grid(self):
        grid = analytics.weekday_hour(self.db, self.start, self.end)
        self.assertEqual(grid.shape[0], 7)
        self.assertEqual(int(grid.to_numpy().sum()), analytics.kpis(self.db, self.start, self.end)["tickets"])

    def test_forecast_quality(self):
        res = forecast.forecast_revenue(analytics.daily_sales(self.db, self.start, self.end), horizon=14)
        self.assertEqual(len(res.forecast), 14)
        self.assertLess(res.mape, 25)  # error medio < 25 % en el hold-out
        self.assertTrue((res.forecast["lower"] <= res.forecast["predicted"]).all())

    def test_forecast_needs_history(self):
        short = analytics.daily_sales(self.db, self.end - timedelta(days=9), self.end)
        with self.assertRaises(ValidationError):
            forecast.forecast_revenue(short)

    def test_reorder_suggestions(self):
        df = forecast.reorder_suggestions(self.db)
        self.assertEqual(len(df), len(seed.CATALOG))
        self.assertTrue((df["suggested"] >= 0).all())

    def test_pdf_report(self):
        import tempfile, pathlib
        with tempfile.TemporaryDirectory() as tmp:
            out = reports.generate_pdf_report(self.db, pathlib.Path(tmp) / "r.pdf", self.start, self.end)
            self.assertEqual(out.read_bytes()[:4], b"%PDF")


if __name__ == "__main__":
    unittest.main()
