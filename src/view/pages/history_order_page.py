import flet as ft

from src.config.theme import COLORS
from src.model.order_model import STATUSES
from src.utils.exceptions import BusinessError
from src.utils.formatters import money


class OrderPage(ft.Row):
    def __init__(self, order_controller):
        super().__init__(
            expand=True, spacing=16, vertical_alignment=ft.CrossAxisAlignment.STRETCH
        )
        self._order_controller = order_controller
        self._selected = None
        self._build_page()

    def _build_page(self):
        self._search = ft.TextField(
            hint_text="Buscar por cliente o ID...",
            label="Buscar pedido...",
            expand=True,
            color=COLORS["text"],
            on_change=lambda e: self._apply_filters(),
        )
        self._status = ft.Dropdown(
            label="Estado",
            value="Todos",
            options=[ft.dropdown.Option(s) for s in ["Todos"] + STATUSES],
            color=COLORS["text"],
            on_select=lambda e: self._apply_filters(),
        )
        self._list = ft.ListView(expand=True, spacing=8)
        self._empty = ft.Text(
            "No hay pedidos registrados",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=COLORS["accent"],
        )
        self._fill_list()

        left_column = ft.Column(
            expand=True,
            spacing=12,
            controls=[
                ft.Row(
                    [
                        ft.Text(
                            "Pedidos",
                            size=24,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["text"],
                        ),
                        self._search,
                    ],
                    spacing=12,
                ),
                self._status,
                self._empty,
                self._list,
            ],
        )
        self._detail = ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text(
                    "Seleccione un pedido para ver los detalles", color=COLORS["accent"]
                )
            ],
        )
        self._confirm_button = ft.FilledButton(
            "Confirmar pedido",
            visible=False,
            style=ft.ButtonStyle(color=COLORS["text"], bgcolor=COLORS["primary"]),
            on_click=lambda e: self._confirm_selected_order(),
        )
        self._cancel_button = ft.FilledButton(
            "Cancelar pedido",
            visible=False,
            style=ft.ButtonStyle(color=COLORS["surface"], bgcolor=COLORS["error"]),
            on_click=lambda e: self._cancel_selected_order(),
        )

        right_column = ft.Container(
            width=320,
            padding=16,
            border_radius=12,
            bgcolor=COLORS["surface"],
            content=ft.Column(
                spacing=12,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Text(
                        "Detalles del pedido",
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        color=COLORS["text"],
                    ),
                    ft.Divider(color=COLORS["accent"]),
                    self._detail,
                    self._confirm_button,
                    self._cancel_button,
                ],
            ),
        )

        self.controls = [left_column, right_column]

    def _fill_list(self):
        orders = self._order_controller.get_orders(
            self._status.value, self._search.value or ""
        )
        self._list.controls = list(
            reversed([self._order_row(order) for order in orders])
        )
        self._empty.visible = not orders

    def _apply_filters(self):
        self._fill_list()
        self.update()

    def _order_row(self, order):
        return ft.Container(
            padding=12,
            border_radius=8,
            bgcolor=COLORS["surface"],
            ink=True,
            on_click=lambda e: self._select_order(order),
            content=ft.Row(
                [
                    ft.Text(
                        order.number, weight=ft.FontWeight.BOLD, color=COLORS["text"]
                    ),
                    ft.Text(order.client, expand=True, color=COLORS["text"]),
                    ft.Text(order.date, color=COLORS["accent"]),
                    ft.Text(money(order.total_price), color=COLORS["text"]),
                    ft.Text(order.status, color=COLORS["accent"]),
                ],
                spacing=16,
            ),
        )

    def _select_order(self, order):
        self._detail.controls = [
            ft.Text(
                f"#{order.id} · {order.client}",
                weight=ft.FontWeight.BOLD,
                color=COLORS["text"],
            ),
            ft.Text(f"{order.date} · {order.status}", color=COLORS["accent"]),
            ft.Divider(color=COLORS["accent"]),
        ]

        for line in order.lines:
            variant = f" {line.variant}" if line.variant else ""
            self._detail.controls.append(
                ft.Text(
                    f"{line.quantity}x {line.name}{variant}  {money(line.total_price)}",
                    color=COLORS["text"],
                )
            )
            for extra, quantity in line.extras.items():
                self._detail.controls.append(
                    ft.Text(
                        f"    + {quantity} {extra}", size=12, color=COLORS["accent"]
                    )
                )

        self._detail.controls += [
            ft.Text(f"Notas: {order.notes or '-'}", color=COLORS["text"]),
            ft.Text(
                f"Total: {money(order.total_price)}",
                size=20,
                weight=ft.FontWeight.BOLD,
                color=COLORS["text"],
            ),
        ]
        self._selected = order
        self._confirm_button.visible = order.status == "Pendiente"
        self._cancel_button.visible = order.status != "Cancelado"
        self.update()

    def _confirm_selected_order(self):
        self._run(self._order_controller.confirm_order, self._selected.id)

    def _cancel_selected_order(self):
        self._run(self._order_controller.cancel_order, self._selected.id)

    def _run(self, action, order_id):
        try:
            action(order_id)
        except BusinessError as err:
            self.page.show_dialog(
                ft.SnackBar(ft.Text(str(err)), duration=5000, bgcolor=COLORS["text"])
            )
            return
        self._refresh()

    def _refresh(self):
        self._fill_list()
        self._select_order(self._selected)  # redibuja el detalle y hace update
