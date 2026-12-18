import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import money
from src.view.components.stat_card import StatCard


class HomePage(ft.Column):
    def __init__(
        self,
        orders_today=0,
        pending_orders=0,
        income_month=0,
        menu_count=0,
        low_stock=None,
        last_orders=None,
    ):
        super().__init__(expand=True, spacing=20, scroll=ft.ScrollMode.AUTO)
        low_stock = low_stock or []  # [(nombre, stock, minimo), ...]
        last_orders = last_orders or []  # [(numero, detalle, total), ...]

        self.controls = [
            ft.Text("Inicio", size=28, weight=ft.FontWeight.BOLD, color=COLORS["text"]),
            ft.Row(
                controls=[
                    StatCard(
                        "Pedidos de hoy",
                        orders_today,
                        ft.Icons.RECEIPT_LONG,
                        COLORS["primary"],
                    ),
                    StatCard(
                        "Pedidos pendientes",
                        pending_orders,
                        ft.Icons.PENDING,
                        COLORS["secondary"],
                    ),
                    StatCard(
                        "Ingresos del mes",
                        money(income_month),
                        ft.Icons.ATTACH_MONEY,
                        COLORS["accent"],
                    ),
                    StatCard(
                        "Platos en menú",
                        menu_count,
                        ft.Icons.RESTAURANT_MENU,
                        COLORS["primary"],
                    ),
                ],
                spacing=16,
            ),
            ft.Row(
                controls=[
                    self._section(
                        "Últimos pedidos",
                        [f"#{n}  {d}  {money(t)}" for n, d, t in last_orders],
                        "Todavía no hay pedidos",
                        expand=2,
                    ),
                    self._section(
                        "Insumos con stock bajo",
                        [f"{n}: quedan {s} (mínimo {m})" for n, s, m in low_stock],
                        "Todos los insumos tienen stock suficiente",
                        expand=1,
                    ),
                ],
                spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
        ]

    def _section(self, title, lines, empty_message, expand=1):
        rows = [
            ft.Text(line, color=COLORS["text"]) for line in lines or [empty_message]
        ]
        return ft.Container(
            expand=expand,
            padding=16,
            border_radius=12,
            bgcolor=COLORS["surface"],
            content=ft.Column(
                [
                    ft.Text(
                        title,
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        color=COLORS["accent"],
                    ),
                    *rows,
                ],
            ),
        )
