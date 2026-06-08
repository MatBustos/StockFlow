import logging
from typing import List, Dict, Any
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository
from utils.formatters import format_currency

logger = logging.getLogger(__name__)


class ReportService:
    def __init__(
        self, product_repo: ProductRepository, order_repo: OrderRepository
    ):
        self._product_repo = product_repo
        self._order_repo = order_repo

    def inventory_report(self) -> Dict[str, Any]:
        products = self._product_repo.get_all()
        rows = []
        total_value = 0.0
        low_count = 0
        out_count = 0

        for p in products:
            value = p.stock_quantity * p.unit_price
            total_value += value
            is_low = p.stock_quantity <= p.reorder_level
            is_out = p.stock_quantity == 0
            if is_low:
                low_count += 1
            if is_out:
                out_count += 1
            rows.append(
                {
                    "id": p.id,
                    "sku": p.sku,
                    "name": p.name,
                    "stock": p.stock_quantity,
                    "reorder_level": p.reorder_level,
                    "unit_price": p.unit_price,
                    "status": "SIN STOCK" if is_out else ("BAJO" if is_low else "OK"),
                    "value": value,
                }
            )

        return {
            "rows": rows,
            "total_products": len(rows),
            "total_value": total_value,
            "low_stock_count": low_count,
            "out_of_stock_count": out_count,
        }

    def sales_report(self, start_date: str, end_date: str) -> Dict[str, Any]:
        orders = self._order_repo.get_by_date_range(start_date, end_date)
        confirmed = [o for o in orders if o.status == "confirmed"]
        total_revenue = sum(o.total_amount for o in confirmed)
        avg_order = total_revenue / len(confirmed) if confirmed else 0.0

        return {
            "period": f"{start_date} al {end_date}",
            "total_orders": len(confirmed),
            "total_revenue": total_revenue,
            "average_order_value": avg_order,
            "orders": confirmed,
        }

    def low_stock_report(self) -> List[Dict[str, Any]]:
        products = self._product_repo.get_low_stock()
        return [
            {
                "id": p.id,
                "sku": p.sku,
                "name": p.name,
                "stock": p.stock_quantity,
                "reorder_level": p.reorder_level,
                "deficit": p.reorder_level - p.stock_quantity,
            }
            for p in products
        ]

    def category_summary(self) -> List[Dict[str, Any]]:
        products = self._product_repo.get_all()
        summary = {}
        for p in products:
            cid = p.category_id or 0
            if cid not in summary:
                summary[cid] = {
                    "category_id": cid,
                    "product_count": 0,
                    "total_stock": 0,
                    "total_value": 0.0,
                }
            summary[cid]["product_count"] += 1
            summary[cid]["total_stock"] += p.stock_quantity
            summary[cid]["total_value"] += p.stock_quantity * p.unit_price

        return list(summary.values())
