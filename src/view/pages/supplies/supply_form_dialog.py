import flet as ft

from src.config.theme import COLORS
from src.utils.exceptions import BusinessError
from src.view.components.catalog_dialog import CatalogDialog
from src.view.components.save_button import refresh_save_button, save_button


class SupplyFormDialog(ft.AlertDialog):
    """Alta y edición de un insumo: solo el catálogo (lo cualitativo).

    Cantidades, unidad y estado se manejan en Inventario.
    """

    def __init__(self, on_save, get_categories, save_categories, supply=None):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._on_save = on_save
        self._supply = supply
        self._get_categories = get_categories
        self._save_categories = save_categories

        self._name = ft.TextField(
            label="Nombre",
            value=supply.name if supply else "",
            color=COLORS["text"],
            hint_text="Ej: Carne",
            on_change=lambda e: self._refresh(),
        )
        self._category = ft.Dropdown(
            label="Categoría",
            value=supply.category if supply else None,
            options=[ft.dropdown.Option(c, c) for c in self._get_categories()],
            expand=True,
        )
        self._description = ft.TextField(
            label="Descripción",
            value=supply.description if supply else "",
            color=COLORS["text"],
            hint_text="Notas, marca, detalles...",
            multiline=True,
            min_lines=1,
            max_lines=3,
        )
        self._error = ft.Text(color=COLORS["error"], visible=False)

        self.title = ft.Text(
            "Editar Insumo" if supply else "Nuevo Insumo",
            size=20,
            weight=ft.FontWeight.BOLD,
            color=COLORS["text"],
        )
        self.content = ft.Container(
            width=400,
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
                    self._description,
                    self._error,
                ],
                tight=True,
            ),
        )
        self._button = save_button(lambda e: self._save())
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            self._button,
        ]
        self._refresh()

    def _refresh(self):
        refresh_save_button(self._button, bool((self._name.value or "").strip()))

    def _open_catalog(self):
        def save(items):
            self._save_categories(items)
            self._refresh_categories()
            self.update()

        self.page.show_dialog(
            CatalogDialog("Categorías de insumos", self._get_categories(), save)
        )

    def _refresh_categories(self):
        categories = self._get_categories()
        self._category.options = [ft.dropdown.Option(c, c) for c in categories]
        if self._category.value not in categories:
            self._category.value = None

    def _save(self):
        try:
            self._on_save(
                self._supply.id if self._supply else None,
                self._name.value,
                self._category.value,
                self._description.value,
            )
        except BusinessError as err:
            self._error.value = str(err)
            self._error.visible = True
            self.update()
            return
        self.page.pop_dialog()
