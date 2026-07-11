import customtkinter as ctk
from tkinter import messagebox

from gui.widgets.data_table import DataTable
from gui.widgets.form_fields import ValidatedEntry
from utils.constants import COLORS, FONTS, DEFAULT_INVENTORY_FILTERS


class InventoryFrame(ctk.CTkFrame):
    def __init__(self, parent, app=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            header, text="Control de Inventario", font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        filter_frame = ctk.CTkFrame(header, fg_color="transparent")
        filter_frame.pack(side="right")

        ctk.CTkLabel(
            filter_frame, text="Filtro:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 8))

        self._filter_var = ctk.StringVar(value=DEFAULT_INVENTORY_FILTERS[0])
        self._filter_combo = ctk.CTkOptionMenu(
            filter_frame, values=DEFAULT_INVENTORY_FILTERS,
            variable=self._filter_var, command=self._on_filter_change,
            width=140, height=34,
            fg_color=COLORS["accent_blue"], button_color=COLORS["accent_blue"],
            text_color="#ffffff",
        )
        self._filter_combo.pack(side="left")

        columns = [
            {"key": "id", "label": "ID", "width": 50, "anchor": "e"},
            {"key": "name", "label": "Producto", "width": 200},
            {"key": "sku", "label": "SKU", "width": 100},
            {"key": "category", "label": "Categoria", "width": 120},
            {"key": "stock", "label": "Stock", "width": 80, "anchor": "e"},
            {"key": "price", "label": "Precio", "width": 90, "anchor": "e"},
            {"key": "value", "label": "Valor Total", "width": 110, "anchor": "e"},
            {"key": "status", "label": "Estado", "width": 90},
        ]

        self._table = DataTable(self, columns=columns, height=16, on_row_select=self._on_select)
        self._table.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))

        self._detail_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        self._detail_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))

        self._build_adjustment_panel()

        self._load_data()

    def _build_adjustment_panel(self):
        inner = ctk.CTkFrame(self._detail_frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(
            inner, text="Ajuste Rapido", font=FONTS["subheading"],
            text_color=COLORS["accent_green"],
        ).pack(side="left", padx=(0, 15))

        ctk.CTkLabel(
            inner, text="Stock actual:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 5))

        self._stock_label = ctk.CTkLabel(
            inner, text="-", font=("Segoe UI", 14, "bold"),
            text_color=COLORS["text_primary"],
        )
        self._stock_label.pack(side="left", padx=(0, 15))

        buttons = [
            ("+1", 1), ("-1", -1), ("+10", 10), ("-10", -10),
        ]
        for text, delta in buttons:
            color = COLORS["accent_green"] if delta > 0 else COLORS["accent_red"]
            btn = ctk.CTkButton(
                inner, text=text, command=lambda d=delta: self._adjust(d),
                width=50, height=30, font=("Segoe UI", 11, "bold"),
                fg_color=color, hover_color="#27ae60" if delta > 0 else "#c0392b",
                text_color="#ffffff",
            )
            btn.pack(side="left", padx=3)

        ctk.CTkLabel(
            inner, text="Fijar:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(15, 5))

        self._set_var = ctk.StringVar()
        self._set_entry = ctk.CTkEntry(
            inner, textvariable=self._set_var, width=70, height=30,
            font=("Segoe UI", 12),
        )
        self._set_entry.pack(side="left", padx=(0, 5))

        set_btn = ctk.CTkButton(
            inner, text="Fijar", command=self._set_stock,
            width=60, height=30, font=("Segoe UI", 11, "bold"),
            fg_color=COLORS["accent_blue"], hover_color="#0a2a4a",
            text_color="#ffffff",
        )
        set_btn.pack(side="left", padx=3)

    def _on_select(self, row):
        if row:
            self._stock_label.configure(text=str(row.get("stock", "-")))
            self._set_var.set(str(row.get("stock", "")))

    def _load_data(self, filter_type: str = "Todos"):
        products = self.app.product_service.get_all_products()

        data = []
        for p in products:
            value = p.stock * p.price
            if p.stock == 0:
                status = "SIN STOCK"
            elif p.stock <= p.reorder_level:
                status = "BAJO"
            else:
                status = "OK"

            if filter_type == "Stock Bajo" and status != "BAJO":
                continue
            if filter_type == "Sin Stock" and status != "SIN STOCK":
                continue
            if filter_type == "Stock OK" and status != "OK":
                continue

            data.append({
                "id": p.id, "name": p.name, "sku": p.sku,
                "category": p.category_name,
                "stock": p.stock, "price": f"${p.price:,.0f}",
                "value": f"${value:,.0f}",
                "status": status,
            })

        tag_map = {
            "SIN STOCK": "#e74c3c",
            "BAJO": "#f39c12",
            "OK": "#2ecc71",
        }
        self._table.set_data_with_tags(data, "status", tag_map)

    def _on_filter_change(self, value):
        self._load_data(value)

    def _adjust(self, delta: int):
        sel = self._table.get_selected()
        if not sel:
            messagebox.showwarning("Seleccionar", "Seleccione un producto.", parent=self)
            return
        try:
            self.app.product_service.adjust_stock(sel["id"], delta)
            self._load_data(self._filter_var.get())
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)

    def _set_stock(self):
        sel = self._table.get_selected()
        if not sel:
            messagebox.showwarning("Seleccionar", "Seleccione un producto.", parent=self)
            return
        try:
            new_val = int(self._set_var.get())
            if new_val < 0:
                raise ValueError("No puede ser negativo")
            self.app.product_service.update_stock(sel["id"], new_val)
            self._load_data(self._filter_var.get())
        except ValueError:
            messagebox.showerror("Error", "Ingrese un numero valido (entero >= 0).", parent=self)
