from typing import List, Optional

from database.db_manager import DatabaseManager
from models.order import Order, OrderItem


def _row_to_order(row) -> Optional[Order]:
    if row is None:
        return None
    return Order(
        id=row["id"],
        order_number=row["order_number"],
        customer_name=row["customer_name"] or "",
        order_date=row["order_date"] or "",
        status=row["status"],
        total_amount=row["total_amount"],
        notes=row["notes"] or "",
        created_at=row["created_at"] or "",
        items=[],
    )


def _row_to_order_item(row) -> OrderItem:
    return OrderItem(
        id=row["id"],
        order_id=row["order_id"],
        product_id=row["product_id"],
        quantity=row["quantity"],
        unit_price=row["unit_price"],
        line_total=row["line_total"],
        product_name=row["product_name"] or "",
    )


class OrderRepository:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def insert(self, order: Order) -> int:
        conn = self._db.connect()
        try:
            cursor = conn.execute(
                """INSERT INTO orders (order_number, customer_name, order_date, status,
                   total_amount, notes)
                   VALUES (?, ?, datetime('now','localtime'), ?, ?, ?)""",
                (order.order_number, order.customer_name or "",
                 order.status, order.total_amount, order.notes or ""),
            )
            order_id = cursor.lastrowid

            for item in order.items:
                conn.execute(
                    """INSERT INTO order_items (order_id, product_id, quantity,
                       unit_price, line_total, product_name)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (order_id, item.product_id, item.quantity,
                     item.unit_price, item.line_total, item.product_name or ""),
                )

            conn.commit()
            return order_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_by_id(self, order_id: int) -> Optional[Order]:
        conn = self._db.connect()
        try:
            row = conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
            if row is None:
                return None
            order = _row_to_order(row)
            order.items = self._get_items_for_order(conn, order_id)
            return order
        finally:
            conn.close()

    def get_all(self, status: Optional[str] = None) -> List[Order]:
        conn = self._db.connect()
        try:
            query = "SELECT * FROM orders"
            params = ()
            if status and status != "todos":
                query += " WHERE status = ?"
                params = (status,)
            query += " ORDER BY order_date DESC"
            rows = conn.execute(query, params).fetchall()
            orders = []
            for r in rows:
                order = _row_to_order(r)
                order.items = self._get_items_for_order(conn, r["id"])
                orders.append(order)
            return orders
        finally:
            conn.close()

    def get_by_date_range(self, start_date: str, end_date: str) -> List[Order]:
        conn = self._db.connect()
        try:
            rows = conn.execute(
                """SELECT * FROM orders
                   WHERE date(order_date) BETWEEN ? AND ? AND status = 'confirmed'
                   ORDER BY order_date DESC""",
                (start_date, end_date),
            ).fetchall()
            orders = []
            for r in rows:
                order = _row_to_order(r)
                order.items = self._get_items_for_order(conn, r["id"])
                orders.append(order)
            return orders
        finally:
            conn.close()

    def update_status(self, order_id: int, status: str):
        conn = self._db.connect()
        try:
            conn.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
            conn.commit()
        finally:
            conn.close()

    def count(self, status: Optional[str] = None) -> int:
        conn = self._db.connect()
        try:
            query = "SELECT COUNT(*) as cnt FROM orders"
            params = ()
            if status:
                query += " WHERE status = ?"
                params = (status,)
            row = conn.execute(query, params).fetchone()
            return row["cnt"]
        finally:
            conn.close()

    def count_by_status(self) -> dict:
        conn = self._db.connect()
        try:
            rows = conn.execute(
                "SELECT status, COUNT(*) as cnt FROM orders GROUP BY status"
            ).fetchall()
            return {r["status"]: r["cnt"] for r in rows}
        finally:
            conn.close()

    def _get_items_for_order(self, conn, order_id: int) -> List[OrderItem]:
        rows = conn.execute(
            "SELECT * FROM order_items WHERE order_id=? ORDER BY id",
            (order_id,),
        ).fetchall()
        return [_row_to_order_item(r) for r in rows]
