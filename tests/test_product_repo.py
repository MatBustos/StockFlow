import unittest
import sqlite3
from models.product import Product
from repositories.product_repo import ProductRepository


class TestProductRepositoryEdgeCases(unittest.TestCase):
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
        self.repo = ProductRepository(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_zero_price_product(self):
        p = Product(name="Free Item", sku="FREE-001", unit_price=0.0, stock_quantity=10)
        p.id = self.repo.insert(p)
        fetched = self.repo.get_by_id(p.id)
        self.assertEqual(fetched.unit_price, 0.0)

    def test_large_stock_quantity(self):
        p = Product(name="Bulk Item", sku="BULK-001", unit_price=1.0, stock_quantity=999999)
        p.id = self.repo.insert(p)
        fetched = self.repo.get_by_id(p.id)
        self.assertEqual(fetched.stock_quantity, 999999)

    def test_search_empty_query(self):
        self.repo.insert(Product(name="Widget", sku="WDG-001", unit_price=10.0))
        results = self.repo.search("")
        self.assertEqual(len(results), 1)

    def test_search_no_results(self):
        self.repo.insert(Product(name="Widget", sku="WDG-001", unit_price=10.0))
        results = self.repo.search("nonexistent")
        self.assertEqual(len(results), 0)

    def test_excludes_inactive_products(self):
        p1 = Product(name="Active", sku="ACT-001", unit_price=10.0)
        p1.id = self.repo.insert(p1)
        p2 = Product(name="Inactive", sku="INA-001", unit_price=10.0)
        p2.id = self.repo.insert(p2)
        self.repo.delete(p2.id)

        active = self.repo.get_all(active_only=True)
        self.assertEqual(len(active), 1)
        self.assertEqual(active[0].name, "Active")

        all_products = self.repo.get_all(active_only=False)
        self.assertEqual(len(all_products), 2)

    def test_low_stock_boundary(self):
        self.repo.insert(Product(name="At Level", sku="AT-001", unit_price=10.0,
                                 stock_quantity=10, reorder_level=10))
        self.repo.insert(Product(name="Above", sku="AB-001", unit_price=10.0,
                                 stock_quantity=11, reorder_level=10))
        low = self.repo.get_low_stock()
        self.assertEqual(len(low), 1)
        self.assertEqual(low[0].name, "At Level")


if __name__ == "__main__":
    unittest.main()
