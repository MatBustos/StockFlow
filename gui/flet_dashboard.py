import flet as ft
from datetime import datetime
from utils.formatters import format_currency, format_date
from gui.flet_widgets import COLORS, CARD_SHADOW
import os

_ICON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures", "buho.png")


class DashboardView(ft.Column):
    def __init__(self, app=None, page=None):
        self.app = app
        self._page = page

        now = datetime.now()
        days = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
        months = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
                   "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
        date_str = f"{days[now.weekday()]}, {now.day} de {months[now.month - 1]} de {now.year}"

        self._cards = ft.Row([], spacing=16)
        self._low_title = ft.Text("", size=15, weight=ft.FontWeight.BOLD)
        self._low_list = ft.Column([], spacing=4)
        self._orders_list = ft.Column([], spacing=4)

        content = ft.Column([
            ft.Row([
                ft.Image(src=_ICON_PATH, width=32, height=32),
                ft.Text("Bienvenido a StockFlow", size=24, weight=ft.FontWeight.BOLD,
                        color=COLORS["text"]),
            ]),
            ft.Text(date_str, size=13, color=COLORS["text_secondary"]),
            ft.Divider(height=20, color="transparent"),
            self._cards,
            ft.Divider(height=24, color="transparent"),
            self._low_title,
            ft.Container(content=self._low_list, padding=ft.Padding(0, 10, 0, 0)),
            ft.Divider(height=20, color="transparent"),
            ft.Text("Ultimos Pedidos", size=16, weight=ft.FontWeight.BOLD,
                    color=COLORS["text"]),
            ft.Divider(height=10, color="transparent"),
            ft.Column([self._orders_list], spacing=4),
        ], scroll=ft.ScrollMode.AUTO, expand=True)

        super().__init__(controls=[content], expand=True)
        self.refresh()

    @staticmethod
    def _stat_card(title, value, sub, color, icon):
        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Text(title, size=12, color=COLORS["text_secondary"]),
                    ft.Icon(icon, size=20, color=color, opacity=0.6),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Text(str(value), size=28, weight=ft.FontWeight.BOLD,
                        color=color),
                ft.Text(sub, size=11, color=COLORS["text_secondary"]),
            ], spacing=10),
            bgcolor=COLORS["card"],
            border_radius=14,
            padding=ft.Padding(20, 18, 20, 18),
            expand=True,
            shadow=CARD_SHADOW,
            border=ft.Border(top=ft.BorderSide(3, color)),
            animate_opacity=400,
        )

    def refresh(self):
        if not self.app:
            return
        try:
            products = self.app.product_service.get_all_products()
            low = [p for p in products if p.stock <= p.reorder_level]
            orders = self.app.order_service.get_all_orders()
            confirmed = [o for o in orders if o.status == "confirmed"]
            pending = [o for o in orders if o.status == "pending"]

            self._cards.controls = [
                self._stat_card("Productos", len(products),
                                f"{len(products)} en catalogo",
                                COLORS["primary"], ft.Icons.INVENTORY_2),
                self._stat_card("Pedidos", len(orders),
                                f"{len(pending)} pendientes",
                                COLORS["success"], ft.Icons.SHOPPING_CART),
                self._stat_card("Ingresos", format_currency(sum(o.total_amount for o in confirmed)),
                                "Ventas acumuladas",
                                COLORS["warning"], ft.Icons.TRENDING_UP),
                self._stat_card("Stock Bajo", len(low),
                                "Requieren reposicion" if low else "Todo en orden",
                                COLORS["danger"] if low else COLORS["success"],
                                ft.Icons.WARNING_AMBER if low else ft.Icons.CHECK_CIRCLE),
            ]

            if low:
                self._low_title.value = f"Productos con Stock Bajo ({len(low)})"
                self._low_title.color = COLORS["danger"]
                items = []
                for p in low:
                    items.append(
                        ft.Container(
                            content=ft.Row([
                                ft.Container(width=4, height=32,
                                             bgcolor=COLORS["danger"],
                                             border_radius=2),
                                ft.Column([
                                    ft.Text(p.name, size=13, weight=ft.FontWeight.BOLD,
                                            color=COLORS["text"]),
                                    ft.Text(p.category_name or "", size=11,
                                            color=COLORS["text_secondary"]),
                                ], spacing=2),
                                ft.Container(expand=True),
                                ft.Container(
                                    content=ft.Text(f"Stock: {p.stock}", size=12,
                                                    color=COLORS["danger"],
                                                    weight=ft.FontWeight.BOLD),
                                    bgcolor="rgba(239,68,68,0.12)",
                                    border_radius=8,
                                    padding=ft.Padding(10, 4, 10, 4),
                                ),
                                ft.Text(f"Repo: {p.reorder_level}", size=12,
                                        color=COLORS["text_secondary"]),
                            ], spacing=12),
                            bgcolor=COLORS["surface"],
                            border_radius=10,
                            padding=ft.Padding(14, 10, 14, 10),
                            border=ft.Border(
                                left=ft.BorderSide(3, COLORS["danger"]),
                            ),
                        )
                    )
                self._low_list.controls = items
            else:
                self._low_title.value = "Stock Bajo: Sin alertas"
                self._low_title.color = COLORS["success"]
                self._low_list.controls = [
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.Icons.CHECK_CIRCLE, size=18,
                                    color=COLORS["success"]),
                            ft.Text("Todos los productos con stock suficiente",
                                    size=13, color=COLORS["text_secondary"]),
                        ], spacing=10),
                        bgcolor=COLORS["surface"],
                        border_radius=10,
                        padding=ft.Padding(16, 12, 16, 12),
                        border=ft.Border(left=ft.BorderSide(3, COLORS["success"])),
                    )
                ]

            smap = {"pending": "Pendiente", "confirmed": "Confirmado",
                    "cancelled": "Cancelado"}
            status_color = {"pending": COLORS["warning"],
                            "confirmed": COLORS["success"],
                            "cancelled": COLORS["text_secondary"]}
            items = []
            for o in sorted(orders, key=lambda x: x.order_date, reverse=True)[:10]:
                s = smap.get(o.status, o.status)
                items.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Text(o.order_number, size=13,
                                    weight=ft.FontWeight.BOLD,
                                    color=COLORS["text"]),
                            ft.Text(format_date(o.order_date), size=12,
                                    color=COLORS["text_secondary"]),
                            ft.Text(f"{len(o.items)} items", size=12,
                                    color=COLORS["text_secondary"]),
                            ft.Container(expand=True),
                            ft.Text(format_currency(o.total_amount), size=13,
                                    weight=ft.FontWeight.BOLD,
                                    color=COLORS["success"]),
                            ft.Container(
                                content=ft.Text(s, size=11, color=COLORS["text"]),
                                bgcolor=f"{status_color.get(o.status, COLORS['text_secondary'])}22",
                                border_radius=8,
                                padding=ft.Padding(10, 4, 10, 4),
                            ),
                        ], spacing=12),
                        bgcolor=COLORS["surface"],
                        border_radius=10,
                        padding=ft.Padding(14, 10, 14, 10),
                        border=ft.Border(
                            left=ft.BorderSide(3, status_color.get(o.status,
                                                  COLORS["text_secondary"])),
                        ),
                    )
                )
            self._orders_list.controls = items
        except Exception as e:
            import traceback
            traceback.print_exc()
            self._low_title.value = "Error al cargar datos"
            self._low_title.color = COLORS["danger"]
            self._low_list.controls = [
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.ERROR, size=18, color=COLORS["danger"]),
                        ft.Text(f"Error: {str(e)}", size=13, color=COLORS["text_secondary"]),
                    ], spacing=10),
                    bgcolor=COLORS["surface"],
                    border_radius=10,
                    padding=ft.Padding(16, 12, 16, 12),
                    border=ft.Border(left=ft.BorderSide(3, COLORS["danger"])),
                )
            ]
