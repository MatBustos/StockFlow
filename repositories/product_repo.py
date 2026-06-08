import sqlite3
import logging
from typing import List, Optional
from models.product import Product

logger = logging.getLogger(__name__)


def _row_to_product(row: sqlite3.Row) -> Product:
    return Product(
        id=row["id"],
        name=row["name"],
        sku=row["sku"],
        description=row["description"],
        unit_price=row["unit_price"],
        stock_quantity=row["stock_quantity"],
        reorder_level=row["reorder_level"],
        category_id=row["category_id"],
        is_active=bool(row["is_active"]),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


class ProductRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def get_by_id(self, product_id: int) -> Optional[Product]:
        cursor = self._conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        )
        row = cursor.fetchone()
        return _row_to_product(row) if row else None

    def get_by_sku(self, sku: str) -> Optional[Product]:
        cursor = self._conn.execute(
            "SELECT * FROM products WHERE sku = ?", (sku,)
        )
        row = cursor.fetchone()
        return _row_to_product(row) if row else None

    def get_all(self, active_only: bool = True) -> List[Product]:
        if active_only:
            cursor = self._conn.execute(
                "SELECT * FROM products WHERE is_active = 1 ORDER BY name"
            )
        else:
            cursor = self._conn.execute("SELECT * FROM products ORDER BY name")
        return [_row_to_product(row) for row in cursor.fetchall()]

    def search(self, query: str) -> List[Product]:
        pattern = f"%{query}%"
        cursor = self._conn.execute(
            "SELECT * FROM products WHERE is_active = 1 AND (name LIKE ? OR sku LIKE ?) ORDER BY name",
            (pattern, pattern),
        )
        return [_row_to_product(row) for row in cursor.fetchall()]

    def get_low_stock(self) -> List[Product]:
        cursor = self._conn.execute(
            "SELECT * FROM products WHERE is_active = 1 AND stock_quantity <= reorder_level ORDER BY stock_quantity ASC"
        )
        return [_row_to_product(row) for row in cursor.fetchall()]

    def get_by_category(self, category_id: int) -> List[Product]:
        cursor = self._conn.execute(
            "SELECT * FROM products WHERE is_active = 1 AND category_id = ? ORDER BY name",
            (category_id,),
        )
        return [_row_to_product(row) for row in cursor.fetchall()]

    def insert(self, product: Product) -> int:
        cursor = self._conn.execute(
            """INSERT INTO products (name, sku, description, unit_price, stock_quantity,
               reorder_level, category_id, is_active)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                product.name,
                product.sku,
                product.description,
                product.unit_price,
                product.stock_quantity,
                product.reorder_level,
                product.category_id,
                1 if product.is_active else 0,
            ),
        )
        self._conn.commit()
        return cursor.lastrowid

    def update(self, product: Product) -> None:
        self._conn.execute(
            """UPDATE products SET name=?, sku=?, description=?, unit_price=?,
               reorder_level=?, category_id=?, is_active=?, updated_at=datetime('now')
               WHERE id=?""",
            (
                product.name,
                product.sku,
                product.description,
                product.unit_price,
                product.reorder_level,
                product.category_id,
                1 if product.is_active else 0,
                product.id,
            ),
        )
        self._conn.commit()

    def update_stock(self, product_id: int, new_quantity: int) -> None:
        self._conn.execute(
            "UPDATE products SET stock_quantity=?, updated_at=datetime('now') WHERE id=?",
            (new_quantity, product_id),
        )
        self._conn.commit()

    def delete(self, product_id: int) -> None:
        self._conn.execute(
            "UPDATE products SET is_active=0, updated_at=datetime('now') WHERE id=?",
            (product_id,),
        )
        self._conn.commit()

    def count(self) -> int:
        cursor = self._conn.execute(
            "SELECT COUNT(*) FROM products WHERE is_active = 1"
        )
        return cursor.fetchone()[0]
