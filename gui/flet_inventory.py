import flet as ft
from utils.formatters import format_currency
from gui.flet_widgets import COLORS, DataTable, show_snack, error_dialog, SUBTLE_SHADOW
from gui.flet_widgets import BUTTON_PRIMARY, BUTTON_SUCCESS, BUTTON_DANGER, BUTTON_SECONDARY, BUTTON_WARNING, BUTTON_GHOST, BUTTON_EXCEL
import threading


class InventoryView(ft.Column):
    def __init__(self, app=None, page=None):
        self.app = app
        self._page = page
        self._filter = "Todos"
        self._reorder_map = {}
        self._debounce_timer = None

        self._dt = DataTable(columns=[
            {"key": "id", "label": "ID"},
            {"key": "name", "label": "Producto"},
            {"key": "sku", "label": "SKU"},
            {"key": "category", "label": "Categoria"},
            {"key": "stock", "label": "Stock"},
            {"key": "price", "label": "Precio"},
            {"key": "reorder", "label": "Nro Repos."},
            {"key": "value", "label": "Valor Total"},
            {"key": "status", "label": "Estado"},
        ], on_select=self._on_select_row)

        self._col_stock = 4
        self._col_value = 7
        self._col_status = 8

        self._stock_lbl = ft.Text("-", size=20, weight=ft.FontWeight.BOLD,
                                   color=COLORS["text"])
        self._set_qty = ft.TextField(value="", width=74, dense=True,
                                      bgcolor=COLORS["bg"], color=COLORS["text"],
                                      border_color=COLORS["border"],
                                      border_radius=8,
                                      text_size=13,
                                      keyboard_type=ft.KeyboardType.NUMBER)
        self._sel_id = None

        def _adj_btn(label, delta, style):
            return ft.ElevatedButton(label,
                on_click=lambda e: self._adjust(delta),
                style=style,
                height=32)

        filter_dd = ft.Dropdown(
            value="Todos",
            options=[ft.dropdown.Option(f) for f in
                     ["Todos", "Stock Bajo", "Sin Stock", "Stock OK"]],
            width=140, dense=True,
            bgcolor=COLORS["bg"], color=COLORS["text"],
            border_color=COLORS["border"],
            border_radius=10,
            text_size=13,
        )
        self._filter_dd = filter_dd

        super().__init__(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.WAREHOUSE, size=28, color=COLORS["primary"]),
                    ft.Text("Control de Inventario", size=24,
                            weight=ft.FontWeight.BOLD, color=COLORS["text"]),
                    ft.Container(expand=True),
                    ft.Text("Filtro:", size=13, color=COLORS["text_secondary"]),
                    filter_dd,
                    ft.ElevatedButton("Filtrar",
                        on_click=lambda e: self._load(),
                        style=BUTTON_PRIMARY,
                        height=34),
                    ft.ElevatedButton("Exportar Excel",
                        on_click=lambda e: self._export_csv(),
                        style=BUTTON_EXCEL,
                        height=34),
                ]),
                ft.Container(content=self._dt, expand=True),
                ft.Container(
                    content=ft.Row([
                        ft.Text("Producto seleccionado:", size=13,
                                color=COLORS["text_secondary"]),
                        self._stock_lbl,
                        _adj_btn("+1", 1, BUTTON_SUCCESS),
                        _adj_btn("-1", -1, BUTTON_DANGER),
                        ft.Text("|", size=13, color=COLORS["border"]),
                        _adj_btn("+10", 10, BUTTON_PRIMARY),
                        _adj_btn("-10", -10, BUTTON_WARNING),
                        ft.Text("|", size=13, color=COLORS["border"]),
                        ft.Text("Fijar:", size=13, color=COLORS["text_secondary"]),
                        self._set_qty,
                        ft.ElevatedButton("Aplicar",
                            on_click=lambda e: self._set_stock(),
                            style=BUTTON_SECONDARY,
                            height=32),
                    ], spacing=10, wrap=True),
                    bgcolor=COLORS["surface"], border_radius=12,
                    padding=ft.Padding(20, 14, 20, 14),
                    shadow=SUBTLE_SHADOW,
                ),
            ],
            spacing=14, expand=True,
        )
        self._load()

    def _on_select_row(self, row):
        self._sel_id = int(row["id"]) if row else None
        self._stock_lbl.value = row.get("stock", "-") if row else "-"
        self._page.update()

    def _load(self, filter_val=None):
        self._filter = filter_val if filter_val is not None else self._filter_dd.value
        products = self.app.product_service.get_all_products()
        self._reorder_map = {str(p.id): p.reorder_level for p in products}
        tag_map = {"SIN STOCK": COLORS["danger"], "BAJO": COLORS["warning"],
                   "OK": COLORS["success"]}
        data = []
        for p in products:
            v = p.stock * p.price
            if p.stock == 0:
                st = "SIN STOCK"
            elif p.stock <= p.reorder_level:
                st = "BAJO"
            else:
                st = "OK"
            if self._filter == "Stock Bajo" and st != "BAJO":
                continue
            if self._filter == "Sin Stock" and st != "SIN STOCK":
                continue
            if self._filter == "Stock OK" and st != "OK":
                continue
            data.append({"id": str(p.id), "name": p.name, "sku": p.sku,
                         "category": p.category_name or "",
                         "stock": str(p.stock),
                         "price": format_currency(p.price),
                         "reorder": str(p.reorder_level),
                         "value": format_currency(v),
                         "status": st})
        self._dt.set_data(data, tag_map)
        self._page.update()

    def _update_single_row(self, pid, new_stock, price, reorder_level):
        v = new_stock * price
        if new_stock == 0:
            st = "SIN STOCK"
        elif new_stock <= reorder_level:
            st = "BAJO"
        else:
            st = "OK"
        st_color = {"SIN STOCK": COLORS["danger"], "BAJO": COLORS["warning"], "OK": COLORS["success"]}.get(st)

        vals = {"stock": str(new_stock), "value": format_currency(v), "status": st}
        data = self._dt._rows_data
        dt_rows = self._dt._dt.rows
        orig = self._dt._original_data
        cs, cv, cst = self._col_stock, self._col_value, self._col_status

        for i, row in enumerate(data):
            if row.get("id") == pid:
                for k, val in vals.items():
                    row[k] = val
                dt_rows[i].cells[cs].content.value = vals["stock"]
                dt_rows[i].cells[cv].content.value = vals["value"]
                dt_rows[i].cells[cst].content.value = vals["status"]
                dt_rows[i].cells[cst].content.color = st_color
                self._stock_lbl.value = str(new_stock)
                break
        for row in orig:
            if row.get("id") == pid:
                for k, val in vals.items():
                    row[k] = val
                break
        self.update()

    def _export_csv(self):
        import tkinter as tk
        from tkinter import filedialog
        from datetime import datetime

        products = self.app.product_service.get_all_products()
        if not products:
            error_dialog(self._page, "Error", "No hay datos para exportar")
            return

        ts = datetime.now().strftime("%Y%m%d_%H%M")
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.asksaveasfilename(
            title="Exportar Inventario Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"Inventario_{ts}.xlsx",
        )
        root.destroy()

        if not path:
            return

        headers = ["ID", "Producto", "SKU", "Categoria", "Stock", "Precio",
                    "Nro Repos.", "Valor Total", "Estado"]
        rows = []
        for p in products:
            stock = int(p.stock) if p.stock is not None else 0
            price = float(p.price) if p.price is not None else 0.0
            reorder = int(p.reorder_level) if p.reorder_level is not None else 5
            cat = str(p.category_name) if p.category_name else ""
            v = stock * price
            if stock == 0:
                st = "SIN STOCK"
            elif stock <= reorder:
                st = "BAJO"
            else:
                st = "OK"
            rows.append([int(p.id), str(p.name), str(p.sku), cat,
                         stock, price, reorder, v, st])
        from utils.excel_exporter import ExcelExporter
        ExcelExporter.export_inventory(path, headers, rows)
        show_snack(self._page, f"Exportado: {path}")

    def _schedule_sync(self, pid, stock):
        if self._debounce_timer:
            self._debounce_timer.cancel()
        self._debounce_timer = threading.Timer(0.3, self._sync_to_db, args=[pid, stock])
        self._debounce_timer.start()

    def flush_sync(self):
        if self._debounce_timer:
            self._debounce_timer.cancel()
            self._debounce_timer = None

    def _sync_to_db(self, pid, stock):
        try:
            self.app.product_service.update_stock(int(pid), stock)
        except Exception:
            pass

    def _adjust(self, delta):
        if not self._sel_id:
            error_dialog(self._page, "Error", "Seleccione un producto")
            return
        pid = str(self._sel_id)
        cur = int(self._stock_lbl.value) if self._stock_lbl.value not in (None, "-") else 0
        new_stock = cur + delta
        if new_stock < 0:
            error_dialog(self._page, "Error", "El stock no puede ser negativo")
            return
        row_data = next((r for r in self._dt._rows_data if r.get("id") == pid), None)
        if not row_data:
            return
        price_str = row_data.get("price", "$0")
        price = float(price_str.replace("$", "").replace(",", ""))
        reorder = self._reorder_map.get(pid, 5)
        self._update_single_row(pid, new_stock, price, reorder)
        self._schedule_sync(pid, new_stock)
        show_snack(self._page, "Stock ajustado")

    def _set_stock(self):
        if not self._sel_id:
            error_dialog(self._page, "Error", "Seleccione un producto")
            return
        try:
            v = int(self._set_qty.value)
            if v < 0:
                raise ValueError
        except ValueError:
            error_dialog(self._page, "Error", "Valor invalido")
            return
        pid = str(self._sel_id)
        row_data = next((r for r in self._dt._rows_data if r.get("id") == pid), None)
        if not row_data:
            return
        price_str = row_data.get("price", "$0")
        price = float(price_str.replace("$", "").replace(",", ""))
        reorder = self._reorder_map.get(pid, 5)
        self._update_single_row(pid, v, price, reorder)
        self._schedule_sync(pid, v)
        show_snack(self._page, "Stock actualizado")
