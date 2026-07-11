import unittest
import sqlite3
from models.product import Product
from models.order import Order, OrderItem
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository
from services.product_service import ProductService, ValidationError
from services.order_service import OrderService, InsufficientStockError
from services.report_service import ReportService


class TestOrderService(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                sku TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT '',
                unit_price REAL NOT NULL CHECK(unit_price >= 0),
                stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK(stock_quantity >= 0),
                reorder_level INTEGER NOT NULL DEFAULT 10 CHECK(reorder_level >= 0),
                category_id INTEGER,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number TEXT NOT NULL UNIQUE,
                customer_name TEXT NOT NULL,
                order_date TEXT NOT NULL DEFAULT (datetime('now')),
                status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'confirmed', 'cancelled')),
                total_amount REAL NOT NULL DEFAULT 0,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                unit_price REAL NOT NULL CHECK(unit_price >= 0),
                line_total REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
        """)
        self.product_repo = ProductRepository(self.conn)
        self.order_repo = OrderRepository(self.conn)
        self.product_service = ProductService(self.product_repo)
        self.order_service = OrderService(self.order_repo, self.product_repo)

    def tearDown(self):
        self.conn.close()

    def _add_product(self, name="Widget", sku="WDG-001", price=10.0, stock=50):
        return self.product_service.add_product(name, sku, price, stock_quantity=stock)

    def test_create_order(self):
        p = self._add_product()
        order = self.order_service.create_order("Acme Corp", [(p.id, 5)])
        self.assertEqual(order.customer_name, "Acme Corp")
        self.assertEqual(len(order.items), 1)
        self.assertEqual(order.total_amount, 50.0)

    def test_create_order_stock_deducted(self):
        p = self._add_product(stock=50)
        self.order_service.create_order("Acme Corp", [(p.id, 10)])
        updated = self.product_repo.get_by_id(p.id)
        self.assertEqual(updated.stock_quantity, 40)

    def test_create_order_insufficient_stock(self):
        p = self._add_product(stock=5)
        with self.assertRaises(InsufficientStockError):
            self.order_service.create_order("Acme Corp", [(p.id, 10)])

    def test_create_order_empty_customer(self):
        p = self._add_product()
        with self.assertRaises(ValidationError):
            self.order_service.create_order("", [(p.id, 5)])

    def test_create_order_no_items(self):
        with self.assertRaises(ValidationError):
            self.order_service.create_order("Acme Corp", [])

    def test_create_order_nonexistent_product(self):
        with self.assertRaises(ValidationError):
            self.order_service.create_order("Acme Corp", [(999, 5)])

    def test_create_multi_item_order(self):
        p1 = self._add_product("Mouse", "M-001", 20.0, 100)
        p2 = self._add_product("Keyboard", "K-001", 50.0, 50)
        order = self.order_service.create_order("Acme Corp", [(p1.id, 3), (p2.id, 2)])
        self.assertEqual(order.total_amount, 160.0)
        self.assertEqual(len(order.items), 2)

    def test_cancel_order_restores_stock(self):
        p = self._add_product(stock=50)
        order = self.order_service.create_order("Acme Corp", [(p.id, 10)])
        self.order_service.cancel_order(order.id)
        updated = self.product_repo.get_by_id(p.id)
        self.assertEqual(updated.stock_quantity, 50)

    def test_confirm_order(self):
        p = self._add_product()
        order = self.order_service.create_order("Acme Corp", [(p.id, 5)])
        self.order_service.confirm_order(order.id)
        fetched = self.order_service.get_order(order.id)
        self.assertEqual(fetched.status, "confirmed")

    def test_get_all_orders(self):
        p = self._add_product()
        self.order_service.create_order("A", [(p.id, 1)])
        self.order_service.create_order("B", [(p.id, 1)])
        orders = self.order_service.get_all_orders()
        self.assertEqual(len(orders), 2)


class TestReportService(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                sku TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT '',
                unit_price REAL NOT NULL CHECK(unit_price >= 0),
                stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK(stock_quantity >= 0),
                reorder_level INTEGER NOT NULL DEFAULT 10 CHECK(reorder_level >= 0),
                category_id INTEGER,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number TEXT NOT NULL UNIQUE,
                customer_name TEXT NOT NULL,
                order_date TEXT NOT NULL DEFAULT (datetime('now')),
                status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'confirmed', 'cancelled')),
                total_amount REAL NOT NULL DEFAULT 0,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                unit_price REAL NOT NULL CHECK(unit_price >= 0),
                line_total REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
        """)
        self.product_repo = ProductRepository(self.conn)
        self.order_repo = OrderRepository(self.conn)
        self.product_service = ProductService(self.product_repo)
        self.order_service = OrderService(self.order_repo, self.product_repo)
        self.report_service = ReportService(self.product_repo, self.order_repo)

    def tearDown(self):
        self.conn.close()

    def test_inventory_report(self):
        self.product_service.add_product("A", "A-001", 10.0, stock_quantity=50)
        self.product_service.add_product("B", "B-001", 20.0, stock_quantity=30)
        report = self.report_service.inventory_report()
        self.assertEqual(report["total_products"], 2)
        self.assertAlmostEqual(report["total_value"], 1100.0)

    def test_low_stock_report(self):
        self.product_service.add_product("Low", "L-001", 10.0, stock_quantity=3, reorder_level=10)
        self.product_service.add_product("OK", "O-001", 10.0, stock_quantity=50, reorder_level=10)
        report = self.report_service.low_stock_report()
        self.assertEqual(len(report), 1)
        self.assertEqual(report[0]["name"], "Low")

    def test_sales_report(self):
        p = self.product_service.add_product("A", "A-001", 10.0, stock_quantity=100)
        order = self.order_service.create_order("Customer", [(p.id, 5)])
        self.order_service.confirm_order(order.id)
        report = self.report_service.sales_report("2020-01-01", "2030-12-31")
        self.assertEqual(report["total_orders"], 1)
        self.assertAlmostEqual(report["total_revenue"], 50.0)


if __name__ == "__main__":
    unittest.main()
