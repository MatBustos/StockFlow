from typing import List, Optional

from database.db_manager import DatabaseManager
from models.product import Product


def _row_to_product(row) -> Product:
    if row is None:
        return None
    return Product(
        id=row["id"],
        name=row["name"],
        sku=row["sku"],
        description=row["description"] or "",
        price=row["price"],
        stock=row["stock"],
        category_id=row["category_id"],
        reorder_level=row["reorder_level"],
        is_active=bool(row["is_active"]),
        created_at=row["created_at"] or "",
        updated_at=row["updated_at"] or "",
        category_name=row["category_name"] if "category_name" in row.keys() else "",
    )


class ProductRepository:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def get_by_id(self, product_id: int) -> Optional[Product]:
        conn = self._db.connect()
        try:
            row = conn.execute(
                """SELECT p.*, c.name as category_name FROM products p
                   LEFT JOIN categories c ON p.category_id = c.id
                   WHERE p.id = ?""",
                (product_id,),
            ).fetchone()
            return _row_to_product(row)
        finally:
            conn.close()

    def get_by_sku(self, sku: str) -> Optional[Product]:
        conn = self._db.connect()
        try:
            row = conn.execute(
                """SELECT p.*, c.name as category_name FROM products p
                   LEFT JOIN categories c ON p.category_id = c.id
                   WHERE p.sku = ?""",
                (sku,),
            ).fetchone()
            return _row_to_product(row)
        finally:
            conn.close()

    def get_all(self, active_only: bool = True) -> List[Product]:
        conn = self._db.connect()
        try:
            query = """SELECT p.*, c.name as category_name FROM products p
                       LEFT JOIN categories c ON p.category_id = c.id"""
            if active_only:
                query += " WHERE p.is_active = 1"
            query += " ORDER BY p.name"
            rows = conn.execute(query).fetchall()
            return [_row_to_product(r) for r in rows]
        finally:
            conn.close()

    def search(self, query: str) -> List[Product]:
        conn = self._db.connect()
        try:
            search_term = f"%{query}%"
            rows = conn.execute(
                """SELECT p.*, c.name as category_name FROM products p
                   LEFT JOIN categories c ON p.category_id = c.id
                   WHERE p.is_active = 1 AND (
                       p.name LIKE ? OR p.sku LIKE ? OR p.description LIKE ? OR
                       CAST(p.id AS TEXT) = ? OR c.name LIKE ?
                   )
                   ORDER BY p.name""",
                (search_term, search_term, search_term, query, search_term),
            ).fetchall()
            return [_row_to_product(r) for r in rows]
        finally:
            conn.close()

    def get_low_stock(self, threshold: int = 5) -> List[Product]:
        conn = self._db.connect()
        try:
            rows = conn.execute(
                """SELECT p.*, c.name as category_name FROM products p
                   LEFT JOIN categories c ON p.category_id = c.id
                   WHERE p.is_active = 1 AND p.stock <= p.reorder_level
                   ORDER BY p.stock ASC""",
            ).fetchall()
            return [_row_to_product(r) for r in rows]
        finally:
            conn.close()

    def get_by_category(self, category_id: int) -> List[Product]:
        conn = self._db.connect()
        try:
            rows = conn.execute(
                """SELECT p.*, c.name as category_name FROM products p
                   LEFT JOIN categories c ON p.category_id = c.id
                   WHERE p.is_active = 1 AND p.category_id = ?
                   ORDER BY p.name""",
                (category_id,),
            ).fetchall()
            return [_row_to_product(r) for r in rows]
        finally:
            conn.close()

    def insert(self, product: Product) -> int:
        conn = self._db.connect()
        try:
            cursor = conn.execute(
                """INSERT INTO products (name, sku, description, price, stock,
                   category_id, reorder_level)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (product.name, product.sku, product.description or "",
                 product.price, product.stock, product.category_id,
                 product.reorder_level),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def update(self, product: Product):
        conn = self._db.connect()
        try:
            conn.execute(
                """UPDATE products SET name=?, sku=?, description=?, price=?,
                   stock=?, category_id=?, reorder_level=?, is_active=?,
                   updated_at=datetime('now','localtime')
                   WHERE id=?""",
                (product.name, product.sku, product.description,
                 product.price, product.stock, product.category_id,
                 product.reorder_level, int(product.is_active), product.id),
            )
            conn.commit()
        finally:
            conn.close()

    def update_stock(self, product_id: int, new_stock: int):
        conn = self._db.connect()
        try:
            conn.execute(
                "UPDATE products SET stock=?, updated_at=datetime('now','localtime') WHERE id=?",
                (new_stock, product_id),
            )
            conn.commit()
        finally:
            conn.close()

    def deduct_stock(self, product_id: int, quantity: int) -> bool:
        conn = self._db.connect()
        try:
            cursor = conn.execute(
                "UPDATE products SET stock = stock - ?, updated_at = datetime('now','localtime') WHERE id = ? AND stock >= ?",
                (quantity, product_id, quantity),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def delete(self, product_id: int):
        conn = self._db.connect()
        try:
            conn.execute(
                "UPDATE products SET is_active=0, updated_at=datetime('now','localtime') WHERE id=?",
                (product_id,),
            )
            conn.commit()
        finally:
            conn.close()

    def count(self, active_only: bool = True) -> int:
        conn = self._db.connect()
        try:
            query = "SELECT COUNT(*) as cnt FROM products"
            if active_only:
                query += " WHERE is_active = 1"
            row = conn.execute(query).fetchone()
            return row["cnt"]
        finally:
            conn.close()
