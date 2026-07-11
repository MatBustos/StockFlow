import flet as ft
from datetime import date
from utils.formatters import format_currency, format_date
from gui.flet_widgets import COLORS, DataTable, show_snack, error_dialog
from gui.flet_widgets import BUTTON_SUCCESS, BUTTON_SECONDARY, SUBTLE_SHADOW, BUTTON_EXCEL


class ReportsView(ft.Column):
    def __init__(self, app=None, page=None):
        self.app = app
        self._page = page

        self._type = ft.Dropdown(
            value="Ventas",
            options=[ft.dropdown.Option(t) for t in
                     ["Ventas", "Stock Bajo", "Ventas por Producto"]],
            width=200, dense=True,
            bgcolor=COLORS["bg"], color=COLORS["text"],
            border_color=COLORS["border"],
            border_radius=10,
            text_size=13,
        )
        self._start = ft.TextField(value="2000-01-01", width=120, dense=True,
                                    bgcolor=COLORS["bg"], color=COLORS["text"],
                                    border_color=COLORS["border"],
                                    border_radius=10,
                                    text_size=13)
        self._end = ft.TextField(value=date.today().isoformat(), width=120, dense=True,
                                  bgcolor=COLORS["bg"], color=COLORS["text"],
                                  border_color=COLORS["border"],
                                  border_radius=10,
                                  text_size=13)
        self._date_row = ft.Row(
            [ft.Text("Desde:", size=13, color=COLORS["text_secondary"]), self._start,
             ft.Text("Hasta:", size=13, color=COLORS["text_secondary"]), self._end],
            spacing=8, visible=False)
        self._summary = ft.Text("", size=14, weight=ft.FontWeight.BOLD,
                                color=COLORS["success"])
        self._table_area = ft.Container(expand=True)
        self._current_data = []
        self._current_headers = []

        super().__init__(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.ASSESSMENT, size=28, color=COLORS["primary"]),
                    ft.Text("Informes", size=24, weight=ft.FontWeight.BOLD,
                            color=COLORS["text"]),
                    ft.Container(expand=True),
                    ft.ElevatedButton("Exportar Excel", icon=ft.Icons.FILE_DOWNLOAD,
                        on_click=lambda e: self._export(),
                        style=BUTTON_EXCEL),
                ]),
                ft.Container(
                    content=ft.Row([
                        ft.Text("Tipo:", size=13, color=COLORS["text_secondary"]),
                        self._type,
                        ft.ElevatedButton("Generar", on_click=lambda e: self._gen(),
                                          style=BUTTON_SUCCESS),
                    ], spacing=10),
                    bgcolor=COLORS["surface"],
                    border_radius=12,
                    padding=ft.Padding(16, 12, 16, 12),
                    shadow=SUBTLE_SHADOW,
                ),
                self._date_row,
                ft.Container(
                    content=self._summary,
                    bgcolor=COLORS["surface"],
                    border_radius=12,
                    padding=ft.Padding(16, 12, 16, 12),
                    shadow=SUBTLE_SHADOW,
                ),
                self._table_area,
            ],
            spacing=14, expand=True,
        )
        self._gen()

    def _gen(self):
        t = self._type.value
        self._date_row.visible = t in ("Ventas", "Ventas por Producto")
        svc = self.app.report_service

        if t == "Ventas":
            r = svc.sales_report(self._start.value, self._end.value)
            self._summary.value = f"Ventas Totales: {format_currency(r['total_sales'])}"
            d = [{"order": i["order_number"],
                  "date": format_date(i["date"]),
                  "total": format_currency(i["total"]),
                  "items": str(i["items_count"])} for i in r["items"]]
            self._current_headers = ["order", "date", "total", "items"]
            self._current_data = d
            self._show(["Nro Pedido", "Fecha", "Total", "Items"],
                       ["order", "date", "total", "items"], d)
        elif t == "Stock Bajo":
            r = svc.low_stock_report()
            self._summary.value = f"Stock Bajo: {r['count']} productos"
            d = r["items"]
            self._current_headers = ["name", "sku", "category", "stock",
                                     "reorder_level", "price"]
            self._current_data = d if d else []
            self._show(["Producto", "SKU", "Categoria", "Stock", "Repo.", "Precio"],
                       ["name", "sku", "category", "stock", "reorder_level", "price"],
                       [{**x, "price": format_currency(x["price"])} for x in d])
        elif t == "Ventas por Producto":
            r = svc.product_sales_report(self._start.value, self._end.value)
            self._summary.value = f"Ingresos: {format_currency(r['total_revenue'])}"
            d = [{"product": i["product"], "qty": str(i["quantity"]),
                  "revenue": format_currency(i["revenue"])} for i in r["items"]]
            self._current_headers = ["product", "qty", "revenue"]
            self._current_data = d
            self._show(["Producto", "Unidades", "Ingresos"],
                       ["product", "qty", "revenue"], d)

    def _show(self, cols, keys, data, tags=None):
        dt = DataTable(
            columns=[{"key": k, "label": c} for c, k in zip(cols, keys)])
        dt.set_data(data, tags)
        self._table_area.content = dt
        self._page.update()

    def _export(self):
        if not self._current_data:
            error_dialog(self._page, "Error", "Genere un informe primero"); return
        import tkinter as tk
        from tkinter import filedialog
        from datetime import datetime
        t = self._type.value.lower().replace(" ", "_")
        ts = datetime.now().strftime("%Y%m%d_%H%M")
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.asksaveasfilename(
            title="Exportar Excel", defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"Informe_{t}_{ts}.xlsx",
        )
        root.destroy()
        if path:
            from utils.excel_exporter import ExcelExporter
            lines = [self._summary.value]
            if self._type.value in ("Ventas", "Ventas por Producto"):
                lines.append(f"Periodo: {self._start.value} al {self._end.value}")
            ExcelExporter.export_report(path, self._type.value,
                                         self._current_headers, self._current_data,
                                         lines)
            show_snack(self._page, f"Exportado: {path}")
