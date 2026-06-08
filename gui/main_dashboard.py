import tkinter as tk
from tkinter import ttk, messagebox
from gui.widgets.data_table import DataTable
from utils.constants import (
    COLOR_BG, COLOR_WHITE, COLOR_PRIMARY, COLOR_DANGER,
    COLOR_WARNING, COLOR_SUCCESS, FONT_FAMILY, FONT_SIZE_LARGE,
    FONT_SIZE_TITLE,
)
from utils.formatters import format_currency, format_date


class MainDashboard(ttk.Frame):
    def __init__(self, parent, product_service, order_service, report_service):
        super().__init__(parent)
        self.product_service = product_service
        self.order_service = order_service
        self.report_service = report_service

        self._build_header()
        self._build_stats()
        self._build_low_stock_section()
        self._build_recent_orders()

    def _build_header(self):
        header = ttk.Frame(self)
        header.pack(fill=tk.X, padx=20, pady=(20, 10))

        ttk.Label(header, text="Panel Principal", font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold")).pack(side=tk.LEFT)

        refresh_btn = ttk.Button(header, text="Actualizar", command=self.refresh)
        refresh_btn.pack(side=tk.RIGHT)

    def _build_stats(self):
        stats_frame = ttk.Frame(self)
        stats_frame.pack(fill=tk.X, padx=20, pady=10)

        self.product_count_var = tk.StringVar(value="0")
        self.order_count_var = tk.StringVar(value="0")
        self.low_stock_var = tk.StringVar(value="0")
        self.total_value_var = tk.StringVar(value="$0.00")

        cards = [
            ("Total Productos", self.product_count_var, COLOR_PRIMARY),
            ("Total Pedidos", self.order_count_var, COLOR_SUCCESS),
            ("Stock Bajo", self.low_stock_var, COLOR_DANGER),
            ("Valor Inventario", self.total_value_var, COLOR_WARNING),
        ]

        for i, (title, var, color) in enumerate(cards):
            card = ttk.LabelFrame(stats_frame, text=title, padding=10)
            card.grid(row=0, column=i, padx=5, sticky="ew")
            stats_frame.grid_columnconfigure(i, weight=1)

            lbl = ttk.Label(card, textvariable=var, font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
            lbl.pack()

    def _build_low_stock_section(self):
        frame = ttk.LabelFrame(self, text="Alertas de Stock Bajo", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(10, 5))

        columns = [
            ("sku", "SKU", 100),
            ("name", "Nombre", 200),
            ("stock", "Stock Actual", 100),
            ("reorder", "Nivel Reposición", 100),
        ]
        self.low_stock_table = DataTable(frame, columns)
        self.low_stock_table.pack(fill=tk.BOTH, expand=True)

    def _build_recent_orders(self):
        frame = ttk.LabelFrame(self, text="Pedidos Recientes", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(5, 20))

        columns = [
            ("order_num", "Pedido #", 180),
            ("customer", "Cliente", 150),
            ("date", "Fecha", 130),
            ("total", "Total", 100),
            ("status", "Estado", 80),
        ]
        self.recent_orders_table = DataTable(frame, columns)
        self.recent_orders_table.pack(fill=tk.BOTH, expand=True)

    def refresh(self):
        try:
            products = self.product_service.get_all_products()
            self.product_count_var.set(str(len(products)))

            orders = self.order_service.get_all_orders()
            self.order_count_var.set(str(len(orders)))

            low_stock = self.product_service.get_low_stock_products()
            self.low_stock_var.set(str(len(low_stock)))

            report = self.report_service.inventory_report()
            self.total_value_var.set(format_currency(report["total_value"]))

            low_rows = [
                (p.sku, p.name, p.stock_quantity, p.reorder_level)
                for p in low_stock
            ]
            self.low_stock_table.set_data(low_rows)

            recent = orders[:10]
            recent_rows = [
                (
                    o.order_number,
                    o.customer_name,
                    format_date(o.order_date) if o.order_date else "",
                    format_currency(o.total_amount),
                    o.status.upper(),
                )
                for o in recent
            ]
            self.recent_orders_table.set_data(recent_rows)

        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar el panel: {e}")
