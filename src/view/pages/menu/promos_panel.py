import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import money
from src.view.pages.menu.promo_form_dialog import PromoFormDialog

NAME_EXPAND, ITEMS_EXPAND = 3, 5
PRICE_W, AVAILABLE_W, ACTIONS_W = 110, 100, 100


class PromosPanel(ft.Column):
    def __init__(self, menu_controller):
        super().__init__(expand=True, spacing=16)
        self._controller = menu_controller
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
        def label(text):
            return ft.Text(
                text, size=12, weight=ft.FontWeight.BOLD, color=COLORS["accent"]
            )

        return ft.Container(
            padding=ft.Padding(left=12, top=0, right=12, bottom=0),
            content=ft.Row(
                [
                    ft.Container(label("PROMO"), expand=NAME_EXPAND),
                    ft.Container(label("PRODUCTOS"), expand=ITEMS_EXPAND),
                    ft.Container(label("PRECIO"), width=PRICE_W),
                    ft.Container(label("DISPONIBLE"), width=AVAILABLE_W),
                    ft.Container(label("ACCIONES"), width=ACTIONS_W),
                ]
            ),
        )

    def _fill_list(self):
        promos = self._controller.get_promos(self._search.value or "")
        self._list.controls = [self._promo_row(p) for p in promos]
        self._empty.visible = not promos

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
