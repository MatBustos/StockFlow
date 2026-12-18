import flet as ft

from src.config.theme import COLORS
from src.utils.exceptions import BusinessError
from src.view.components.error_dialog import show_error
from src.view.components.save_button import refresh_save_button, save_button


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
        self._button = save_button(lambda e: self._save())
        self._refresh()

        self.title = ft.Text(title, color=COLORS["text"])
        self.content = ft.Container(
            width=420,
            height=420,
            content=ft.Column(
                [
                    self._rows,
                    ft.TextButton(
                        "Agregar categoría",
                        icon=ft.Icons.ADD_CIRCLE,
                        on_click=lambda e: self._add_row(),
                    ),
                ],
                spacing=8,
            ),
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            self._button,
        ]

    def _valid(self):
        return bool(self._items) and all(str(i or "").strip() for i in self._items)

    def _update_button(self):
        refresh_save_button(self._button, self._valid())

    def _refresh(self):
        self._update_button()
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
        self._update_button()

    def _save(self):
        try:
            self._on_save(self._items)
        except BusinessError as err:
            show_error(self.page, str(err))
            return
        self.page.pop_dialog()
