import flet as ft

from src.config.theme import COLORS
from src.view.components.save_button import refresh_save_button, save_button
from src.view.components.error_dialog import show_error
from src.utils.formatters import qty
from src.model.product_model import ProductModel
from src.utils.exceptions import BusinessError
from src.view.components.catalog_dialog import CatalogDialog


class PromoFormDialog(ft.AlertDialog):
    """Alta y edición de una promo: se eligen los productos y se pone un precio
    propio que manda sobre la suma de los productos."""

    def __init__(self, on_save, products, get_categories, save_categories, promo=None):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._on_save = on_save
        self._products = products
        self._get_categories = get_categories
        self._save_categories = save_categories
        self._promo = promo
        self._items = [dict(item) for item in (promo.items if promo else [])]

        self._name = ft.TextField(
            label="Nombre",
            value=promo.name if promo else "",
            color=COLORS["text"],
            on_change=lambda e: self._update_button(),
            hint_text="Ej: Promo Pareja",
        )
        self._category = ft.Dropdown(
            label="Categoría",
            value=promo.category if promo else None,
            options=[ft.dropdown.Option(c, c) for c in self._get_categories()],
            expand=True,
        )
        self._price = ft.TextField(
            label="Precio de la promo ($)",
            value=qty(promo.price) if promo else "",
            color=COLORS["text"],
        )
        self._rows = ft.Column(tight=True, spacing=4)
        self._button = save_button(lambda e: self._save())
        self._refresh()

        self.title = ft.Text(
            "Editar Promo" if promo else "Nueva Promo", color=COLORS["text"]
        )
        self.content = ft.Container(
            width=560,
            height=520,
            content=ft.Column(
                [
                    self._name,
                    ft.Row(
                        [
                            self._category,
                            ft.IconButton(
                                ft.Icons.LIST_ALT,
                                icon_size=18,
                                tooltip="Administrar categorías",
                                on_click=lambda e: self._open_catalog(),
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    self._price,
                    ft.Text(
                        "PRODUCTOS DE LA PROMO",
                        size=12,
                        weight=ft.FontWeight.BOLD,
                        color=COLORS["accent"],
                    ),
                    self._rows,
                    ft.TextButton(
                        "Agregar producto",
                        icon=ft.Icons.ADD_CIRCLE,
                        on_click=lambda e: self._add_item(),
                    ),
                ],
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            self._button,
        ]

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    def _valid(self):
        if not (self._name.value or "").strip():
            return False
        try:
            if float(str(self._price.value).replace(",", ".")) < 0:
                return False
        except (TypeError, ValueError):
            return False
        return bool(self._items)

    def _update_button(self):
        refresh_save_button(self._button, self._valid())

    def _refresh(self):
        self._update_button()
        self._rows.controls = [self._row(i) for i in range(len(self._items))]
        if not self._items:
            self._rows.controls.append(
                ft.Text("Sin productos todavía", color=COLORS["accent"])
            )

    def _row(self, index):
        item = self._items[index]
        product = self._find_product(item.get("product_id"))
        labels = list(ProductModel.leaf_labels(product)) if product else []
        return ft.Row(
            [
                ft.Dropdown(
                    label="Producto",
                    value=str(item["product_id"]) if product else None,
                    options=[
                        ft.dropdown.Option(str(p.id), p.name) for p in self._products
                    ],
                    expand=True,
                    on_select=lambda e, index=index: self._change_product(
                        index, e.control.value
                    ),
                ),
                ft.Dropdown(
                    label="Versión",
                    value=item.get("variant"),
                    options=[ft.dropdown.Option(label, label) for label in labels],
                    expand=True,
                    on_select=lambda e, index=index: self._change_variant(
                        index, e.control.value
                    ),
                ),
                ft.TextField(
                    label="Cant.",
                    value=qty(item.get("quantity") or 1),
                    width=80,
                    dense=True,
                    on_change=lambda e, index=index: self._change_quantity(
                        index, e.control.value
                    ),
                ),
                ft.IconButton(
                    ft.Icons.DELETE,
                    icon_size=18,
                    icon_color=COLORS["error"],
                    on_click=lambda e, index=index: self._remove_item(index),
                ),
            ],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _open_catalog(self):
        def save(items):
            self._save_categories(items)
            self._refresh_categories()
            self.update()

        self.page.show_dialog(
            CatalogDialog("Categorías de promos", self._get_categories(), save)
        )

    def _refresh_categories(self):
        categories = self._get_categories()
        self._category.options = [ft.dropdown.Option(c, c) for c in categories]
        if self._category.value not in categories:
            self._category.value = None

    def _find_product(self, product_id):
        for product in self._products:
            if product.id == product_id:
                return product
        return None

    # ------------------------------------------------------------------
    # Edición
    # ------------------------------------------------------------------
    def _add_item(self):
        first = self._products[0] if self._products else None
        variant = None
        if first:
            variant = next(iter(ProductModel.leaf_labels(first)), None)
        self._items.append(
            {
                "product_id": first.id if first else None,
                "variant": variant,
                "quantity": 1,
            }
        )
        self._refresh()
        self.update()

    def _remove_item(self, index):
        self._items.pop(index)
        self._refresh()
        self.update()

    def _change_product(self, index, value):
        product = self._find_product(int(value) if value else None)
        self._items[index]["product_id"] = product.id if product else None
        self._items[index]["variant"] = (
            next(iter(ProductModel.leaf_labels(product)), None) if product else None
        )
        self._refresh()
        self.update()

    def _change_variant(self, index, value):
        self._items[index]["variant"] = value

    def _change_quantity(self, index, value):
        self._items[index]["quantity"] = value

    # ------------------------------------------------------------------
    # Guardado
    # ------------------------------------------------------------------
    def _save(self):
        try:
            items = []
            for item in self._items:
                try:
                    quantity = int(float(str(item.get("quantity") or 0)))
                except ValueError:
                    raise BusinessError("Las cantidades deben ser números.")
                items.append(
                    {
                        "product_id": item.get("product_id"),
                        "variant": item.get("variant"),
                        "quantity": quantity,
                    }
                )
            try:
                price = float(str(self._price.value).replace(",", "."))
            except ValueError:
                raise BusinessError("Precio de la promo inválido.")
            self._on_save(
                self._promo.id if self._promo else None,
                self._name.value,
                self._category.value,
                price,
                items,
            )
        except BusinessError as err:
            show_error(self.page, str(err))
            return
        self.page.pop_dialog()
