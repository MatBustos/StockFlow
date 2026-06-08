import unittest
import sqlite3
from models.product import Product
from models.order import Order, OrderItem
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository
from repositories.category_repo import CategoryRepository
from models.category import Category


class TestCategoryRepository(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("""
            CREATE TABLE categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT ''
            )
        """)
        self.repo = CategoryRepository(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_insert_and_get_all(self):
        self.repo.insert(Category(name="Electronics", description="Electronic devices"))
        self.repo.insert(Category(name="Peripherals", description="Computer peripherals"))
        cats = self.repo.get_all()
        self.assertEqual(len(cats), 2)
        self.assertEqual(cats[0].name, "Electronics")

    def test_get_by_id(self):
        cat = Category(name="Test", description="Test category")
        cat.id = self.repo.insert(cat)
        fetched = self.repo.get_by_id(cat.id)
        self.assertEqual(fetched.name, "Test")

    def test_get_by_name(self):
        self.repo.insert(Category(name="Electronics"))
        fetched = self.repo.get_by_name("Electronics")
        self.assertIsNotNone(fetched)

    def test_update(self):
        cat = Category(name="Old Name")
        cat.id = self.repo.insert(cat)
        cat.name = "New Name"
        self.repo.update(cat)
        fetched = self.repo.get_by_id(cat.id)
        self.assertEqual(fetched.name, "New Name")

    def test_delete(self):
        cat = Category(name="ToDelete")
        cat.id = self.repo.insert(cat)
        self.repo.delete(cat.id)
        self.assertIsNone(self.repo.get_by_id(cat.id))


class TestOrderRepository(unittest.TestCase):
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

    def tearDown(self):
        self.conn.close()

    def _make_product(self, name="Widget", sku="WDG-001", price=10.0, stock=50):
        p = Product(name=name, sku=sku, unit_price=price, stock_quantity=stock, reorder_level=10)
        p.id = self.product_repo.insert(p)
        return p

    def test_insert_order_with_items(self):
        p = self._make_product()
        order = Order(
            order_number="ORD-001",
            customer_name="Test Customer",
            total_amount=50.0,
            items=[
                OrderItem(product_id=p.id, quantity=5, unit_price=10.0, line_total=50.0)
            ],
        )
        order_id = self.order_repo.insert(order)
        self.assertIsNotNone(order_id)

        fetched = self.order_repo.get_by_id(order_id)
        self.assertEqual(fetched.customer_name, "Test Customer")
        self.assertEqual(len(fetched.items), 1)
        self.assertEqual(fetched.items[0].quantity, 5)

    def test_get_all_orders(self):
        p = self._make_product()
        self.order_repo.insert(Order(
            order_number="ORD-001", customer_name="A", total_amount=10.0,
            items=[OrderItem(product_id=p.id, quantity=1, unit_price=10.0, line_total=10.0)],
        ))
        self.order_repo.insert(Order(
            order_number="ORD-002", customer_name="B", total_amount=20.0,
            items=[OrderItem(product_id=p.id, quantity=2, unit_price=10.0, line_total=20.0)],
        ))
        orders = self.order_repo.get_all()
        self.assertEqual(len(orders), 2)

    def test_update_status(self):
        p = self._make_product()
        order = Order(
            order_number="ORD-001", customer_name="Test", total_amount=10.0,
            items=[OrderItem(product_id=p.id, quantity=1, unit_price=10.0, line_total=10.0)],
        )
        order.id = self.order_repo.insert(order)
        self.order_repo.update_status(order.id, "confirmed")
        fetched = self.order_repo.get_by_id(order.id)
        self.assertEqual(fetched.status, "confirmed")

    def test_count(self):
        self.assertEqual(self.order_repo.count(), 0)
        p = self._make_product()
        self.order_repo.insert(Order(
            order_number="ORD-001", customer_name="Test", total_amount=10.0,
            items=[OrderItem(product_id=p.id, quantity=1, unit_price=10.0, line_total=10.0)],
        ))
        self.assertEqual(self.order_repo.count(), 1)


if __name__ == "__main__":
    unittest.main()
