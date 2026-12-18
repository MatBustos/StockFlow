import flet as ft

from src.config.theme import COLORS
from src.view.components.table_header import SortState, header_cell
from src.view.pages.supplies.supply_form_dialog import SupplyFormDialog

CODE_W = 90
NAME_EXPAND, CATEGORY_EXPAND, DESC_EXPAND = 3, 2, 3
ACTIONS_W = 100


class SuppliesPage(ft.Column):
    """ABM de insumos: solo el catálogo (lo cualitativo).

    Las cantidades viven en Inventario.
    """

    def __init__(self, supply_controller):
        super().__init__(expand=True, spacing=16)
        self._supply_controller = supply_controller
        self._sort = SortState(self._apply_filters)
        self._search = ft.TextField(
            label="Buscar insumo...",
            expand=True,
            color=COLORS["text"],
            on_change=lambda e: self._apply_filters(),
        )
        self._list = ft.ListView(expand=True, spacing=8)
        self._empty = ft.Text(
            "No se encontraron insumos",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=COLORS["accent"],
        )
        self._fill_list()

        self.controls = [
            ft.Row(
                [
                    self._search,
                    ft.FilledButton(
                        "Nuevo insumo",
                        icon=ft.Icons.ADD,
                        style=ft.ButtonStyle(
                            color=COLORS["text"], bgcolor=COLORS["primary"]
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
        return ft.Container(
            padding=ft.Padding(left=12, top=0, right=12, bottom=0),
            content=ft.Row(
                [
                    header_cell("CÓDIGO", "code", self._sort, width=CODE_W),
                    header_cell("INSUMO", "name", self._sort, expand=NAME_EXPAND),
                    header_cell(
                        "CATEGORÍA", "category", self._sort, expand=CATEGORY_EXPAND
                    ),
                    header_cell(
                        "DESCRIPCIÓN", "description", self._sort, expand=DESC_EXPAND
                    ),
                    ft.Container(
                        ft.Text(
                            "ACCIONES",
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["accent"],
                        ),
                        width=ACTIONS_W,
                    ),
                ]
            ),
        )

    def _fill_list(self):
        supplies = self._supply_controller.get_supplies(self._search.value or "")
        supplies = self._sort.apply(
            supplies,
            {
                "code": lambda s: s.code,
                "name": lambda s: s.name,
                "category": lambda s: s.category,
                "description": lambda s: s.description,
            },
        )
        self._list.controls = [self._supply_row(s) for s in supplies]
        self._empty.visible = not supplies

    def _apply_filters(self):
        self._fill_list()
        self.update()

    def _supply_row(self, supply):
        return ft.Container(
            padding=12,
            border_radius=8,
            bgcolor=COLORS["surface"],
            content=ft.Row(
                [
                    ft.Container(
                        ft.Text(supply.code, color=COLORS["accent"]),
                        width=CODE_W,
                    ),
                    ft.Container(
                        ft.Text(
                            supply.name,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["text"],
                        ),
                        expand=NAME_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(supply.category or "—", color=COLORS["accent"]),
                        expand=CATEGORY_EXPAND,
                    ),
                    ft.Container(
                        ft.Text(supply.description or "—", color=COLORS["accent"]),
                        expand=DESC_EXPAND,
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

    def _open_form(self, supply=None):
        self.page.show_dialog(
            SupplyFormDialog(
                self._save_supply,
                self._supply_controller.get_categories,
                self._supply_controller.update_categories,
                supply,
            )
        )

    def _save_supply(self, supply_id, name, category, description):
        self._supply_controller.save_supply(
            supply_id, name, category, description
        )
        self._apply_filters()

    def _confirm_delete(self, supply):
        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                bgcolor=COLORS["surface"],
                title=ft.Text(f"Eliminar {supply.name}", color=COLORS["text"]),
                content=ft.Text(
                    "Las recetas que lo usen dejarán de ser válidas. ¿Desea continuar?",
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
