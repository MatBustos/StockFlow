import unittest
import sqlite3
from models.product import Product
from repositories.product_repo import ProductRepository
from services.product_service import ProductService, ValidationError


class TestProductRepository(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
            CREATE TABLE categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT ''
            );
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
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (category_id) REFERENCES categories(id)
            );
        """)
        self.repo = ProductRepository(self.conn)

    def tearDown(self):
        self.conn.close()

    def _make_product(self, **kwargs):
        defaults = {
            "name": "Test Product",
            "sku": "TST-001",
            "unit_price": 9.99,
            "stock_quantity": 50,
            "reorder_level": 10,
        }
        defaults.update(kwargs)
        return Product(**defaults)

    def test_insert_and_get_by_id(self):
        p = self._make_product()
        p.id = self.repo.insert(p)
        self.assertIsNotNone(p.id)

        fetched = self.repo.get_by_id(p.id)
        self.assertEqual(fetched.name, "Test Product")
        self.assertEqual(fetched.sku, "TST-001")
        self.assertEqual(fetched.unit_price, 9.99)

    def test_get_by_sku(self):
        p = self._make_product()
        self.repo.insert(p)
        fetched = self.repo.get_by_sku("TST-001")
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.name, "Test Product")

    def test_get_by_sku_not_found(self):
        result = self.repo.get_by_sku("NONEXISTENT")
        self.assertIsNone(result)

    def test_get_all(self):
        self.repo.insert(self._make_product(name="A", sku="A-001"))
        self.repo.insert(self._make_product(name="B", sku="B-001"))
        products = self.repo.get_all()
        self.assertEqual(len(products), 2)

    def test_search(self):
        self.repo.insert(self._make_product(name="Wireless Mouse", sku="WM-001"))
        self.repo.insert(self._make_product(name="Keyboard", sku="KB-001"))
        results = self.repo.search("mouse")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Wireless Mouse")

    def test_search_by_sku(self):
        self.repo.insert(self._make_product(name="Mouse", sku="WM-001"))
        results = self.repo.search("WM-001")
        self.assertEqual(len(results), 1)

    def test_low_stock(self):
        self.repo.insert(self._make_product(name="Low", sku="LOW-001", stock_quantity=3, reorder_level=10))
        self.repo.insert(self._make_product(name="OK", sku="OK-001", stock_quantity=50, reorder_level=10))
        low = self.repo.get_low_stock()
        self.assertEqual(len(low), 1)
        self.assertEqual(low[0].name, "Low")

    def test_update(self):
        p = self._make_product()
        p.id = self.repo.insert(p)
        p.name = "Updated Product"
        p.unit_price = 19.99
        self.repo.update(p)
        fetched = self.repo.get_by_id(p.id)
        self.assertEqual(fetched.name, "Updated Product")
        self.assertEqual(fetched.unit_price, 19.99)

    def test_update_stock(self):
        p = self._make_product(stock_quantity=50)
        p.id = self.repo.insert(p)
        self.repo.update_stock(p.id, 25)
        fetched = self.repo.get_by_id(p.id)
        self.assertEqual(fetched.stock_quantity, 25)

    def test_soft_delete(self):
        p = self._make_product()
        p.id = self.repo.insert(p)
        self.repo.delete(p.id)
        fetched = self.repo.get_by_id(p.id)
        self.assertFalse(fetched.is_active)

    def test_count(self):
        self.assertEqual(self.repo.count(), 0)
        self.repo.insert(self._make_product(sku="A-001"))
        self.assertEqual(self.repo.count(), 1)


class TestProductService(unittest.TestCase):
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
        """)
        repo = ProductRepository(self.conn)
        self.service = ProductService(repo)

    def tearDown(self):
        self.conn.close()

    def test_add_product(self):
        p = self.service.add_product("Widget", "WDG-001", 9.99)
        self.assertEqual(p.name, "Widget")
        self.assertEqual(p.sku, "WDG-001")

    def test_add_product_empty_name(self):
        with self.assertRaises((ValidationError, ValueError)):
            self.service.add_product("", "WDG-001", 9.99)

    def test_add_product_negative_price(self):
        with self.assertRaises((ValidationError, ValueError)):
            self.service.add_product("Widget", "WDG-001", -5.0)

    def test_add_product_duplicate_sku(self):
        self.service.add_product("Widget A", "WDG-001", 9.99)
        with self.assertRaises(ValidationError):
            self.service.add_product("Widget B", "WDG-001", 19.99)

    def test_sku_auto_uppercase(self):
        p = self.service.add_product("Widget", "wdg-001", 9.99)
        self.assertEqual(p.sku, "WDG-001")

    def test_update_stock(self):
        p = self.service.add_product("Widget", "WDG-001", 9.99, stock_quantity=50)
        self.service.update_stock(p.id, 25)
        fetched = self.service.get_product(p.id)
        self.assertEqual(fetched.stock_quantity, 25)

    def test_adjust_stock_positive(self):
        p = self.service.add_product("Widget", "WDG-001", 9.99, stock_quantity=50)
        new_qty = self.service.adjust_stock(p.id, 10)
        self.assertEqual(new_qty, 60)

    def test_adjust_stock_negative(self):
        p = self.service.add_product("Widget", "WDG-001", 9.99, stock_quantity=50)
        new_qty = self.service.adjust_stock(p.id, -30)
        self.assertEqual(new_qty, 20)

    def test_adjust_stock_below_zero(self):
        p = self.service.add_product("Widget", "WDG-001", 9.99, stock_quantity=5)
        with self.assertRaises(ValidationError):
            self.service.adjust_stock(p.id, -10)

    def test_delete_product(self):
        p = self.service.add_product("Widget", "WDG-001", 9.99)
        self.service.delete_product(p.id)
        all_products = self.service.get_all_products()
        self.assertEqual(len(all_products), 0)


if __name__ == "__main__":
    unittest.main()
