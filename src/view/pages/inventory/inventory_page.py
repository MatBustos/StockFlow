import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import qty
from src.view.pages.inventory.stock_adjust_dialog import (
    StockAdjustDialog,
    SupplySettingsDialog,
)

NAME_EXPAND, UNIT_EXPAND = 4, 2
STOCK_W, MIN_W, STATUS_W, AVAILABLE_W, ACTIONS_W = 90, 90, 130, 100, 110

FILTERS = {"Todos": None, "Sin stock": "sin", "Bajo mínimo": "bajo"}


class InventoryPage(ft.Column):
    """Cantidades de los insumos: stock, mínimo, estado y ajustes manuales.

    Es la única pantalla que cambia el stock (D8: no hay módulo de compras).
    """

    def __init__(self, inventory_controller):
        super().__init__(expand=True, spacing=16)
        self._inventory_controller = inventory_controller
        self._filter = "Todos"
        self._search = ft.TextField(
            label="Buscar insumo...",
            expand=True,
            color=COLORS["text"],
            on_change=lambda e: self._apply_filters(),
        )
        self._tabs = ft.Row(spacing=8)
        self._list = ft.ListView(expand=True, spacing=8)
        self._empty = ft.Text(
            "No hay insumos para este filtro",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=COLORS["accent"],
        )
        self._render_tabs()
        self._fill_list()

        self.controls = [
            ft.Row([self._search], spacing=12),
            self._tabs,
            self._header(),
            self._empty,
            self._list,
        ]

    # ------------------------------------------------------------------
    # Filtros
    # ------------------------------------------------------------------
    def _render_tabs(self):
        self._tabs.controls = [
            ft.FilledButton(
                name,
                style=ft.ButtonStyle(
                    color=COLORS["text"] if name == self._filter else COLORS["accent"],
                    bgcolor=COLORS["primary"] if name == self._filter else COLORS["surface"],
                ),
                on_click=lambda e, name=name: self._select_filter(name),
            )
            for name in FILTERS
        ]

    def _select_filter(self, name):
        self._filter = name
        self._render_tabs()
        self._apply_filters()

    def _filtered(self):
        supplies = self._inventory_controller.get_supplies(self._search.value or "")
        mode = FILTERS[self._filter]
        if mode == "sin":
            supplies = [s for s in supplies if s.stock <= 0]
        elif mode == "bajo":
            supplies = [s for s in supplies if 0 < s.stock <= s.minimum]
        return supplies

    # ------------------------------------------------------------------
    # Tabla
    # ------------------------------------------------------------------
    def _header(self):
        def label(text):
            return ft.Text(
                text, size=12, weight=ft.FontWeight.BOLD, color=COLORS["accent"]
            )

        return ft.Container(
            padding=ft.Padding(left=12, top=0, right=12, bottom=0),
            content=ft.Row(
                [
                    ft.Container(label("INSUMO"), expand=NAME_EXPAND),
                    ft.Container(label("UNIDAD"), expand=UNIT_EXPAND),
                    ft.Container(label("STOCK"), width=STOCK_W),
                    ft.Container(label("MÍNIMO"), width=MIN_W),
                    ft.Container(label("ESTADO"), width=STATUS_W),
                    ft.Container(label("DISPONIBLE"), width=AVAILABLE_W),
                    ft.Container(label("ACCIONES"), width=ACTIONS_W),
                ]
            ),
        )

    def _fill_list(self):
        supplies = self._filtered()
        self._list.controls = [self._supply_row(s) for s in supplies]
        self._empty.visible = not supplies

    def _apply_filters(self):
        self._fill_list()
        self.update()

    @staticmethod
    def _status(supply):
        if supply.stock <= 0:
            return "SIN STOCK", COLORS["error"], COLORS["surface"]
        if supply.stock <= supply.minimum:
            return "BAJO MÍNIMO", COLORS["secondary"], COLORS["surface"]
        return "OK", COLORS["primary"], COLORS["text"]

    def _supply_row(self, supply):
        text, pill_bg, pill_fg = self._status(supply)
        return ft.Container(
            padding=12,
            border_radius=8,
            bgcolor=COLORS["surface"],
            opacity=1 if supply.available else 0.5,
            content=ft.Row(
                [
                    ft.Container(
                        ft.Text(
                            supply.name,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["text"],
                        ),
                        expand=NAME_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(supply.unit, color=COLORS["accent"]),
                        expand=UNIT_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(qty(supply.stock), color=COLORS["text"]),
                        width=STOCK_W,
                    ),
                    ft.Container(
                        ft.Text(qty(supply.minimum), color=COLORS["text"]),
                        width=MIN_W,
                    ),
                    ft.Container(
                        ft.Container(
                            padding=6,
                            border_radius=20,
                            bgcolor=pill_bg,
                            content=ft.Text(
                                text,
                                size=12,
                                weight=ft.FontWeight.BOLD,
                                color=pill_fg,
                            ),
                        ),
                        width=STATUS_W,
                    ),
                    ft.Container(
                        ft.Switch(
                            value=supply.available,
                            on_change=lambda e: self._toggle(
                                supply, e.control.value
                            ),
                        ),
                        width=AVAILABLE_W,
                    ),
                    ft.Row(
                        [
                            ft.IconButton(
                                ft.Icons.INVENTORY_2,
                                icon_color=COLORS["accent"],
                                tooltip="Ajustar stock",
                                on_click=lambda e: self._open_adjust(supply),
                            ),
                            ft.IconButton(
                                ft.Icons.EDIT,
                                icon_color=COLORS["accent"],
                                tooltip="Unidad y mínimo",
                                on_click=lambda e: self._open_settings(supply),
                            ),
                        ],
                        width=ACTIONS_W,
                        spacing=0,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def _toggle(self, supply, available):
        self._inventory_controller.set_available(supply.id, available)
        self._apply_filters()

    def _open_adjust(self, supply):
        self.page.show_dialog(
            StockAdjustDialog(supply, self._save_adjust)
        )

    def _save_adjust(self, supply_id, mode, amount):
        self._inventory_controller.adjust_stock(supply_id, mode, amount)
        self._apply_filters()

    def _open_settings(self, supply):
        self.page.show_dialog(SupplySettingsDialog(supply, self._save_settings))

    def _save_settings(self, supply_id, unit, minimum):
        self._inventory_controller.update_settings(supply_id, unit, minimum)
        self._apply_filters()
