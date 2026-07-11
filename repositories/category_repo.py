from typing import List, Optional

from database.db_manager import DatabaseManager
from models.category import Category


def _row_to_category(row) -> Category:
    if row is None:
        return None
    return Category(
        id=row["id"],
        name=row["name"],
        description=row["description"] or "",
    )


class CategoryRepository:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def get_all(self) -> List[Category]:
        conn = self._db.connect()
        try:
            rows = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
            return [_row_to_category(r) for r in rows]
        finally:
            conn.close()

    def get_by_id(self, cat_id: int) -> Optional[Category]:
        conn = self._db.connect()
        try:
            row = conn.execute("SELECT * FROM categories WHERE id=?", (cat_id,)).fetchone()
            return _row_to_category(row)
        finally:
            conn.close()

    def get_by_name(self, name: str) -> Optional[Category]:
        conn = self._db.connect()
        try:
            row = conn.execute("SELECT * FROM categories WHERE name=?", (name,)).fetchone()
            return _row_to_category(row)
        finally:
            conn.close()

    def insert(self, category: Category) -> int:
        conn = self._db.connect()
        try:
            cursor = conn.execute(
                "INSERT INTO categories (name, description) VALUES (?, ?)",
                (category.name, category.description or ""),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def update(self, category: Category):
        conn = self._db.connect()
        try:
            conn.execute(
                "UPDATE categories SET name=?, description=? WHERE id=?",
                (category.name, category.description or "", category.id),
            )
            conn.commit()
        finally:
            conn.close()

    def delete(self, cat_id: int):
        conn = self._db.connect()
        try:
            conn.execute("UPDATE products SET category_id=NULL WHERE category_id=?", (cat_id,))
            conn.execute("DELETE FROM categories WHERE id=?", (cat_id,))
            conn.commit()
        finally:
            conn.close()

    def get_for_combo(self) -> list:
        return [{"id": c.id, "name": c.name} for c in self.get_all()]
