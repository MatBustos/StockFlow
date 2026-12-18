import flet as ft

from src.config.theme import COLORS
from src.utils.text import normalize_text


class SortState:
    """Orden de una tabla: sin orden (por id) → ascendente → descendente.

    Tocando el título de una columna se cicla entre los tres estados.
    """

    def __init__(self, on_change):
        self.key = None
        self.desc = False
        self._on_change = on_change

    def toggle(self, key):
        if self.key != key:
            self.key, self.desc = key, False
        elif not self.desc:
            self.desc = True
        else:
            self.key, self.desc = None, False
        self._on_change()

    def apply(self, items, getters):
        """getters: {columna: callable(item) -> valor} para las columnas ordenables."""
        if not self.key:
            return list(items)
        getter = getters[self.key]
        return sorted(items, key=lambda item: _norm(getter(item)), reverse=self.desc)

    def label(self, text, key):
        if self.key != key:
            return text
        return f"{text} {'▼' if self.desc else '▲'}"


def _norm(value):
    if isinstance(value, (int, float)):
        return (0, value)
    return (1, normalize_text(str(value or "")))


def header_cell(text, key, sort, expand=None, width=None):
    """Título de columna ordenable."""
    return ft.Container(
        content=ft.Text(
            sort.label(text, key),
            size=12,
            weight=ft.FontWeight.BOLD,
            color=COLORS["accent"],
        ),
        expand=expand,
        width=width,
        ink=True,
        padding=2,
        border_radius=4,
        tooltip="Ordenar",
        on_click=lambda e, key=key: sort.toggle(key),
    )
