import flet as ft

from src.config.theme import COLORS
from src.view.components.table_header import SortState, header_cell
from src.utils.formatters import money
from src.view.pages.menu.extra_form_dialog import ExtraFormDialog

NAME_EXPAND, CATEGORY_EXPAND, PRICE_W, AVAILABLE_W, ACTIONS_W = 3, 2, 120, 100, 100


class ExtrasPanel(ft.Column):
    def __init__(self, menu_controller):
        super().__init__(expand=True, spacing=16)
        self._menu_controller = menu_controller
        self._sort = SortState(self._apply_filters)
        self._category = ft.Dropdown(
            label="Categoría",
            value="Todas",
            width=190,
            options=[
                ft.dropdown.Option(c, c)
                for c in ["Todas", *self._menu_controller.get_categories("extras")]
            ],
            on_select=lambda e: self._apply_filters(),
        )
        self._search = ft.TextField(
            hint_text="Buscar por nombre...",
            label="Buscar extra...",
            expand=True,
            color=COLORS["text"],
            on_change=lambda e: self._apply_filters(),
        )
        self._list = ft.ListView(expand=True, spacing=8)
        self._empty = ft.Text(
            "No hay extras registrados",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=COLORS["accent"],
        )
        self._fill_list()

        self.controls = [
            ft.Row(
                controls=[
                    self._search,
                    self._category,
                    ft.FilledButton(
                        "Nuevo Extra",
                        icon=ft.Icons.ADD,
                        style=ft.ButtonStyle(
                            bgcolor=COLORS["primary"], color=COLORS["surface"]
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
                    header_cell("EXTRA", "name", self._sort, expand=NAME_EXPAND),
                    header_cell("CATEGORÍA", "category", self._sort, expand=CATEGORY_EXPAND),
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
        items = self._menu_controller.get_extras(self._search.value or "")
        if self._category.value and self._category.value != "Todas":
            items = [i for i in items if i.category == self._category.value]
        items = self._sort.apply(items, {"name": lambda i: i.name, "category": lambda i: i.category, "price": lambda i: i.price, "available": lambda i: i.available})
        self._list.controls = [self._extra_row(i) for i in items]
        self._empty.visible = not items

    def _apply_filters(self):
        self._fill_list()
        self.update()

    def _extra_row(self, extra):
        return ft.Container(
            padding=12,
            border_radius=8,
            bgcolor=COLORS["surface"],
            opacity=1 if extra.available else 0.5,
            content=ft.Row(
                [
                    ft.Container(
                        ft.Text(
                            extra.name, weight=ft.FontWeight.BOLD, color=COLORS["text"]
                        ),
                        expand=NAME_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(extra.category or "—", color=COLORS["accent"]),
                        expand=CATEGORY_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(money(extra.price), color=COLORS["accent"]),
                        width=PRICE_W,
                    ),
                    ft.Container(
                        ft.Switch(
                            value=extra.available,
                            on_change=lambda e: self._toggle(extra, e.control.value),
                        ),
                        width=AVAILABLE_W,
                    ),
                    ft.Row(
                        [
                            ft.IconButton(
                                ft.Icons.EDIT,
                                icon_color=COLORS["accent"],
                                on_click=lambda e: self._open_form(extra),
                            ),
                            ft.IconButton(
                                ft.Icons.DELETE,
                                icon_color=COLORS["error"],
                                on_click=lambda e: self._confirm_delete(extra),
                            ),
                        ],
                        width=ACTIONS_W,
                        spacing=0,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def _toggle(self, extra, available):
        self._menu_controller.set_extra_available(extra.id, available)
        self._apply_filters()

    def _open_form(self, extra=None):
        self.page.show_dialog(
            ExtraFormDialog(
                self._save_extra,
                self._menu_controller.get_supplies(),
                lambda: self._menu_controller.get_categories("extras"),
                lambda items: self._menu_controller.update_categories("extras", items),
                extra,
            )
        )

    def _save_extra(self, extra_id, name, price, category, recipe):
        self._menu_controller.save_extra(extra_id, name, price, category, recipe)
        self._apply_filters()

    def _confirm_delete(self, extra):
        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                bgcolor=COLORS["surface"],
                title=ft.Text(f"Eliminar {extra.name}", color=COLORS["text"]),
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
                        on_click=lambda e: self._delete(extra),
                    ),
                ],
            )
        )

    def _delete(self, extra):
        self.page.pop_dialog()
        self._menu_controller.delete_extra(extra.id)
        self._apply_filters()
