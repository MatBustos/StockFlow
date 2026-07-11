import csv
import os
from typing import List, Dict
from datetime import date

from services.product_service import ProductService
from services.order_service import OrderService
from models.product import Product


class ReportService:
    def __init__(self, product_service: ProductService, order_service: OrderService):
        self._product_service = product_service
        self._order_service = order_service

    def inventory_report(self) -> Dict:
        products = self._product_service.get_all_products()
        total_value = 0
        items = []
        for p in products:
            value = p.stock * p.price
            total_value += value
            if p.stock == 0:
                status = "SIN STOCK"
            elif p.stock <= p.reorder_level:
                status = "BAJO"
            else:
                status = "OK"
            items.append({
                "id": p.id, "name": p.name, "sku": p.sku,
                "price": p.price, "stock": p.stock, "value": value,
                "status": status, "category": p.category_name,
                "reorder_level": p.reorder_level,
            })
        return {"items": items, "total_value": total_value, "total_items": len(items)}

    def sales_report(self, start_date: str = None, end_date: str = None) -> Dict:
        if not start_date:
            start_date = "2000-01-01"
        if not end_date:
            end_date = date.today().isoformat()

        orders = self._order_service._order_repo.get_by_date_range(start_date, end_date)
        items = []
        for o in orders:
            items.append({
                "order_number": o.order_number,
                "customer": o.customer_name,
                "date": o.order_date,
                "total": o.total_amount,
                "status": o.status,
                "items_count": len(o.items),
            })
        return {"items": items, "total_sales": sum(o.total_amount for o in orders)}

    def low_stock_report(self) -> Dict:
        products = self._product_service.get_low_stock_products()
        items = []
        for p in products:
            items.append({
                "name": p.name, "sku": p.sku, "stock": p.stock,
                "reorder_level": p.reorder_level, "category": p.category_name,
                "price": p.price,
            })
        return {"items": items, "count": len(items)}

    def product_sales_report(self, start_date: str = None, end_date: str = None) -> Dict:
        if not start_date:
            start_date = "2000-01-01"
        if not end_date:
            end_date = date.today().isoformat()

        orders = self._order_service._order_repo.get_by_date_range(start_date, end_date)
        sales_by_product: Dict[str, dict] = {}

        for o in orders:
            for item in o.items:
                key = item.product_name
                if key not in sales_by_product:
                    sales_by_product[key] = {"product": key, "quantity": 0, "revenue": 0.0}
                sales_by_product[key]["quantity"] += item.quantity
                sales_by_product[key]["revenue"] += item.line_total

        items = sorted(sales_by_product.values(), key=lambda x: x["revenue"], reverse=True)
        return {"items": items, "total_revenue": sum(i["revenue"] for i in items)}

    def export_csv(self, data: List[Dict], filename: str, headers: List[str] = None):
        if not data:
            return
        if not headers:
            headers = list(data[0].keys())
        with open(filename, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(data)
