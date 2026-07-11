import customtkinter as ctk
from datetime import datetime
from gui.widgets.data_table import DataTable
from utils.constants import COLORS, FONTS
from utils.formatters import format_currency, format_date


class MainDashboard(ctk.CTkScrollableFrame):
    def __init__(self, parent, app=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.app = app

        self.grid_columnconfigure(0, weight=1)

        self._build_welcome()
        self._build_cards_row()
        self._build_low_stock_section()
        self._build_recent_orders_section()

        self.refresh()

    def _build_welcome(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="ew", padx=30, pady=(20, 10))

        ctk.CTkLabel(
            frame, text="Bienvenido a StockFlow",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        now = datetime.now()
        days = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
        months = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
                   "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
        date_str = f"{days[now.weekday()]}, {now.day} de {months[now.month - 1]} de {now.year}"

        ctk.CTkLabel(
            frame, text=date_str,
            font=("Segoe UI", 13),
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(5, 0))

    def _build_cards_row(self):
        self._cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._cards_frame.grid(row=1, column=0, sticky="ew", padx=30, pady=(10, 10))
        self._cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="card")

    def _build_low_stock_section(self):
        self._low_stock_label = ctk.CTkLabel(
            self, text="", font=FONTS["subheading"],
            text_color=COLORS["text_primary"],
        )
        self._low_stock_label.grid(row=2, column=0, sticky="w", padx=30, pady=(10, 5))

        low_cols = [
            {"key": "name", "label": "Producto", "width": 200},
            {"key": "sku", "label": "SKU", "width": 100},
            {"key": "stock", "label": "Stock", "width": 70, "anchor": "e"},
            {"key": "reorder_level", "label": "Repo.", "width": 70, "anchor": "e"},
            {"key": "category", "label": "Categoria", "width": 130},
            {"key": "price", "label": "Precio", "width": 90, "anchor": "e"},
        ]
        self._low_stock_table = DataTable(self, columns=low_cols, height=5)
        self._low_stock_table.grid(row=3, column=0, sticky="ew", padx=30, pady=(0, 10))

    def _build_recent_orders_section(self):
        ctk.CTkLabel(
            self, text="Ultimos Pedidos", font=FONTS["subheading"],
            text_color=COLORS["text_primary"],
        ).grid(row=4, column=0, sticky="w", padx=30, pady=(10, 5))

        order_cols = [
            {"key": "order_number", "label": "Pedido", "width": 200},
            {"key": "customer_name", "label": "Cliente", "width": 130},
            {"key": "order_date", "label": "Fecha", "width": 150},
            {"key": "total_amount", "label": "Total", "width": 100, "anchor": "e"},
            {"key": "items_count", "label": "Items", "width": 70, "anchor": "e"},
            {"key": "status", "label": "Estado", "width": 100},
        ]
        self._orders_table = DataTable(self, columns=order_cols, height=6)
        self._orders_table.grid(row=5, column=0, sticky="ew", padx=30, pady=(0, 20))

    def refresh(self):
        if not self.app:
            return

        try:
            products = self.app.product_service.get_all_products()
            product_count = len(products)
            low_stock_products = [p for p in products if p.stock <= p.reorder_level]
            low_stock_count = len(low_stock_products)

            orders = self.app.order_service.get_all_orders()
            total_orders = len(orders)
            confirmed_orders = [o for o in orders if o.status == "confirmed"]
            total_income = sum(o.total_amount for o in confirmed_orders)

            pending_orders = [o for o in orders if o.status == "pending"]
            pending_count = len(pending_orders)

            self._rebuild_cards(product_count, total_orders, total_income, low_stock_count, pending_count)

            if low_stock_products:
                self._low_stock_label.configure(
                    text=f"Productos con Stock Bajo ({low_stock_count})",
                    text_color=COLORS["accent_red"],
                )
                data = []
                for p in low_stock_products:
                    data.append({
                        "name": p.name, "sku": p.sku, "stock": p.stock,
                        "reorder_level": p.reorder_level, "category": p.category_name,
                        "price": format_currency(p.price),
                    })
                self._low_stock_table.set_data(data)
            else:
                self._low_stock_label.configure(
                    text="Stock Bajo: Sin alertas - todos los productos tienen stock suficiente",
                    text_color=COLORS["accent_green"],
                )
                self._low_stock_table.clear()

            recent_orders = sorted(orders, key=lambda o: o.order_date, reverse=True)[:10]
            status_map = {"pending": "Pendiente", "confirmed": "Confirmado", "cancelled": "Cancelado"}
            order_data = []
            for o in recent_orders:
                order_data.append({
                    "order_number": o.order_number,
                    "customer_name": o.customer_name or "Mostrador",
                    "order_date": format_date(o.order_date),
                    "total_amount": format_currency(o.total_amount),
                    "items_count": len(o.items),
                    "status": status_map.get(o.status, o.status),
                })
            self._orders_table.set_data(order_data)

        except Exception:
            pass

    def _rebuild_cards(self, product_count, total_orders, total_income, low_stock_count, pending_count):
        for w in self._cards_frame.winfo_children():
            w.destroy()

        card_configs = [
            ("Productos Activos", str(product_count), COLORS["accent_blue"],
             f"{product_count} productos en catalogo"),
            ("Pedidos Totales", str(total_orders), COLORS["accent_green"],
             f"{pending_count} pendientes de confirmacion"),
            ("Ingresos", format_currency(total_income), COLORS["accent_orange"],
             "Ventas confirmadas acumuladas"),
            ("Stock Bajo", str(low_stock_count), COLORS["accent_red"],
             "Productos bajo nivel de reposicion" if low_stock_count else "Todo en orden"),
        ]

        for i, (title, value, color, subtitle) in enumerate(card_configs):
            card = ctk.CTkFrame(self._cards_frame, fg_color=COLORS["bg_card"], corner_radius=12)
            card.grid(row=0, column=i, padx=8, pady=10, sticky="nsew")

            ctk.CTkLabel(
                card, text=title, font=FONTS["small"],
                text_color=COLORS["text_secondary"],
            ).pack(pady=(15, 5), padx=18, anchor="w")

            ctk.CTkLabel(
                card, text=value, font=("Segoe UI", 26, "bold"),
                text_color=color,
            ).pack(pady=(0, 2), padx=18, anchor="w")

            ctk.CTkLabel(
                card, text=subtitle, font=("Segoe UI", 10),
                text_color=COLORS["text_muted"],
            ).pack(pady=(0, 15), padx=18, anchor="w")
