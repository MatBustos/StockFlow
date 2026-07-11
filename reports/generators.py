import csv
import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def export_to_csv(headers: List[str], rows: List[tuple], filepath: str) -> None:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)

    logger.info(f"Informe exportado a {filepath}")


def export_inventory_csv(data: Dict[str, Any], filepath: str) -> None:
    headers = ["SKU", "Nombre", "Stock", "Nivel Reposición", "Precio Unitario", "Valor", "Estado"]
    rows = [
        (r["sku"], r["name"], r["stock"], r["reorder_level"],
         f"${r['unit_price']:.2f}", f"${r['value']:.2f}", r["status"])
        for r in data["rows"]
    ]
    export_to_csv(headers, rows, filepath)


def export_sales_csv(orders, filepath: str) -> None:
    from utils.formatters import format_currency, format_date
    headers = ["Número Pedido", "Cliente", "Fecha", "Total", "Estado"]
    rows = [
        (o.order_number, o.customer_name, format_date(o.order_date),
         format_currency(o.total_amount), o.status)
        for o in orders
    ]
    export_to_csv(headers, rows, filepath)
