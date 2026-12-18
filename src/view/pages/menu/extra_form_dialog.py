import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import qty
from src.utils.exceptions import BusinessError
from src.view.components.catalog_dialog import CatalogDialog
from src.view.components.recipe_dialog import RecipeDialog


class ExtraFormDialog(ft.AlertDialog):
    def __init__(self, on_save, supplies, get_categories, save_categories, extra=None):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._on_save = on_save
        self._extra = extra
        self._supplies = supplies
        self._get_categories = get_categories
        self._save_categories = save_categories
        self._recipe = [dict(item) for item in (extra.recipe if extra else [])]

        self._name = ft.TextField(
            label="Nombre",
            value=extra.name if extra else "",
            color=COLORS["text"],
            hint_text="Ingrese el nombre del extra",
        )
        self._category = ft.Dropdown(
            label="Categoría",
            value=extra.category if extra else None,
            options=[ft.dropdown.Option(c, c) for c in self._get_categories()],
            expand=True,
        )
        self._price = ft.TextField(
            label="Precio ($) — 0 = PRECIO ESPECIAL",
            value=qty(extra.price) if extra else "",
            color=COLORS["text"],
            hint_text="Ingrese el precio del extra",
        )
        self._recipe_summary = ft.Text("", color=COLORS["accent"], expand=True)
        self._error = ft.Text(color=COLORS["error"], visible=False)

        self.title = ft.Text(
            "Editar Extra" if extra else "Nuevo Extra",
            size=20,
            weight=ft.FontWeight.BOLD,
            color=COLORS["text"],
        )
        self.content = ft.Container(
            width=380,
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
                    ft.Row(
                        [self._recipe_summary, self._recipe_button()],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    self._error,
                ],
                tight=True,
            ),
        )
        self.actions = [
            ft.TextButton(
                "Cancelar", on_click=lambda e: self.page.pop_dialog()
            ),
            ft.FilledButton(
                "Guardar",
                style=ft.ButtonStyle(
                    bgcolor=COLORS["primary"], color=COLORS["surface"]
                ),
                on_click=lambda e: self._save(),
            ),
        ]
        self._refresh()

    def _open_catalog(self):
        def save(items):
            self._save_categories(items)
            self._refresh_categories()
            self.update()

        self.page.show_dialog(
            CatalogDialog("Categorías de extras", self._get_categories(), save)
        )

    def _refresh_categories(self):
        categories = self._get_categories()
        self._category.options = [ft.dropdown.Option(c, c) for c in categories]
        if self._category.value not in categories:
            self._category.value = None

    def _recipe_button(self):
        return ft.TextButton(
            "Receta",
            icon=ft.Icons.SET_MEAL,
            on_click=lambda e: self._open_recipe(),
        )

    def _refresh(self):
        if not self._recipe:
            self._recipe_summary.value = "Sin receta"
            return
        self._recipe_summary.value = (
            f"{len(self._recipe)} ingrediente{'s' if len(self._recipe) != 1 else ''}"
        )

    def _open_recipe(self):
        node = {"name": self._name.value or "el extra", "recipe": self._recipe}

        def save(recipe):
            self._recipe = recipe
            self._refresh()
            self.update()

        self.page.show_dialog(RecipeDialog(self._supplies, node, save))

    def _save(self):
        try:
            try:
                price = float(self._price.value.strip().replace(",", ".") or 0)
            except ValueError:
                raise BusinessError("Precio inválido")
            self._on_save(
                self._extra.id if self._extra else None,
                self._name.value,
                price,
                self._category.value,
                self._recipe,
            )
        except BusinessError as err:
            self._error.value = str(err)
            self._error.visible = True
            self.update()
            return
        self.page.pop_dialog()
