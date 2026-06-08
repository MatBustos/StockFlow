import sqlite3
import logging
from typing import List, Optional
from models.order import Order, OrderItem
from utils.formatters import generate_order_number

logger = logging.getLogger(__name__)


def _row_to_order(row: sqlite3.Row) -> Order:
    return Order(
        id=row["id"],
        order_number=row["order_number"],
        customer_name=row["customer_name"],
        order_date=row["order_date"],
        status=row["status"],
        total_amount=row["total_amount"],
        notes=row["notes"],
        created_at=row["created_at"],
    )


def _row_to_order_item(row: sqlite3.Row) -> OrderItem:
    return OrderItem(
        id=row["id"],
        order_id=row["order_id"],
        product_id=row["product_id"],
        quantity=row["quantity"],
        unit_price=row["unit_price"],
        line_total=row["line_total"],
        product_name=row["product_name"] if "product_name" in row.keys() else "",
    )


class OrderRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def insert(self, order: Order) -> int:
        if not order.order_number:
            order.order_number = generate_order_number()

        cursor = self._conn.execute(
            """INSERT INTO orders (order_number, customer_name, status, total_amount, notes)
               VALUES (?, ?, ?, ?, ?)""",
            (
                order.order_number,
                order.customer_name,
                order.status,
                order.total_amount,
                order.notes,
            ),
        )
        order_id = cursor.lastrowid

        for item in order.items:
            self._conn.execute(
                """INSERT INTO order_items (order_id, product_id, quantity, unit_price, line_total)
                   VALUES (?, ?, ?, ?, ?)""",
                (order_id, item.product_id, item.quantity, item.unit_price, item.line_total),
            )

        self._conn.commit()
        return order_id

    def get_by_id(self, order_id: int) -> Optional[Order]:
        cursor = self._conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        row = cursor.fetchone()
        if not row:
            return None

        order = _row_to_order(row)
        order.items = self._get_items_for_order(order_id)
        return order

    def get_all(self, status: Optional[str] = None) -> List[Order]:
        if status:
            cursor = self._conn.execute(
                "SELECT * FROM orders WHERE status = ? ORDER BY created_at DESC",
                (status,),
            )
        else:
            cursor = self._conn.execute("SELECT * FROM orders ORDER BY created_at DESC")
        return [_row_to_order(row) for row in cursor.fetchall()]

    def get_by_date_range(self, start_date: str, end_date: str) -> List[Order]:
        cursor = self._conn.execute(
            "SELECT * FROM orders WHERE order_date BETWEEN ? AND ? ORDER BY order_date DESC",
            (start_date, end_date),
        )
        orders = []
        for row in cursor.fetchall():
            order = _row_to_order(row)
            order.items = self._get_items_for_order(order.id)
            orders.append(order)
        return orders

    def update_status(self, order_id: int, status: str) -> None:
        self._conn.execute(
            "UPDATE orders SET status = ? WHERE id = ?", (status, order_id)
        )
        self._conn.commit()

    def _get_items_for_order(self, order_id: int) -> List[OrderItem]:
        cursor = self._conn.execute(
            """SELECT oi.*, p.name as product_name
               FROM order_items oi
               JOIN products p ON oi.product_id = p.id
               WHERE oi.order_id = ?""",
            (order_id,),
        )
        return [_row_to_order_item(row) for row in cursor.fetchall()]

    def count(self) -> int:
        cursor = self._conn.execute("SELECT COUNT(*) FROM orders")
        return cursor.fetchone()[0]

    def count_by_status(self, status: str) -> int:
        cursor = self._conn.execute(
            "SELECT COUNT(*) FROM orders WHERE status = ?", (status,)
        )
        return cursor.fetchone()[0]
