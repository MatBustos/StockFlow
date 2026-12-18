import flet as ft

from src.config.theme import COLORS
from src.view.components.table_header import SortState, header_cell
from src.utils.formatters import money
from src.view.pages.menu.promo_form_dialog import PromoFormDialog

NAME_EXPAND, CATEGORY_EXPAND, ITEMS_EXPAND = 3, 2, 4
PRICE_W, AVAILABLE_W, ACTIONS_W = 110, 100, 100


class PromosPanel(ft.Column):
    def __init__(self, menu_controller):
        super().__init__(expand=True, spacing=16)
        self._controller = menu_controller
        self._sort = SortState(self._apply_filters)
        self._category = ft.Dropdown(
            label="Categoría",
            value="Todas",
            width=190,
            options=[
                ft.dropdown.Option(c, c)
                for c in ["Todas", *self._controller.get_categories("promos")]
            ],
            on_select=lambda e: self._apply_filters(),
        )
        self._search = ft.TextField(
            label="Buscar promo...",
            expand=True,
            color=COLORS["text"],
            on_change=lambda e: self._apply_filters(),
        )
        self._list = ft.ListView(expand=True, spacing=8)
        self._empty = ft.Text(
            "No se encontraron promos",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=COLORS["accent"],
        )
        self._fill_list()

        self.controls = [
            ft.Row(
                [
                    self._search,
                    self._category,
                    ft.FilledButton(
                        "Nueva promo",
                        icon=ft.Icons.ADD,
                        style=ft.ButtonStyle(
                            color=COLORS["text"], bgcolor=COLORS["primary"]
                        ),
                        on_click=lambda e: self._open_form(),
                    ),
                ],
                spacing=12,
            ),
            self._header(),
            self._empty,
            self._list,
        ]

    def _header(self):
        return ft.Container(
            padding=ft.Padding(left=12, top=0, right=12, bottom=0),
            content=ft.Row(
                [
                    header_cell("PROMO", "name", self._sort, expand=NAME_EXPAND),
                    header_cell("CATEGORÍA", "category", self._sort, expand=CATEGORY_EXPAND),
                    header_cell("PRODUCTOS", "items", self._sort, expand=ITEMS_EXPAND),
                    header_cell("PRECIO", "price", self._sort, width=PRICE_W),
                    header_cell("DISPONIBLE", "available", self._sort, width=AVAILABLE_W),
                    ft.Container(
                        ft.Text(
                            "ACCIONES",
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["accent"],
                        ),
                        width=ACTIONS_W,
                    ),
                ]
            ),
        )

    def _fill_list(self):
        items = self._controller.get_promos(self._search.value or "")
        if self._category.value and self._category.value != "Todas":
            items = [i for i in items if i.category == self._category.value]
        items = self._sort.apply(items, {"name": lambda i: i.name, "category": lambda i: i.category, "items": lambda i: len(i.items), "price": lambda i: i.price, "available": lambda i: i.available})
        self._list.controls = [self._promo_row(i) for i in items]
        self._empty.visible = not items

    def _apply_filters(self):
        self._fill_list()
        self.update()

    @staticmethod
    def _items_text(promo):
        return " · ".join(
            f"{item['quantity']}x {item['variant']}" for item in promo.items
        )

    def _promo_row(self, promo):
        return ft.Container(
            padding=12,
            border_radius=8,
            bgcolor=COLORS["surface"],
            opacity=1 if promo.available else 0.5,
            content=ft.Row(
                [
                    ft.Container(
                        ft.Text(
                            promo.name,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["text"],
                        ),
                        expand=NAME_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(promo.category or "—", color=COLORS["accent"]),
                        expand=CATEGORY_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(self._items_text(promo), color=COLORS["accent"]),
                        expand=ITEMS_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(money(promo.price), color=COLORS["text"]),
                        width=PRICE_W,
                    ),
                    ft.Container(
                        ft.Switch(
                            value=promo.available,
                            on_change=lambda e: self._toggle(
                                promo, e.control.value
                            ),
                        ),
                        width=AVAILABLE_W,
                    ),
                    ft.Row(
                        [
                            ft.IconButton(
                                ft.Icons.EDIT,
                                icon_color=COLORS["accent"],
                                on_click=lambda e: self._open_form(promo),
                            ),
                            ft.IconButton(
                                ft.Icons.DELETE,
                                icon_color=COLORS["error"],
                                on_click=lambda e: self._confirm_delete(promo),
                            ),
                        ],
                        width=ACTIONS_W,
                        spacing=0,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def _toggle(self, promo, available):
        self._controller.set_promo_available(promo.id, available)
        self._apply_filters()

    def _open_form(self, promo=None):
        self.page.show_dialog(
            PromoFormDialog(
                self._save_promo,
                self._controller.get_products(),
                lambda: self._controller.get_categories("promos"),
                lambda items: self._controller.update_categories("promos", items),
                promo,
            )
        )

    def _save_promo(self, promo_id, name, category, price, items):
        self._controller.save_promo(promo_id, name, category, price, items)
        self._apply_filters()

    def _confirm_delete(self, promo):
        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                bgcolor=COLORS["surface"],
                title=ft.Text(f"Eliminar {promo.name}", color=COLORS["text"]),
                content=ft.Text(
                    "Los pedidos anteriores no se modifican. ¿Desea continuar?",
                    color=COLORS["text"],
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: self.page.pop_dialog()
                    ),
                    ft.FilledButton(
                        "Eliminar",
                        style=ft.ButtonStyle(
                            color=COLORS["surface"], bgcolor=COLORS["error"]
                        ),
                        on_click=lambda e: self._delete(promo),
                    ),
                ],
            )
        )

    def _delete(self, promo):
        self.page.pop_dialog()
        self._controller.delete_promo(promo.id)
        self._apply_filters()
