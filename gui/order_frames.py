import customtkinter as ctk
from tkinter import messagebox
from typing import List, Optional
from datetime import datetime

from models.order import Order, OrderItem
from models.product import Product
from utils.validators import ValidationError
from services.order_service import InsufficientStockError
from gui.widgets.data_table import DataTable
from gui.widgets.form_fields import ValidatedEntry, ValidatedCombo
from utils.constants import COLORS, FONTS
from utils.formatters import format_currency, format_date, format_date_short


class OrderCreationFrame(ctk.CTkFrame):
    def __init__(self, parent, app=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.app = app
        self._cart_items: List[dict] = []
        self._order_counter = self._get_last_counter() + 1

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            header, text="Nuevo Pedido", font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        self._build_order_info()
        self._build_product_selector()
        self._build_cart_table()
        self._build_actions()

    def _get_last_counter(self) -> int:
        orders = self.app.order_service.get_all_orders()
        if not orders:
            return 0
        max_n = 0
        for o in orders:
            try:
                parts = o.order_number.split("-")
                if len(parts) >= 3:
                    n = int(parts[-1])
                    if n > max_n:
                        max_n = n
            except (ValueError, IndexError):
                pass
        return max_n

    def _format_preview_number(self) -> str:
        now = datetime.now()
        return f"Ped-{now.strftime('%d/%m/%Y %H:%M')} - Nro #{self._order_counter:04d}"

    def _build_order_info(self):
        frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=10)

        self._order_number_label = ctk.CTkLabel(
            inner, text=self._format_preview_number(),
            font=("Segoe UI", 16, "bold"),
            text_color=COLORS["accent_green"],
        )
        self._order_number_label.pack(side="left", padx=(0, 20))

        ctk.CTkLabel(
            inner, text="Notas:", font=("Segoe UI", 13, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(side="left", padx=(0, 8))

        self._notes_var = ctk.StringVar()
        self._notes_entry = ctk.CTkEntry(
            inner, textvariable=self._notes_var,
            placeholder_text="Opcional (ej: delivery, para llevar...)",
            width=350, height=34, font=("Segoe UI", 13),
        )
        self._notes_entry.pack(side="left")

    def _build_product_selector(self):
        frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=10)

        self._product_var = ctk.StringVar()
        self._products_data: List[Product] = []
        self._product_names: List[str] = []

        ctk.CTkLabel(
            inner, text="Producto:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 8))

        self._product_combo = ctk.CTkOptionMenu(
            inner, values=[], variable=self._product_var,
            width=350, height=34, font=("Segoe UI", 12),
            fg_color=COLORS["accent_blue"], button_color=COLORS["accent_blue"],
            text_color="#ffffff",
        )
        self._product_combo.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            inner, text="Cant:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 5))

        self._qty_var = ctk.StringVar(value="1")
        self._qty_entry = ctk.CTkEntry(
            inner, textvariable=self._qty_var, width=60, height=34,
            font=("Segoe UI", 13),
        )
        self._qty_entry.pack(side="left", padx=(0, 10))

        self._add_btn = ctk.CTkButton(
            inner, text="Agregar", command=self._add_to_cart,
            width=90, height=34, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["accent_green"], hover_color="#27ae60",
            text_color="#ffffff",
        )
        self._add_btn.pack(side="left")

        self._load_products()

    def _load_products(self):
        self._products_data = self.app.product_service.get_all_products()
        self._product_names = [f"{p.name} (stock: {p.stock})" for p in self._products_data if p.stock > 0]
        if self._product_names:
            self._product_combo.configure(values=self._product_names)
            self._product_var.set(self._product_names[0])

    def _add_to_cart(self):
        sel_name = self._product_var.get()
        if not sel_name:
            messagebox.showwarning("Seleccionar", "Seleccione un producto.", parent=self)
            return

        product = None
        for p in self._products_data:
            if f"{p.name} (stock: {p.stock})" == sel_name:
                product = p
                break

        if not product:
            return

        try:
            qty = int(self._qty_var.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validacion", "Cantidad invalida.", parent=self)
            return

        if qty > product.stock:
            messagebox.showwarning("Stock", f"Stock insuficiente. Disponible: {product.stock}", parent=self)
            return

        for item in self._cart_items:
            if item["product_id"] == product.id:
                new_qty = item["quantity"] + qty
                if new_qty > product.stock:
                    messagebox.showwarning("Stock", f"Stock insuficiente. Disponible: {product.stock}", parent=self)
                    return
                item["quantity"] = new_qty
                item["line_total"] = new_qty * product.price
                self._render_cart()
                return

        self._cart_items.append({
            "product_id": product.id,
            "product_name": product.name,
            "unit_price": product.price,
            "quantity": qty,
            "line_total": qty * product.price,
            "stock": product.stock,
        })
        self._render_cart()

    def _build_cart_table(self):
        columns = [
            {"key": "product_name", "label": "Producto", "width": 340},
            {"key": "unit_price", "label": "Precio Unit.", "width": 110, "anchor": "e"},
            {"key": "quantity", "label": "Cant.", "width": 70, "anchor": "e"},
            {"key": "line_total", "label": "Subtotal", "width": 120, "anchor": "e"},
        ]
        self._cart_table = DataTable(self, columns=columns, height=10)
        self._cart_table.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 10))

    def _render_cart(self):
        data = []
        for i, item in enumerate(self._cart_items):
            data.append({
                "idx": i,
                "product_name": item["product_name"],
                "unit_price": format_currency(item["unit_price"]),
                "quantity": item["quantity"],
                "line_total": format_currency(item["line_total"]),
            })
        self._cart_table.set_data(data)

        total = sum(item["line_total"] for item in self._cart_items)
        if hasattr(self, "_total_label"):
            self._total_label.configure(text=f"Total: {format_currency(total)}")
        else:
            self._total_label = ctk.CTkLabel(
                self, text=f"Total: {format_currency(total)}",
                font=("Segoe UI", 18, "bold"),
                text_color=COLORS["accent_green"],
            )
            self._total_label.grid(row=5, column=0, sticky="e", padx=20, pady=(0, 5))

    def _build_actions(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 20))

        remove_btn = ctk.CTkButton(
            frame, text="Quitar Item", command=self._remove_item,
            width=120, height=38, font=("Segoe UI", 12),
            fg_color=COLORS["accent_red"], hover_color="#c0392b",
            text_color="#ffffff",
        )
        remove_btn.pack(side="left")

        clear_btn = ctk.CTkButton(
            frame, text="Limpiar Todo", command=self._clear_cart,
            width=120, height=38, font=("Segoe UI", 12),
            fg_color=COLORS["text_muted"], hover_color="#95a5a6",
            text_color="#ffffff",
        )
        clear_btn.pack(side="left", padx=10)

        confirm_btn = ctk.CTkButton(
            frame, text="Confirmar Venta", command=self._confirm_order,
            width=160, height=38, font=("Segoe UI", 13, "bold"),
            fg_color=COLORS["accent_green"], hover_color="#27ae60",
            text_color="#ffffff",
        )
        confirm_btn.pack(side="right")

    def _remove_item(self):
        sel = self._cart_table.get_selected()
        if sel is None:
            messagebox.showwarning("Seleccionar", "Seleccione un item para quitar.", parent=self)
            return
        idx = sel.get("idx", -1)
        if 0 <= idx < len(self._cart_items):
            self._cart_items.pop(idx)
            self._render_cart()

    def _clear_cart(self):
        if self._cart_items:
            self._cart_items.clear()
            self._render_cart()

    def _confirm_order(self):
        if not self._cart_items:
            messagebox.showwarning("Validacion", "Agregue al menos un producto.", parent=self)
            return

        items = []
        for item in self._cart_items:
            items.append(OrderItem(
                product_id=item["product_id"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                line_total=item["line_total"],
                product_name=item["product_name"],
            ))

        order = Order(
            customer_name="Mostrador",
            status="confirmed",
            notes=self._notes_var.get().strip(),
            items=items,
        )

        try:
            self.app.order_service.create_order(order)
            self._cart_items.clear()
            self._render_cart()
            self._notes_var.set("")
            self._order_counter += 1
            self._order_number_label.configure(text=self._format_preview_number())
            self._load_products()
            messagebox.showinfo(
                "Venta Confirmada",
                f"Pedido {order.order_number}\nTotal: {format_currency(order.total_amount)}",
                parent=self,
            )
        except InsufficientStockError as e:
            messagebox.showerror("Stock Insuficiente", str(e), parent=self)
        except ValidationError as e:
            messagebox.showerror("Error", str(e), parent=self)


class OrderHistoryFrame(ctk.CTkFrame):
    def __init__(self, parent, app=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            header, text="Historial de Pedidos", font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        filter_frame = ctk.CTkFrame(header, fg_color="transparent")
        filter_frame.pack(side="right")

        ctk.CTkLabel(
            filter_frame, text="Estado:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 8))

        self._status_filter = ctk.StringVar(value="todos")
        self._status_combo = ctk.CTkOptionMenu(
            filter_frame, values=["todos", "pending", "confirmed", "cancelled"],
            variable=self._status_filter, command=self._on_filter_change,
            width=130, height=34,
            fg_color=COLORS["accent_blue"], button_color=COLORS["accent_blue"],
            text_color="#ffffff",
        )
        self._status_combo.pack(side="left")

        columns = [
            {"key": "id", "label": "ID", "width": 50, "anchor": "e"},
            {"key": "order_number", "label": "Nro Pedido", "width": 240},
            {"key": "order_date", "label": "Fecha", "width": 140},
            {"key": "status", "label": "Estado", "width": 90},
            {"key": "total_amount", "label": "Total", "width": 110, "anchor": "e"},
            {"key": "items_count", "label": "Items", "width": 60, "anchor": "e"},
            {"key": "notes", "label": "Notas", "width": 150},
        ]

        self._table = DataTable(self, columns=columns, height=14, on_row_select=self._on_select)
        self._table.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))

        self._detail_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        self._detail_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        self._build_detail_panel()

        self._load_orders()

    def _build_detail_panel(self):
        self._detail_label = ctk.CTkLabel(
            self._detail_frame, text="Seleccione un pedido para ver sus items",
            font=("Segoe UI", 12), text_color=COLORS["text_secondary"],
        )
        self._detail_label.pack(padx=15, pady=10, anchor="w")

        self._items_frame = ctk.CTkFrame(self._detail_frame, fg_color="transparent")
        self._items_frame.pack(fill="x", padx=15, pady=(0, 10))

    def _on_select(self, row):
        if not row:
            return

        self._detail_label.configure(text="")
        order = self.app.order_service.get_order(row["id"])
        if not order:
            return

        for w in self._items_frame.winfo_children():
            w.destroy()

        header_text = f"Items del pedido {order.order_number}"
        ctk.CTkLabel(
            self._items_frame, text=header_text,
            font=("Segoe UI", 12, "bold"),
            text_color=COLORS["accent_green"],
        ).pack(anchor="w", pady=(5, 10))

        for item in order.items:
            line = ctk.CTkFrame(self._items_frame, fg_color="transparent", height=28)
            line.pack(fill="x", pady=1)
            line.pack_propagate(False)

            ctk.CTkLabel(
                line, text=item.product_name, font=("Segoe UI", 11),
                text_color=COLORS["text_primary"],
            ).pack(side="left", padx=(10, 20))

            ctk.CTkLabel(
                line, text=f"x{item.quantity}",
                font=("Segoe UI", 11), text_color=COLORS["text_secondary"],
            ).pack(side="left", padx=(0, 20))

            ctk.CTkLabel(
                line, text=format_currency(item.line_total),
                font=("Segoe UI", 11, "bold"), text_color=COLORS["accent_green"],
            ).pack(side="right", padx=(0, 10))

        if order.notes:
            ctk.CTkLabel(
                self._items_frame, text=f"Notas: {order.notes}",
                font=("Segoe UI", 11), text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=(10, 0))

        btn_frame = ctk.CTkFrame(self._items_frame, fg_color="transparent")
        btn_frame.pack(anchor="w", pady=(10, 5))

        if order.status == "pending":
            confirm_btn = ctk.CTkButton(
                btn_frame, text="Confirmar", command=lambda o=order: self._confirm(o),
                width=100, height=30, font=("Segoe UI", 11, "bold"),
                fg_color=COLORS["accent_green"], hover_color="#27ae60",
                text_color="#ffffff",
            )
            confirm_btn.pack(side="left", padx=(0, 10))

            cancel_btn = ctk.CTkButton(
                btn_frame, text="Cancelar", command=lambda o=order: self._cancel(o),
                width=100, height=30, font=("Segoe UI", 11),
                fg_color=COLORS["accent_red"], hover_color="#c0392b",
                text_color="#ffffff",
            )
            cancel_btn.pack(side="left")

    def _load_orders(self):
        status = self._status_filter.get()
        if status == "todos":
            status = None
        orders = self.app.order_service.get_all_orders(status=status)

        data = []
        status_display = {"pending": "Pendiente", "confirmed": "Confirmado", "cancelled": "Cancelado"}
        for o in orders:
            data.append({
                "id": o.id,
                "order_number": o.order_number,
                "order_date": format_date(o.order_date),
                "status": status_display.get(o.status, o.status),
                "total_amount": format_currency(o.total_amount),
                "items_count": len(o.items),
                "notes": (o.notes or "")[:30],
            })
        self._table.set_data(data)

    def _on_filter_change(self, value):
        self._load_orders()

    def _confirm(self, order: Order):
        try:
            self.app.order_service.confirm_order(order.id)
            self._load_orders()
            self._detail_label.configure(text="Pedido confirmado.")
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)

    def _cancel(self, order: Order):
        if not messagebox.askyesno("Confirmar", "Cancelar este pedido?", parent=self):
            return
        try:
            self.app.order_service.cancel_order(order.id)
            self._load_orders()
            self._detail_label.configure(text="Pedido cancelado.")
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)
