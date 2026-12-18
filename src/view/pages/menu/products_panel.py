import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import money
from src.view.pages.menu.product_form_dialog import ProductFormDialog

NAME_EXPAND, PRICES_EXPAND = 3, 5
EXTRAS_W, AVAILABLE_W, ACTIONS_W = 80, 100, 100


class ProductsPanel(ft.Column):
    def __init__(self, menu_controller):
        super().__init__(expand=True, spacing=16)
        self._controller = menu_controller
        self._extras = menu_controller._product_model.get_all_extras()
        self._search = ft.TextField(
            label="Buscar producto...",
            expand=True,
            color=COLORS["text"],
            on_change=lambda e: self._apply_filters(),
        )
        self._list = ft.ListView(expand=True, spacing=8)
        self._empty = ft.Text(
            "No se encontraron productos",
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
                        "Nuevo producto",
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
                    ft.Container(label("PRODUCTO"), expand=NAME_EXPAND),
                    ft.Container(label("PRECIOS"), expand=PRICES_EXPAND),
                    ft.Container(label("EXTRAS"), width=EXTRAS_W),
                    ft.Container(label("DISPONIBLE"), width=AVAILABLE_W),
                    ft.Container(label("ACCIONES"), width=ACTIONS_W),
                ]
            ),
        )

    def _fill_list(self):
        products = self._controller.get_products(self._search.value or "")
        self._list.controls = [self._product_row(p) for p in products]
        self._empty.visible = not products

    def _apply_filters(self):
        self._fill_list()
        self.update()

    @staticmethod
    def _prices_text(product):
        leaves = product.leaves
        if len(leaves) == 1:
            return money(leaves[0].price)
        return f"desde {money(product.min_price)}   ·   {len(leaves)} versiones"

    def _product_row(self, product):
        return ft.Container(
            padding=12,
            border_radius=8,
            bgcolor=COLORS["surface"],
            opacity=1 if product.available else 0.5,
            content=ft.Row(
                [
                    ft.Container(
                        ft.Text(
                            product.name,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["text"],
                        ),
                        expand=NAME_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(self._prices_text(product), color=COLORS["accent"]),
                        expand=PRICES_EXPAND,
                    ),
                    ft.Container(
                        ft.Icon(
                            ft.Icons.CHECK if product.extra_ids else ft.Icons.REMOVE,
                            color=COLORS["secondary"],
                            tooltip=", ".join(
                                extra.name
                                for extra in self._extras
                                if extra.id in product.extra_ids
                            )
                            or "Sin extras",
                        ),
                        width=EXTRAS_W,
                    ),
                    ft.Container(
                        ft.Switch(
                            value=product.available,
                            on_change=lambda e: self._toggle(product, e.control.value),
                        ),
                        width=AVAILABLE_W,
                    ),
                    ft.Row(
                        [
                            ft.IconButton(
                                ft.Icons.EDIT,
                                icon_color=COLORS["accent"],
                                on_click=lambda e: self._open_form(product),
                            ),
                            ft.IconButton(
                                ft.Icons.DELETE,
                                icon_color=COLORS["error"],
                                on_click=lambda e: self._confirm_delete(product),
                            ),
                        ],
                        width=ACTIONS_W,
                        spacing=0,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def _toggle(self, product, available):
        self._controller.set_available(product.id, available)
        self._apply_filters()

    def _open_form(self, product=None):
        self.page.show_dialog(
            ProductFormDialog(
                self._save_product,
                self._controller.get_extras(),
                self._controller.get_supplies(),
                lambda: self._controller.get_categories("productos"),
                lambda items: self._controller.update_categories("productos", items),
                product,
            )
        )

    def _save_product(self, product_id, name, category, options, extra_ids):
        self._controller.save_product(product_id, name, category, options, extra_ids)
        self._apply_filters()

    def _confirm_delete(self, product):
        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                bgcolor=COLORS["surface"],
                title=ft.Text(f"Eliminar {product.name}", color=COLORS["text"]),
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
                        on_click=lambda e: self._delete(product),
                    ),
                ],
            )
        )

    def _delete(self, product):
        self.page.pop_dialog()
        self._controller.delete_product(product.id)
        self._apply_filters()
