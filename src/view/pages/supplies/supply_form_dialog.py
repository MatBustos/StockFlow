import flet as ft

from src.config.theme import COLORS
from src.utils.exceptions import BusinessError


class SupplyFormDialog(ft.AlertDialog):
    def __init__(self, on_save, supply=None):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._on_save = on_save
        self._supply = supply

        self._name = ft.TextField(
            label="Nombre",
            value=supply.name if supply else "",
            color=COLORS["text"],
            hint_text="Ingrese el nombre del insumo",
        )
        self._unit = ft.TextField(
            label="Unidad de medida",
            value=supply.unit if supply else "",
            color=COLORS["text"],
            hint_text="unidad, kg, g, ml, etc.",
        )
        self._stock = ft.TextField(
            label="Stock actual",
            value=f"{supply.stock:.10g}" if supply else "",
            color=COLORS["text"],
            expand=True,
        )
        self._minimum = ft.TextField(
            label="Stock mínimo",
            value=f"{supply.minimum:.10g}" if supply else "",
            color=COLORS["text"],
            expand=True,
        )
        self._error = ft.Text(
            color=COLORS["error"],
            visible=False,
        )

        self.title = ft.Text(
            "Editar Insumo" if supply else "Nuevo Insumo",
            size=20,
            weight=ft.FontWeight.BOLD,
            color=COLORS["text"],
        )

        self.content = ft.Column(
            [
                self._name,
                self._unit,
                ft.Row(
                    [self._stock, self._minimum],
                    spacing=12,
                ),
                self._error,
            ],
            tight=True,
            width=400,
        )

        self.actions = [
            ft.FilledButton(
                "Guardar",
                on_click=lambda e: self._save(),
                style=ft.ButtonStyle(
                    color=COLORS["surface"], bgcolor=COLORS["primary"]
                ),
            ),
            ft.TextButton(
                "Cancelar",
                on_click=lambda e: self.page.pop_dialog(),
            ),
        ]

    def _save(self):
        try:
            self._on_save(
                self._supply.id if self._supply else None,
                self._name.value,
                self._unit.value,
                self._number(self._stock.value),
                self._number(self._minimum.value),
            )
        except BusinessError as err:
            self._error.value = str(err)
            self._error.visible = True
            self.update()
            return
        self.page.pop_dialog()

    @staticmethod
    def _number(text):
        return str(text).replace(",", ".").strip()
