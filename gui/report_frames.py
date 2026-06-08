import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from gui.widgets.data_table import DataTable
from utils.constants import FONT_FAMILY, FONT_SIZE_TITLE
from utils.formatters import format_currency


class ReportFrame(ttk.Frame):
    def __init__(self, parent, report_service):
        super().__init__(parent)
        self.report_service = report_service
        self._current_rows = []
        self._current_headers = []

        self._build_header()
        self._build_report_selector()
        self._build_date_filter()
        self._build_table()
        self._build_export_bar()

    def _build_header(self):
        header = ttk.Frame(self)
        header.pack(fill=tk.X, padx=20, pady=(20, 10))
        ttk.Label(header, text="Informes", font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold")).pack(side=tk.LEFT)

    def _build_report_selector(self):
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, padx=20, pady=(0, 10))

        ttk.Label(bar, text="Tipo de Informe:").pack(side=tk.LEFT, padx=(0, 5))
        self.report_var = tk.StringVar(value="Inventario")
        combo = ttk.Combobox(bar, textvariable=self.report_var,
                             values=["Inventario", "Ventas", "Stock Bajo"],
                             state="readonly", width=15)
        combo.pack(side=tk.LEFT)
        combo.bind("<<ComboboxSelected>>", lambda e: self._on_report_change())

        ttk.Button(bar, text="Generar", command=self._generate).pack(side=tk.LEFT, padx=10)

    def _build_date_filter(self):
        self.date_frame = ttk.Frame(self)
        self.date_frame.pack(fill=tk.X, padx=20, pady=(0, 10))

        ttk.Label(self.date_frame, text="Fecha Inicio (DD/MM/AAAA):").pack(side=tk.LEFT, padx=(0, 5))
        self.start_var = tk.StringVar(value="2026-01-01")
        ttk.Entry(self.date_frame, textvariable=self.start_var, width=12).pack(side=tk.LEFT, padx=(0, 15))

        ttk.Label(self.date_frame, text="Fecha Fin:").pack(side=tk.LEFT, padx=(0, 5))
        self.end_var = tk.StringVar(value="2026-12-31")
        ttk.Entry(self.date_frame, textvariable=self.end_var, width=12).pack(side=tk.LEFT)

        self.date_frame.pack_forget()

    def _build_table(self):
        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))

        self.report_table = DataTable(table_frame, [])
        self.report_table.pack(fill=tk.BOTH, expand=True)

        self.summary_label = ttk.Label(self, text="", font=(FONT_FAMILY, 11))
        self.summary_label.pack(anchor=tk.W, padx=20, pady=(0, 5))

    def _build_export_bar(self):
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, padx=20, pady=(0, 20))
        ttk.Button(bar, text="Exportar a CSV", command=self._export_csv).pack(side=tk.RIGHT)

    def _on_report_change(self):
        report = self.report_var.get()
        if report == "Ventas":
            self.date_frame.pack(fill=tk.X, padx=20, pady=(0, 10), after=self.winfo_children()[1])
        else:
            self.date_frame.pack_forget()

    def _generate(self):
        report_type = self.report_var.get()
        try:
            if report_type == "Inventario":
                self._generate_inventory()
            elif report_type == "Ventas":
                self._generate_sales()
            elif report_type == "Stock Bajo":
                self._generate_low_stock()
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar informe: {e}")

    def _generate_inventory(self):
        data = self.report_service.inventory_report()
        headers = [("sku", "SKU", 100), ("name", "Nombre", 200), ("stock", "Stock", 80),
                   ("reorder", "Reposición", 80), ("price", "Precio Unit.", 90),
                   ("value", "Valor", 100), ("status", "Estado", 100)]
        self.report_table.columns = headers
        col_ids = [c[0] for c in headers]
        self.report_table.tree.config(columns=col_ids)
        for col_id, header, width in headers:
            self.report_table.tree.heading(col_id, text=header)
            self.report_table.tree.column(col_id, width=width, minwidth=50)

        rows = []
        self._current_rows = []
        for r in data["rows"]:
            row = (r["sku"], r["name"], r["stock"], r["reorder_level"],
                   format_currency(r["unit_price"]), format_currency(r["value"]), r["status"])
            rows.append(row)
            self._current_rows.append(row)

        self.report_table.set_data(rows)
        self._current_headers = ["SKU", "Nombre", "Stock", "Nivel Reposición", "Precio Unitario", "Valor", "Estado"]
        self.summary_label.config(
            text=f"Total Productos: {data['total_products']}  |  "
                 f"Valor Total: {format_currency(data['total_value'])}  |  "
                 f"Stock Bajo: {data['low_stock_count']}  |  "
                 f"Sin Stock: {data['out_of_stock_count']}"
        )

    def _generate_sales(self):
        start = self.start_var.get().strip()
        end = self.end_var.get().strip()
        if not start or not end:
            messagebox.showwarning("Fechas requeridas", "Ingrese fecha de inicio y fin.")
            return

        data = self.report_service.sales_report(start, end)
        headers = [("order_num", "Pedido #", 180), ("customer", "Cliente", 150),
                   ("date", "Fecha", 130), ("total", "Total", 100), ("status", "Estado", 80)]
        self.report_table.columns = headers
        col_ids = [c[0] for c in headers]
        self.report_table.tree.config(columns=col_ids)
        for col_id, header, width in headers:
            self.report_table.tree.heading(col_id, text=header)
            self.report_table.tree.column(col_id, width=width, minwidth=50)

        rows = []
        self._current_rows = []
        for o in data["orders"]:
            from utils.formatters import format_date
            row = (o.order_number, o.customer_name, format_date(o.order_date),
                   format_currency(o.total_amount), o.status.upper())
            rows.append(row)
            self._current_rows.append(row)

        self.report_table.set_data(rows)
        self._current_headers = ["Número Pedido", "Cliente", "Fecha", "Total", "Estado"]
        self.summary_label.config(
            text=f"Período: {data['period']}  |  "
                 f"Pedidos: {data['total_orders']}  |  "
                 f"Ingresos: {format_currency(data['total_revenue'])}  |  "
                 f"Promedio: {format_currency(data['average_order_value'])}"
        )

    def _generate_low_stock(self):
        data = self.report_service.low_stock_report()
        headers = [("sku", "SKU", 100), ("name", "Nombre", 200), ("stock", "Stock", 80),
                   ("reorder", "Nivel Reposición", 120), ("deficit", "Déficit", 80)]
        self.report_table.columns = headers
        col_ids = [c[0] for c in headers]
        self.report_table.tree.config(columns=col_ids)
        for col_id, header, width in headers:
            self.report_table.tree.heading(col_id, text=header)
            self.report_table.tree.column(col_id, width=width, minwidth=50)

        rows = []
        self._current_rows = []
        for r in data:
            row = (r["sku"], r["name"], r["stock"], r["reorder_level"], r["deficit"])
            rows.append(row)
            self._current_rows.append(row)

        self.report_table.set_data(rows)
        self._current_headers = ["SKU", "Nombre", "Stock Actual", "Nivel Reposición", "Déficit"]
        self.summary_label.config(text=f"Ítems con stock bajo: {len(data)}")

    def _export_csv(self):
        if not self._current_rows:
            messagebox.showinfo("Sin datos", "Genere un informe primero.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivos CSV", "*.csv")],
            title="Exportar Informe",
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(self._current_headers)
                for row in self._current_rows:
                    writer.writerow(row)
            messagebox.showinfo("Exportado", f"Informe exportado a:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {e}")
