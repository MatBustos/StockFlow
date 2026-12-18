import flet as ft

from src.config.theme import COLORS
from src.utils.exceptions import BusinessError


class RecipeDialog(ft.AlertDialog):
    """Edita la receta de una opción final: qué insumos la componen y cuánto.

    Ej: 'Grand / Doble' = 300 g de carne + 1 pan + 60 g de cheddar + 20 g de lechuga.
    """

    def __init__(self, supplies, node, on_save):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._supplies = supplies
        self._node = node
        self._on_save = on_save
        self._recipe = [dict(item) for item in node.get("recipe") or []]

        self._rows = ft.Column(expand=True, spacing=4)
        self._error = ft.Text(color=COLORS["error"], visible=False)
        self._refresh()

        self.title = ft.Text(
            f"Receta de '{node.get('name', '')}'", color=COLORS["text"]
        )
        self.content = ft.Container(
            height=520,
            width=540,
            content=ft.Column(
                [
                    self._rows,
                    ft.TextButton(
                        "Agregar ingrediente",
                        icon=ft.Icons.ADD_CIRCLE_ROUNDED,
                        on_click=lambda e: self._add_row(),
                    ),
                    self._error,
                ],
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            ft.FilledButton(
                "Guardar",
                style=ft.ButtonStyle(bgcolor=COLORS["primary"], color=COLORS["text"]),
                on_click=lambda e: self._save(),
            ),
        ]

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    def _refresh(self):
        self._rows.controls = [self._row(index) for index in range(len(self._recipe))]

    @staticmethod
    def _qty_text(value):
        try:
            return f"{float(value):g}"
        except (TypeError, ValueError):
            return str(value or "")

    def _row(self, index):
        item = self._recipe[index]
        supply = self._find(item.get("supply_id"))
        return ft.Row(
            [
                ft.Dropdown(
                    label="Insumo",
                    value=str(item.get("supply_id")) if supply else None,
                    options=[
                        ft.dropdown.Option(str(s.id), s.name) for s in self._supplies
                    ],
                    expand=True,
                    on_select=lambda e, index=index: self._change_supply(
                        index, e.control.value
                    ),
                ),
                ft.TextField(
                    label="Cantidad",
                    value=self._qty_text(item.get("quantity")),
                    width=110,
                    dense=True,
                    on_change=lambda e, index=index: self._change_quantity(
                        index, e.control.value
                    ),
                ),
                ft.Text(
                    supply.unit if supply else "",
                    width=70,
                    color=COLORS["accent"],
                ),
                ft.IconButton(
                    ft.Icons.DELETE,
                    icon_size=18,
                    icon_color=COLORS["error"],
                    on_click=lambda e, index=index: self._remove_row(index),
                ),
            ],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _find(self, supply_id):
        for supply in self._supplies:
            if supply.id == supply_id:
                return supply
        return None

    # ------------------------------------------------------------------
    # Edición
    # ------------------------------------------------------------------
    def _add_row(self):
        first = self._supplies[0] if self._supplies else None
        self._recipe.append({"supply_id": first.id if first else None, "quantity": ""})
        self._refresh()
        self.update()

    def _remove_row(self, index):
        self._recipe.pop(index)
        self._refresh()
        self.update()

    def _change_supply(self, index, value):
        self._recipe[index]["supply_id"] = int(value) if value else None
        self._refresh()
        self.update()

    def _change_quantity(self, index, value):
        self._recipe[index]["quantity"] = value

    # ------------------------------------------------------------------
    # Guardado
    # ------------------------------------------------------------------
    def _save(self):
        try:
            recipe = []
            for item in self._recipe:
                try:
                    quantity = float(str(item["quantity"]).replace(",", "."))
                except (KeyError, ValueError):
                    raise BusinessError("Todas las cantidades deben ser números.")
                recipe.append({"supply_id": item["supply_id"], "quantity": quantity})
            self._on_save(recipe)
        except BusinessError as err:
            self._error.value = str(err)
            self._error.visible = True
            self.update()
            return
        self.page.pop_dialog()
