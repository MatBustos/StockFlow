import tkinter as tk
from tkinter import ttk, messagebox
from gui.widgets.data_table import DataTable
from gui.widgets.form_fields import ValidatedEntry
from utils.constants import FONT_FAMILY, FONT_SIZE_TITLE
from utils.formatters import format_currency
from services.product_service import ValidationError


class InventoryFrame(ttk.Frame):
    def __init__(self, parent, product_service):
        super().__init__(parent)
        self.product_service = product_service
        self._selected_product_id = None

        self._build_header()
        self._build_filter_bar()
        self._build_table()
        self._build_adjustment_panel()

    def _build_header(self):
        header = ttk.Frame(self)
        header.pack(fill=tk.X, padx=20, pady=(20, 10))
        ttk.Label(header, text="Gestión de Inventario", font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold")).pack(side=tk.LEFT)

        ttk.Button(header, text="Actualizar", command=self.refresh).pack(side=tk.RIGHT)

    def _build_filter_bar(self):
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, padx=20, pady=(0, 10))

        ttk.Label(bar, text="Filtrar:").pack(side=tk.LEFT, padx=(0, 5))
        self.filter_var = tk.StringVar(value="Todos")
        filter_combo = ttk.Combobox(
            bar, textvariable=self.filter_var,
            values=["Todos", "Stock Bajo", "Sin Stock", "OK"],
            state="readonly", width=15,
        )
        filter_combo.pack(side=tk.LEFT)
        filter_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())

    def _build_table(self):
        columns = [
            ("id", "ID", 50),
            ("sku", "SKU", 100),
            ("name", "Nombre", 200),
            ("stock", "Stock", 80),
            ("reorder", "Nivel Reposición", 100),
            ("price", "Precio Unitario", 100),
            ("value", "Valor Total", 100),
            ("status", "Estado", 100),
        ]
        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))

        self.table = DataTable(table_frame, columns, on_select=self._on_select)
        self.table.pack(fill=tk.BOTH, expand=True)

    def _build_adjustment_panel(self):
        panel = ttk.LabelFrame(self, text="Ajustar Stock", padding=10)
        panel.pack(fill=tk.X, padx=20, pady=(0, 20))

        inner = ttk.Frame(panel)
        inner.pack(fill=tk.X)

        self.selected_label = ttk.Label(inner, text="Sin producto seleccionado")
        self.selected_label.pack(side=tk.LEFT, padx=(0, 20))

        ttk.Label(inner, text="Nueva cantidad:").pack(side=tk.LEFT, padx=(0, 5))
        self.qty_var = tk.StringVar()
        ttk.Entry(inner, textvariable=self.qty_var, width=10).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(inner, text="Fijar Stock", command=self._on_set_stock).pack(side=tk.LEFT, padx=2)
        ttk.Button(inner, text="+10", command=lambda: self._on_adjust(10)).pack(side=tk.LEFT, padx=2)
        ttk.Button(inner, text="-10", command=lambda: self._on_adjust(-10)).pack(side=tk.LEFT, padx=2)

    def refresh(self):
        try:
            filter_val = self.filter_var.get()
            products = self.product_service.get_all_products()

            rows_with_tags = []
            for p in products:
                if p.stock_quantity == 0:
                    status, tag = "SIN STOCK", "out_stock"
                elif p.stock_quantity <= p.reorder_level:
                    status, tag = "BAJO", "low_stock"
                else:
                    status, tag = "OK", "ok_stock"

                if filter_val == "Stock Bajo" and status != "BAJO":
                    continue
                if filter_val == "Sin Stock" and status != "SIN STOCK":
                    continue
                if filter_val == "OK" and status != "OK":
                    continue

                value = p.stock_quantity * p.unit_price
                rows_with_tags.append((
                    (p.id, p.sku, p.name, p.stock_quantity, p.reorder_level,
                     format_currency(p.unit_price), format_currency(value), status),
                    tag,
                ))
            self.table.set_data_with_tags(rows_with_tags)
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar inventario: {e}")

    def _on_select(self, values):
        self._selected_product_id = int(values[0])
        self.selected_label.config(text=f"Seleccionado: {values[2]} (Stock: {values[3]})")

    def _on_set_stock(self):
        if not self._selected_product_id:
            messagebox.showwarning("Sin selección", "Seleccione un producto primero.")
            return
        qty_str = self.qty_var.get().strip()
        if not qty_str:
            messagebox.showwarning("Dato requerido", "Ingrese una cantidad.")
            return
        try:
            qty = int(qty_str)
            self.product_service.update_stock(self._selected_product_id, qty)
            self.refresh()
            self.qty_var.set("")
        except (ValidationError, ValueError) as e:
            messagebox.showwarning("Error", str(e))

    def _on_adjust(self, amount):
        if not self._selected_product_id:
            messagebox.showwarning("Sin selección", "Seleccione un producto primero.")
            return
        try:
            self.product_service.adjust_stock(self._selected_product_id, amount)
            self.refresh()
        except (ValidationError, ValueError) as e:
            messagebox.showwarning("Error", str(e))
