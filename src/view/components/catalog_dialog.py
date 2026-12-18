import flet as ft

from src.config.theme import COLORS
from src.utils.exceptions import BusinessError


class CatalogDialog(ft.AlertDialog):
    """Administra las categorías de un catálogo (productos, extras o promos).

    Cada dominio tiene su propio catálogo: lo que es categoría de producto
    no lo es de extra ni de promo.
    """

    def __init__(self, title, items, on_save):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._on_save = on_save
        self._items = list(items)

        self._rows = ft.Column(tight=True, spacing=4)
        self._error = ft.Text(color=COLORS["error"], visible=False)
        self._refresh()

        self.title = ft.Text(title, color=COLORS["text"])
        self.content = ft.Container(
            width=420,
            height=420,
            content=ft.Column(
                [
                    self._rows,
                    ft.TextButton(
                        "+ Agregar categoría",
                        icon=ft.Icons.ADD,
                        on_click=lambda e: self._add_row(),
                    ),
                    self._error,
                ],
                spacing=8,
            ),
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            ft.FilledButton(
                "Guardar",
                style=ft.ButtonStyle(
                    bgcolor=COLORS["primary"], color=COLORS["text"]
                ),
                on_click=lambda e: self._save(),
            ),
        ]

    def _refresh(self):
        self._rows.controls = [self._row(index) for index in range(len(self._items))]
        if not self._items:
            self._rows.controls.append(
                ft.Text("Sin categorías todavía", color=COLORS["accent"])
            )

    def _row(self, index):
        return ft.Row(
            [
                ft.TextField(
                    label="Categoría",
                    value=self._items[index],
                    expand=True,
                    dense=True,
                    on_change=lambda e, index=index: self._change(
                        index, e.control.value
                    ),
                ),
                ft.IconButton(
                    ft.Icons.DELETE,
                    icon_size=18,
                    icon_color=COLORS["error"],
                    on_click=lambda e, index=index: self._remove(index),
                ),
            ],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _add_row(self):
        self._items.append("")
        self._refresh()
        self.update()

    def _remove(self, index):
        self._items.pop(index)
        self._refresh()
        self.update()

    def _change(self, index, value):
        self._items[index] = value

    def _save(self):
        try:
            self._on_save(self._items)
        except BusinessError as err:
            self._error.value = str(err)
            self._error.visible = True
            self.update()
            return
        self.page.pop_dialog()
