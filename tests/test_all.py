import unittest
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from database.db_manager import DatabaseManager
from database.schema import SCHEMA_SQL
from models.product import Product
from models.category import Category
from models.order import Order, OrderItem
from models.expense import Expense
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository
from repositories.category_repo import CategoryRepository
from repositories.expense_repo import ExpenseRepository
from services.product_service import ProductService
from utils.validators import ValidationError
from services.order_service import OrderService, InsufficientStockError
from services.balance_service import BalanceService
from services.report_service import ReportService


def _temp_db():
    return os.path.join(tempfile.gettempdir(), f"stockflow_test_{os.getpid()}.db")


class TestDatabaseManager(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._db_path = _temp_db()
        cls.db = DatabaseManager(cls._db_path)
        cls.db.initialize_schema()

    def test_schema_creates_tables(self):
        conn = self.db.connect()
        try:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
            table_names = [t["name"] for t in tables]
            self.assertIn("categories", table_names)
            self.assertIn("products", table_names)
            self.assertIn("orders", table_names)
            self.assertIn("order_items", table_names)
            self.assertIn("expenses", table_names)
        finally:
            conn.close()

    @classmethod
    def tearDownClass(cls):
        try:
            os.remove(cls._db_path)
        except OSError:
            pass


class TestCategoryRepository(unittest.TestCase):
    def setUp(self):
        self._db_path = _temp_db() + "_cat_" + self._testMethodName
        self.db = DatabaseManager(self._db_path)
        self.db.initialize_schema()
        self.repo = CategoryRepository(self.db)

    def tearDown(self):
        try:
            os.remove(self._db_path)
        except OSError:
            pass

    def test_insert_and_get_all(self):
        self.repo.insert(Category(name="Bebidas", description="Bebidas y refrescos"))
        self.repo.insert(Category(name="Snacks"))
        cats = self.repo.get_all()
        self.assertEqual(len(cats), 2)

    def test_get_by_id(self):
        self.repo.insert(Category(name="Bebidas"))
        cat = self.repo.get_by_id(1)
        self.assertIsNotNone(cat)
        self.assertEqual(cat.name, "Bebidas")

    def test_get_by_name(self):
        self.repo.insert(Category(name="Bebidas"))
        cat = self.repo.get_by_name("Bebidas")
        self.assertIsNotNone(cat)

    def test_update(self):
        self.repo.insert(Category(name="Bebidas"))
        cat = self.repo.get_by_id(1)
        cat.name = "Bebidas y Snacks"
        self.repo.update(cat)
        updated = self.repo.get_by_id(1)
        self.assertEqual(updated.name, "Bebidas y Snacks")

    def test_delete(self):
        self.repo.insert(Category(name="Bebidas"))
        self.repo.delete(1)
        cat = self.repo.get_by_id(1)
        self.assertIsNone(cat)


class TestProductRepository(unittest.TestCase):
    def setUp(self):
        self._db_path = _temp_db() + "_prod_" + self._testMethodName
        self.db = DatabaseManager(self._db_path)
        self.db.initialize_schema()
        self.cat_repo = CategoryRepository(self.db)
        self.cat_repo.insert(Category(name="Snacks"))
        self.repo = ProductRepository(self.db)

    def tearDown(self):
        try:
            os.remove(self._db_path)
        except OSError:
            pass

    def test_insert_and_get(self):
        p = Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20)
        p_id = self.repo.insert(p)
        self.assertIsNotNone(p_id)
        found = self.repo.get_by_id(p_id)
        self.assertEqual(found.name, "Papas Fritas")

    def test_get_by_sku(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        found = self.repo.get_by_sku("PAP-001")
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "Papas Fritas")

    def test_get_all(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        self.repo.insert(Product(name="Gaseosa", sku="GAS-001", price=300, stock=15))
        all_prods = self.repo.get_all()
        self.assertEqual(len(all_prods), 2)

    def test_search(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        self.repo.insert(Product(name="Gaseosa", sku="GAS-001", price=300, stock=15))
        results = self.repo.search("gaseosa")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Gaseosa")

    def test_get_low_stock(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        self.repo.insert(Product(name="Chicle", sku="CHI-001", price=50, stock=2, reorder_level=5))
        low = self.repo.get_low_stock()
        self.assertEqual(len(low), 1)
        self.assertEqual(low[0].sku, "CHI-001")

    def test_update(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        p = self.repo.get_by_sku("PAP-001")
        p.price = 550
        self.repo.update(p)
        updated = self.repo.get_by_id(p.id)
        self.assertEqual(updated.price, 550)

    def test_update_stock(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        self.repo.update_stock(1, 100)
        updated = self.repo.get_by_id(1)
        self.assertEqual(updated.stock, 100)

    def test_deduct_stock(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        result = self.repo.deduct_stock(1, 10)
        self.assertTrue(result)
        updated = self.repo.get_by_id(1)
        self.assertEqual(updated.stock, 10)

    def test_deduct_stock_insufficient(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=5))
        result = self.repo.deduct_stock(1, 99999)
        self.assertFalse(result)

    def test_delete(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        self.repo.insert(Product(name="Gaseosa", sku="GAS-001", price=300, stock=15))
        self.repo.delete(1)
        found = self.repo.get_by_id(1)
        self.assertIsNotNone(found)
        self.assertFalse(found.is_active)

    def test_count(self):
        self.repo.insert(Product(name="Papas Fritas", sku="PAP-001", price=500, stock=20))
        self.repo.insert(Product(name="Gaseosa", sku="GAS-001", price=300, stock=15))
        count = self.repo.count(active_only=True)
        self.assertEqual(count, 2)


class TestProductService(unittest.TestCase):
    def setUp(self):
        self._db_path = _temp_db() + "_psrv_" + self._testMethodName
        self.db = DatabaseManager(self._db_path)
        self.db.initialize_schema()
        self.cat_repo = CategoryRepository(self.db)
        self.cat_repo.insert(Category(name="Snacks"))
        self.product_repo = ProductRepository(self.db)
        self.service = ProductService(self.product_repo, self.cat_repo)

    def tearDown(self):
        try:
            os.remove(self._db_path)
        except OSError:
            pass

    def test_add_product(self):
        p = Product(name="Galletitas", sku="GAL-001", price=200, stock=30, category_id=1)
        p_id = self.service.add_product(p)
        self.assertIsNotNone(p_id)

    def test_add_product_empty_name(self):
        p = Product(name="", sku="EMP-001", price=100, stock=10)
        with self.assertRaises(ValidationError):
            self.service.add_product(p)

    def test_add_product_duplicate_sku(self):
        self.service.add_product(Product(name="Galletitas", sku="GAL-001", price=200, stock=30))
        p = Product(name="Otra", sku="GAL-001", price=100, stock=10)
        with self.assertRaises(ValidationError):
            self.service.add_product(p)

    def test_sku_to_uppercase(self):
        p = Product(name="Cerveza", sku="cer-001", price=400, stock=50)
        p_id = self.service.add_product(p)
        prod = self.service.get_product(p_id)
        self.assertEqual(prod.sku, "CER-001")

    def test_update_product(self):
        self.service.add_product(Product(name="Galletitas", sku="GAL-001", price=200, stock=30))
        prod = self.product_repo.get_by_sku("GAL-001")
        prod.price = 250
        self.service.update_product(prod)
        updated = self.service.get_product(prod.id)
        self.assertEqual(updated.price, 250)

    def test_adjust_stock_positive(self):
        self.service.add_product(Product(name="Galletitas", sku="GAL-001", price=200, stock=30))
        prod = self.product_repo.get_by_sku("GAL-001")
        self.service.adjust_stock(prod.id, 10)
        updated = self.service.get_product(prod.id)
        self.assertEqual(updated.stock, 40)

    def test_adjust_stock_negative(self):
        self.service.add_product(Product(name="Galletitas", sku="GAL-001", price=200, stock=30))
        prod = self.product_repo.get_by_sku("GAL-001")
        self.service.adjust_stock(prod.id, -5)
        updated = self.service.get_product(prod.id)
        self.assertEqual(updated.stock, 25)

    def test_adjust_stock_below_zero(self):
        self.service.add_product(Product(name="Galletitas", sku="GAL-001", price=200, stock=5))
        with self.assertRaises(ValidationError):
            self.service.adjust_stock(1, -99999)

    def test_delete_product(self):
        self.service.add_product(Product(name="Galletitas", sku="GAL-001", price=200, stock=30))
        self.service.delete_product(1)
        prod = self.product_repo.get_by_id(1)
        self.assertIsNotNone(prod)
        self.assertFalse(prod.is_active)


class TestOrderService(unittest.TestCase):
    def setUp(self):
        self._db_path = _temp_db() + "_ord_" + self._testMethodName
        self.db = DatabaseManager(self._db_path)
        self.db.initialize_schema()
        self.cat_repo = CategoryRepository(self.db)
        self.cat_repo.insert(Category(name="Snacks"))
        self.product_repo = ProductRepository(self.db)
        self.order_repo = OrderRepository(self.db)
        self.product_service = ProductService(self.product_repo, self.cat_repo)
        self.service = OrderService(self.order_repo, self.product_repo)

        self.product_service.add_product(Product(
            name="Coca Cola", sku="COCA-001", price=350, stock=50, category_id=1
        ))
        self.product_service.add_product(Product(
            name="Alfajor", sku="ALF-001", price=150, stock=30, category_id=1
        ))

    def tearDown(self):
        try:
            os.remove(self._db_path)
        except OSError:
            pass

    def test_create_order(self):
        order = Order(
            customer_name="Juan",
            items=[OrderItem(product_id=1, quantity=2, unit_price=350,
                             line_total=700, product_name="Coca Cola")],
        )
        order_id = self.service.create_order(order)
        self.assertIsNotNone(order_id)
        prod = self.product_repo.get_by_id(1)
        self.assertEqual(prod.stock, 48)

    def test_create_order_insufficient_stock(self):
        order = Order(
            customer_name="Pedro",
            items=[OrderItem(product_id=1, quantity=999, unit_price=350,
                             line_total=999*350, product_name="Coca Cola")],
        )
        with self.assertRaises(InsufficientStockError):
            self.service.create_order(order)

    def test_create_order_empty_customer(self):
        order = Order(
            customer_name="",
            items=[OrderItem(product_id=1, quantity=1, unit_price=350,
                             line_total=350, product_name="Coca Cola")],
        )
        with self.assertRaises(ValidationError):
            self.service.create_order(order)

    def test_create_order_no_items(self):
        order = Order(customer_name="Ana", items=[])
        with self.assertRaises(ValidationError):
            self.service.create_order(order)

    def test_cancel_order_restores_stock(self):
        order = Order(
            customer_name="Carlos",
            items=[OrderItem(product_id=1, quantity=3, unit_price=350,
                             line_total=1050, product_name="Coca Cola")],
        )
        order_id = self.service.create_order(order)
        stock_after_sale = self.product_repo.get_by_id(1).stock
        self.assertEqual(stock_after_sale, 47)

        self.service.cancel_order(order_id)
        stock_after_cancel = self.product_repo.get_by_id(1).stock
        self.assertEqual(stock_after_cancel, 50)

    def test_confirm_order(self):
        order = Order(
            customer_name="Lucia",
            items=[OrderItem(product_id=2, quantity=2, unit_price=150,
                             line_total=300, product_name="Alfajor")],
        )
        order_id = self.service.create_order(order)
        self.service.confirm_order(order_id)
        fetched = self.service.get_order(order_id)
        self.assertEqual(fetched.status, "confirmed")

    def test_get_all_orders(self):
        order = Order(
            customer_name="Juan",
            items=[OrderItem(product_id=1, quantity=1, unit_price=350,
                             line_total=350, product_name="Coca Cola")],
        )
        self.service.create_order(order)
        orders = self.service.get_all_orders()
        self.assertEqual(len(orders), 1)


class TestBalanceAndReports(unittest.TestCase):
    def setUp(self):
        self._db_path = _temp_db() + "_bal_" + self._testMethodName
        self.db = DatabaseManager(self._db_path)
        self.db.initialize_schema()
        self.cat_repo = CategoryRepository(self.db)
        self.cat_repo.insert(Category(name="Snacks"))
        self.product_repo = ProductRepository(self.db)
        self.order_repo = OrderRepository(self.db)
        self.expense_repo = ExpenseRepository(self.db)

        self.product_service = ProductService(self.product_repo, self.cat_repo)
        self.order_service = OrderService(self.order_repo, self.product_repo)
        self.balance_service = BalanceService(self.expense_repo, self.order_repo)
        self.report_service = ReportService(self.product_service, self.order_service)

        self.product_service.add_product(Product(
            name="Agua", sku="AGU-001", price=200, stock=100, reorder_level=10
        ))

    def tearDown(self):
        try:
            os.remove(self._db_path)
        except OSError:
            pass

    def test_add_expense(self):
        expense = Expense(description="Luz", category="Servicios",
                          amount=5000, expense_date="2025-01-15")
        eid = self.balance_service.add_expense(expense)
        self.assertIsNotNone(eid)

    def test_calculate_balance(self):
        self.balance_service.add_expense(Expense(
            description="Luz", category="Servicios", amount=5000, expense_date="2025-01-15"))
        result = self.balance_service.calculate_balance("2025-01-01", "2025-12-31")
        self.assertIn("total_income", result)
        self.assertIn("total_expenses", result)
        self.assertIn("result", result)
        self.assertEqual(result["total_expenses"], 5000)

    def test_inventory_report(self):
        result = self.report_service.inventory_report()
        self.assertEqual(len(result["items"]), 1)
        self.assertEqual(result["items"][0]["name"], "Agua")
        self.assertEqual(result["total_value"], 20000)

    def test_low_stock_report(self):
        result = self.report_service.low_stock_report()
        self.assertEqual(result["count"], 0)

    def test_delete_expense(self):
        self.balance_service.add_expense(Expense(
            description="Luz", category="Servicios", amount=5000, expense_date="2025-01-15"))
        self.balance_service.delete_expense(1)
        result = self.balance_service.calculate_balance("2025-01-01", "2025-12-31")
        self.assertEqual(result["total_expenses"], 0)


if __name__ == "__main__":
    unittest.main()
