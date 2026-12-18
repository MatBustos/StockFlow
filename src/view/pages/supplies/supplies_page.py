import flet as ft

from src.config.theme import COLORS
from src.view.pages.supplies.supply_form_dialog import SupplyFormDialog

NAME_EXPAND = 4
STOCK_W, MINIMUM_W, STATUS_W, AVAILABLE_W, ACTIONS_W = 140, 120, 130, 110, 100


class SuppliesPage(ft.Column):
    def __init__(self, supply_controller):
        super().__init__(expand=True, spacing=16)
        self._supply_controller = supply_controller

        self._search = ft.TextField(
            hint_text="Buscar por nombre...",
            label="Buscar",
            expand=True,
            color=COLORS["text"],
            on_change=lambda e: self._apply_filter(),
        )
        self._list = ft.ListView(expand=True, spacing=8)
        self._empty = ft.Text(
            "No hay insumos registrados",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=COLORS["accent"],
        )
        self._fill_list()

        self.controls = [
            ft.Text(
                "Insumos",
                size=24,
                weight=ft.FontWeight.BOLD,
                color=COLORS["text"],
            ),
            ft.Row(
                [
                    self._search,
                    ft.FilledButton(
                        "Nuevo Insumo",
                        icon=ft.Icons.ADD,
                        style=ft.ButtonStyle(
                            bgcolor=COLORS["primary"],
                            color=COLORS["surface"],
                        ),
                        on_click=lambda e: self._open_form(),
                    ),
                ],
                spacing=12,
            ),
            self._header(),
            self._empty,
            self._list,
        ]

    def _header(self):
        def label(text):
            return ft.Text(
                text,
                size=16,
                weight=ft.FontWeight.BOLD,
                color=COLORS["accent"],
            )

        return ft.Container(
            padding=ft.Padding(12, 0, 12, 0),
            content=ft.Row(
                [
                    ft.Container(label("INSUMO"), expand=NAME_EXPAND),
                    ft.Container(label("STOCK"), width=STOCK_W),
                    ft.Container(label("MÍNIMO"), width=MINIMUM_W),
                    ft.Container(label("ESTADO"), width=STATUS_W),
                    ft.Container(label("DISPONIBLE"), width=AVAILABLE_W),
                    ft.Container(label("ACCIONES"), width=ACTIONS_W),
                ],
            ),
        )

    def _fill_list(self):
        supplies = self._supply_controller.get_supplies(self._search.value or "")
        self._list.controls = [self._supply_row(s) for s in supplies]
        self._empty.visible = not supplies

    def _apply_filters(self):
        self._fill_list()
        self.update()

    @staticmethod
    def _status(supply):
        """(texto, color de fondo, color de texto) según el stock."""
        if supply.stock <= 0:
            return "SIN STOCK", COLORS["error"], COLORS["surface"]
        if supply.stock <= supply.minimum:
            return "STOCK BAJO", COLORS["secondary"], COLORS["surface"]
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
                        ft.Text(
                            f"{supply.stock:.10g} {supply.unit}",
                            color=COLORS["text"],
                        ),
                        width=STOCK_W,
                    ),
                    ft.Container(
                        ft.Text(
                            f"{supply.minimum:.10g} {supply.unit}",
                            color=COLORS["accent"],
                        ),
                        width=MINIMUM_W,
                    ),
                    ft.Container(
                        ft.Container(
                            padding=ft.Padding(left=10, top=4, right=10, bottom=4),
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
                            on_change=lambda e: self._toggle(supply, e.control.value),
                        ),
                        width=AVAILABLE_W,
                    ),
                    ft.Row(
                        [
                            ft.IconButton(
                                ft.Icons.EDIT,
                                icon_color=COLORS["accent"],
                                on_click=lambda e: self._open_form(supply),
                            ),
                            ft.IconButton(
                                ft.Icons.DELETE,
                                icon_color=COLORS["error"],
                                on_click=lambda e: self._confirm_delete(supply),
                            ),
                        ],
                        width=ACTIONS_W,
                        spacing=0,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def _toggle(self, supply, available):
        self._supply_controller.set_available(supply.id, available)
        self._apply_filters()

    def _open_form(self, supply=None):
        self.page.show_dialog(SupplyFormDialog(self._save_supply, supply))

    def _save_supply(self, supply_id, name, unit, stock, minimum):
        self._supply_controller.save_supply(supply_id, name, unit, stock, minimum)
        self._apply_filters()

    def _confirm_delete(self, supply):
        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                bgcolor=COLORS["surface"],
                title=ft.Text(f"Eliminar {supply.name}", color=COLORS["text"]),
                content=ft.Text(
                    "Los pedidos anteriores no se modifican. ¿Desea continuar?",
                    color=COLORS["text"],
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: self.page.pop_dialog()
                    ),
                    ft.FilledButton(
                        "Eliminar",
                        style=ft.ButtonStyle(
                            color=COLORS["surface"], bgcolor=COLORS["error"]
                        ),
                        on_click=lambda e: self._delete(supply),
                    ),
                ],
            )
        )

    def _delete(self, supply):
        self.page.pop_dialog()
        self._supply_controller.delete_supply(supply.id)
        self._apply_filters()
