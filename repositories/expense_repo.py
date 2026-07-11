from typing import List, Optional

from database.db_manager import DatabaseManager
from models.expense import Expense


def _row_to_expense(row) -> Expense:
    if row is None:
        return None
    return Expense(
        id=row["id"],
        description=row["description"],
        category=row["category"],
        amount=row["amount"],
        expense_date=row["expense_date"] or "",
        notes=row["notes"] or "",
        created_at=row["created_at"] or "",
    )


class ExpenseRepository:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def insert(self, expense: Expense) -> int:
        conn = self._db.connect()
        try:
            cursor = conn.execute(
                """INSERT INTO expenses (description, category, amount, expense_date, notes)
                   VALUES (?, ?, ?, ?, ?)""",
                (expense.description, expense.category, expense.amount,
                 expense.expense_date, expense.notes or ""),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def get_by_id(self, expense_id: int) -> Optional[Expense]:
        conn = self._db.connect()
        try:
            row = conn.execute("SELECT * FROM expenses WHERE id=?", (expense_id,)).fetchone()
            return _row_to_expense(row)
        finally:
            conn.close()

    def get_by_date_range(self, start_date: str, end_date: str) -> List[Expense]:
        conn = self._db.connect()
        try:
            rows = conn.execute(
                """SELECT * FROM expenses
                   WHERE date(expense_date) BETWEEN ? AND ?
                   ORDER BY expense_date DESC""",
                (start_date, end_date),
            ).fetchall()
            return [_row_to_expense(r) for r in rows]
        finally:
            conn.close()

    def get_all(self) -> List[Expense]:
        conn = self._db.connect()
        try:
            rows = conn.execute("SELECT * FROM expenses ORDER BY expense_date DESC").fetchall()
            return [_row_to_expense(r) for r in rows]
        finally:
            conn.close()

    def delete(self, expense_id: int):
        conn = self._db.connect()
        try:
            conn.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
            conn.commit()
        finally:
            conn.close()

    def get_categories(self) -> List[str]:
        conn = self._db.connect()
        try:
            rows = conn.execute("SELECT DISTINCT category FROM expenses ORDER BY category").fetchall()
            return [r["category"] for r in rows]
        finally:
            conn.close()
