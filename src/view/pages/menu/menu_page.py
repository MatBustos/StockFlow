import flet as ft

from src.config.theme import COLORS
from src.view.pages.menu.extras_panel import ExtrasPanel
from src.view.pages.menu.products_panel import ProductsPanel
from src.view.pages.menu.promos_panel import PromosPanel


class MenuPage(ft.Column):
    def __init__(self, menu_controller):
        super().__init__(expand=True, spacing=16)
        self._panels = {
            "Productos": ProductsPanel(menu_controller),
            "Extras": ExtrasPanel(menu_controller),
            "Promos": PromosPanel(menu_controller),
        }
        self._active = "Productos"
        self._tabs = ft.Row(spacing=8)
        self._body = ft.Container(expand=True, content=self._panels[self._active])
        self._render_tabs()

        self.controls = [
            ft.Text("Menú", size=24, weight=ft.FontWeight.BOLD, color=COLORS["text"]),
            self._tabs,
            self._body,
        ]

    def _render_tabs(self):
        self._tabs.controls = [self._tab_button(name) for name in self._panels]

    def _tab_button(self, name):
        active = name == self._active
        return ft.FilledButton(
            name,
            style=ft.ButtonStyle(
                color=COLORS["text"] if active else COLORS["accent"],
                bgcolor=COLORS["primary"] if active else COLORS["surface"],
            ),
            on_click=lambda e: self._select(name),
        )

    def _select(self, name):
        self._active = name
        self._render_tabs()
        self._body.content = self._panels[name]
        self.update()
