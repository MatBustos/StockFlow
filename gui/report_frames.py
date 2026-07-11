import customtkinter as ctk
from tkinter import filedialog, messagebox
from datetime import date

from gui.widgets.data_table import DataTable
from utils.constants import COLORS, FONTS
from utils.formatters import format_currency, format_date


class ReportFrame(ctk.CTkFrame):
    def __init__(self, parent, app=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            header, text="Informes", font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        self._report_type = ctk.StringVar(value="Inventario")
        report_types = ["Inventario", "Ventas", "Stock Bajo", "Ventas por Producto"]
        self._type_combo = ctk.CTkOptionMenu(
            header, values=report_types, variable=self._report_type,
            command=self._on_type_change,
            width=180, height=34,
            fg_color=COLORS["accent_blue"], button_color=COLORS["accent_blue"],
            text_color="#ffffff",
        )
        self._type_combo.pack(side="right", padx=(0, 10))

        self._date_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        self._date_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        self._build_date_filters()

        self._summary_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._summary_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 5))

        self._build_table()
        self._on_type_change("Inventario")

    def _build_date_filters(self):
        inner = ctk.CTkFrame(self._date_frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(
            inner, text="Desde:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 5))

        self._start_var = ctk.StringVar(value="2000-01-01")
        self._start_entry = ctk.CTkEntry(
            inner, textvariable=self._start_var, width=110, height=32,
            font=("Segoe UI", 12), placeholder_text="YYYY-MM-DD",
        )
        self._start_entry.pack(side="left", padx=(0, 15))

        ctk.CTkLabel(
            inner, text="Hasta:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 5))

        self._end_var = ctk.StringVar(value=date.today().isoformat())
        self._end_entry = ctk.CTkEntry(
            inner, textvariable=self._end_var, width=110, height=32,
            font=("Segoe UI", 12), placeholder_text="YYYY-MM-DD",
        )
        self._end_entry.pack(side="left", padx=(0, 15))

        generate_btn = ctk.CTkButton(
            inner, text="Generar", command=self._generate_report,
            width=100, height=32, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["accent_green"], hover_color="#27ae60",
            text_color="#ffffff",
        )
        generate_btn.pack(side="left", padx=(0, 15))

        export_btn = ctk.CTkButton(
            inner, text="Exportar Excel", command=self._export_csv,
            width=120, height=32, font=("Segoe UI", 12),
            fg_color=COLORS["accent_blue"], hover_color="#0a2a4a",
            text_color="#ffffff",
        )
        export_btn.pack(side="left")

    def _build_table(self):
        self._table_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._table_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self._table_frame.grid_columnconfigure(0, weight=1)
        self._table_frame.grid_rowconfigure(0, weight=1)

    def _on_type_change(self, value):
        show_dates = value in ("Ventas", "Ventas por Producto")
        if show_dates:
            self._date_frame.grid()
        else:
            self._date_frame.grid_remove()
        self._generate_report()

    def _generate_report(self):
        for w in self._summary_frame.winfo_children():
            w.destroy()
        for w in self._table_frame.winfo_children():
            w.destroy()

        report_type = self._report_type.get()

        if report_type == "Inventario":
            self._show_inventory_report()
        elif report_type == "Ventas":
            self._show_sales_report()
        elif report_type == "Stock Bajo":
            self._show_low_stock_report()
        elif report_type == "Ventas por Producto":
            self._show_product_sales_report()

    def _show_inventory_report(self):
        result = self.app.report_service.inventory_report()

        ctk.CTkLabel(
            self._summary_frame, text=f"Items: {result['total_items']} | Valor Total: {format_currency(result['total_value'])}",
            font=("Segoe UI", 13, "bold"), text_color=COLORS["accent_green"],
        ).pack(anchor="w", pady=5)

        columns = [
            {"key": "name", "label": "Producto", "width": 200},
            {"key": "sku", "label": "SKU", "width": 100},
            {"key": "category", "label": "Categoria", "width": 120},
            {"key": "stock", "label": "Stock", "width": 80, "anchor": "e"},
            {"key": "price", "label": "Precio", "width": 90, "anchor": "e"},
            {"key": "value", "label": "Valor Total", "width": 110, "anchor": "e"},
            {"key": "status", "label": "Estado", "width": 90},
        ]
        data = []
        for item in result["items"]:
            data.append({
                "name": item["name"], "sku": item["sku"],
                "category": item["category"], "stock": item["stock"],
                "price": format_currency(item["price"]),
                "value": format_currency(item["value"]),
                "status": item["status"],
            })

        self._current_data = data
        self._current_headers = ["name", "sku", "category", "stock", "price", "value", "status"]

        table = DataTable(self._table_frame, columns=columns, height=16)
        table.grid(row=0, column=0, sticky="nsew")

        tag_map = {"SIN STOCK": "#e74c3c", "BAJO": "#f39c12", "OK": "#2ecc71"}
        table.set_data_with_tags(data, "status", tag_map)

    def _show_sales_report(self):
        result = self.app.report_service.sales_report(
            self._start_var.get(), self._end_var.get()
        )

        ctk.CTkLabel(
            self._summary_frame, text=f"Ventas Totales: {format_currency(result['total_sales'])}",
            font=("Segoe UI", 13, "bold"), text_color=COLORS["accent_green"],
        ).pack(anchor="w", pady=5)

        columns = [
            {"key": "order_number", "label": "Nro Pedido", "width": 170},
            {"key": "customer", "label": "Cliente", "width": 150},
            {"key": "date", "label": "Fecha", "width": 140},
            {"key": "total", "label": "Total", "width": 100, "anchor": "e"},
            {"key": "items_count", "label": "Items", "width": 60, "anchor": "e"},
            {"key": "status", "label": "Estado", "width": 90},
        ]
        data = []
        for item in result["items"]:
            data.append({
                "order_number": item["order_number"],
                "customer": item["customer"],
                "date": format_date(item["date"]),
                "total": format_currency(item["total"]),
                "items_count": item["items_count"],
                "status": item["status"],
            })

        self._current_data = data
        self._current_headers = ["order_number", "customer", "date", "total", "items_count", "status"]

        table = DataTable(self._table_frame, columns=columns, height=16)
        table.grid(row=0, column=0, sticky="nsew")
        table.set_data(data)

    def _show_low_stock_report(self):
        result = self.app.report_service.low_stock_report()

        ctk.CTkLabel(
            self._summary_frame, text=f"Productos con Stock Bajo: {result['count']}",
            font=("Segoe UI", 13, "bold"), text_color=COLORS["accent_red"],
        ).pack(anchor="w", pady=5)

        columns = [
            {"key": "name", "label": "Producto", "width": 200},
            {"key": "sku", "label": "SKU", "width": 100},
            {"key": "category", "label": "Categoria", "width": 120},
            {"key": "stock", "label": "Stock", "width": 80, "anchor": "e"},
            {"key": "reorder_level", "label": "Repo.", "width": 70, "anchor": "e"},
            {"key": "price", "label": "Precio", "width": 90, "anchor": "e"},
        ]
        data = result["items"]

        self._current_data = data
        self._current_headers = ["name", "sku", "category", "stock", "reorder_level", "price"]

        table = DataTable(self._table_frame, columns=columns, height=16)
        table.grid(row=0, column=0, sticky="nsew")
        table.set_data(data)

    def _show_product_sales_report(self):
        result = self.app.report_service.product_sales_report(
            self._start_var.get(), self._end_var.get()
        )

        ctk.CTkLabel(
            self._summary_frame, text=f"Ingresos Totales: {format_currency(result['total_revenue'])}",
            font=("Segoe UI", 13, "bold"), text_color=COLORS["accent_green"],
        ).pack(anchor="w", pady=5)

        columns = [
            {"key": "product", "label": "Producto", "width": 300},
            {"key": "quantity", "label": "Unidades", "width": 110, "anchor": "e"},
            {"key": "revenue", "label": "Ingresos", "width": 130, "anchor": "e"},
        ]
        data = []
        for item in result["items"]:
            data.append({
                "product": item["product"],
                "quantity": item["quantity"],
                "revenue": format_currency(item["revenue"]),
            })

        self._current_data = data
        self._current_headers = ["product", "quantity", "revenue"]

        table = DataTable(self._table_frame, columns=columns, height=16)
        table.grid(row=0, column=0, sticky="nsew")
        table.set_data(data)

    def _export_csv(self):
        if not hasattr(self, "_current_data") or not self._current_data:
            messagebox.showwarning("Sin datos", "Genere un informe primero.", parent=self)
            return

        filename = filedialog.asksaveasfilename(
            title="Exportar Informe Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"Informe_{self._report_type.get().lower().replace(' ', '_')}.xlsx",
        )
        if not filename:
            return

        report_title = self._report_type.get()
        data = self._current_data
        headers = self._current_headers

        summary_lines = None
        for w in self._summary_frame.winfo_children():
            summary_lines = [w.cget("text")]

        from utils.excel_exporter import ExcelExporter
        ExcelExporter.export_report(filename, report_title, headers, data, summary_lines)
        messagebox.showinfo("Exportado", f"Informe exportado a:\n{filename}", parent=self)
