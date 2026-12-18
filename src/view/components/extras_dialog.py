import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import money
from src.utils.text import normalize_text


class ExtrasDialog(ft.AlertDialog):
    """Selección de extras permitidos con búsqueda.

    Pensado para cuando el catálogo de extras deje de ser de cinco ítems:
    buscás por nombre y marcás los que aplican a este producto.
    """

    def __init__(self, extras, selected_ids, on_save):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._extras = extras
        self._selected = set(selected_ids)
        self._on_save = on_save

        self._search = ft.TextField(
            label="Buscar extra...",
            color=COLORS["text"],
            prefix_icon=ft.Icons.SEARCH,
            on_change=lambda e: self._refresh(),
        )
        self._count = ft.Text("", color=COLORS["accent"])
        self._rows = ft.Column(expand=True, spacing=2, scroll=ft.ScrollMode.AUTO)
        self._refresh()

        self.title = ft.Text("Extras permitidos", color=COLORS["text"])
        self.content = ft.Container(
            width=420,
            height=460,
            content=ft.Column(
                [
                    self._search,
                    self._count,
                    self._rows,
                ],
                spacing=8,
            ),
        )
        self.actions = [
            ft.TextButton("Ninguno", on_click=lambda e: self._clear()),
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            ft.FilledButton(
                "Guardar",
                style=ft.ButtonStyle(bgcolor=COLORS["primary"], color=COLORS["text"]),
                on_click=lambda e: self._save(),
            ),
        ]

    def _filtered(self):
        search = normalize_text(self._search.value or "")
        return [e for e in self._extras if search in normalize_text(e.name)]

    def _refresh(self):
        controls = []
        by_category = {}
        for extra in self._filtered():
            by_category.setdefault(extra.category or "Otros", []).append(extra)
        for category, items in by_category.items():
            controls.append(
                ft.Text(
                    category.upper(),
                    size=11,
                    weight=ft.FontWeight.BOLD,
                    color=COLORS["accent"],
                )
            )
            controls.extend(
                ft.Checkbox(
                    label=f"{extra.name}  {money(extra.price)}",
                    value=extra.id in self._selected,
                    on_change=lambda e, extra=extra: self._toggle(
                        extra, e.control.value
                    ),
                )
                for extra in items
            )
        self._rows.controls = controls
        self._count.value = f"{len(self._selected)} seleccionados"

    def _toggle(self, extra, value):
        if value:
            self._selected.add(extra.id)
        else:
            self._selected.discard(extra.id)
        self._count.value = f"{len(self._selected)} seleccionados"
        self.update()

    def _clear(self):
        self._selected.clear()
        self._refresh()
        self.update()

    def _save(self):
        self._on_save(self._selected)
        self.page.pop_dialog()
