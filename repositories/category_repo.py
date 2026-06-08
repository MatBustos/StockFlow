import sqlite3
import logging
from typing import List, Optional
from models.category import Category

logger = logging.getLogger(__name__)


def _row_to_category(row: sqlite3.Row) -> Category:
    return Category(
        id=row["id"],
        name=row["name"],
        description=row["description"],
    )


class CategoryRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def get_all(self) -> List[Category]:
        cursor = self._conn.execute("SELECT * FROM categories ORDER BY name")
        return [_row_to_category(row) for row in cursor.fetchall()]

    def get_by_id(self, category_id: int) -> Optional[Category]:
        cursor = self._conn.execute(
            "SELECT * FROM categories WHERE id = ?", (category_id,)
        )
        row = cursor.fetchone()
        return _row_to_category(row) if row else None

    def get_by_name(self, name: str) -> Optional[Category]:
        cursor = self._conn.execute(
            "SELECT * FROM categories WHERE name = ?", (name,)
        )
        row = cursor.fetchone()
        return _row_to_category(row) if row else None

    def insert(self, category: Category) -> int:
        cursor = self._conn.execute(
            "INSERT INTO categories (name, description) VALUES (?, ?)",
            (category.name, category.description),
        )
        self._conn.commit()
        return cursor.lastrowid

    def update(self, category: Category) -> None:
        self._conn.execute(
            "UPDATE categories SET name=?, description=? WHERE id=?",
            (category.name, category.description, category.id),
        )
        self._conn.commit()

    def delete(self, category_id: int) -> None:
        self._conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self._conn.commit()
