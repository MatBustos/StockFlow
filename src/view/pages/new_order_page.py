import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import money
from src.model.order_model import CartLine
from src.utils.exceptions import BusinessError
from src.view.components.product_dialog import ProductDialog
from src.view.components.promo_dialog import PromoDialog


class NewOrderPage(ft.Row):
    def __init__(
        self,
        products,
        extras,
        promos,
        availability,
        promo_total,
        on_confirm=None,
    ):
        super().__init__(
            expand=True, spacing=20, vertical_alignment=ft.CrossAxisAlignment.STRETCH
        )
        self._extras = extras
        self._promos = promos
        self._availability = availability
        self._promo_total = promo_total
        self._on_confirm = on_confirm
        self._cart = {}  # {clave: CartLine}

        self._lines = ft.ListView(expand=True, spacing=8)
        self._total = ft.Text(size=22, weight=ft.FontWeight.BOLD, color=COLORS["text"])
        self._client = ft.TextField(label="Cliente", color=COLORS["text"])
        self._notes = ft.TextField(label="Notas", color=COLORS["text"])
        self._button_confirm = ft.FilledButton(
            "Confirmar pedido",
            style=ft.ButtonStyle(color=COLORS["text"], bgcolor=COLORS["primary"]),
            on_click=lambda e: self._confirm_order(),
        )

        menu = ft.Column(
            expand=True,
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            controls=self._menu_sections(products),
        )
        panel = ft.Container(
            width=320,
            padding=16,
            border_radius=12,
            bgcolor=COLORS["surface"],
            content=ft.Column(
                [
                    ft.Text(
                        "Nuevo pedido",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=COLORS["text"],
                    ),
                    ft.Divider(color=COLORS["accent"]),
                    self._lines,
                    self._total,
                    self._client,
                    self._notes,
                    self._button_confirm,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
        )

        self.controls = [menu, panel]
        self._refresh_cart()

    # ------------------------------------------------------------------
    # Menú agrupado por categoría
    # ------------------------------------------------------------------
    def _menu_sections(self, products):
        sections = []
        if self._promos:
            sections.append(
                ft.Row(
                    [
                        ft.FilledButton(
                            "Seleccionar Promo",
                            icon=ft.Icons.LOCAL_OFFER,
                            style=ft.ButtonStyle(
                                color=COLORS["text"], bgcolor=COLORS["secondary"]
                            ),
                            on_click=lambda e: self._select_promo(),
                        )
                    ]
                )
            )
        by_category = {}
        for product in products:
            by_category.setdefault(product.category or "Otros", []).append(product)
        for category, items in by_category.items():
            sections.append(
                ft.Text(
                    category.upper(),
                    size=14,
                    weight=ft.FontWeight.BOLD,
                    color=COLORS["accent"],
                )
            )
            sections.append(
                ft.Row(
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                    controls=[self._product_card(p) for p in items],
                )
            )
        return sections

    def _product_card(self, product):
        available, missing = self._availability(product)
        price = product.min_price
        leaves = product.leaves
        if not available:
            label, pill_bg, pill_fg = (
                "NO DISPONIBLE",
                COLORS["error"],
                COLORS["surface"],
            )
        elif price == 0:
            label, pill_bg, pill_fg = (
                "PRECIO ESPECIAL",
                COLORS["secondary"],
                COLORS["surface"],
            )
        elif len(leaves) > 1:
            label, pill_bg, pill_fg = (
                f"Desde {money(price)}",
                COLORS["primary"],
                COLORS["text"],
            )
        else:
            label, pill_bg, pill_fg = (
                money(price),
                COLORS["primary"],
                COLORS["text"],
            )
        return ft.Container(
            width=210,
            padding=14,
            border_radius=16,
            bgcolor=COLORS["surface"],
            opacity=1 if available else 0.75,
            shadow=ft.BoxShadow(
                blur_radius=10, color="#22000000", offset=ft.Offset(0, 4)
            ),
            ink=True,
            on_click=lambda e, product=product: self._select_product(product),
            tooltip="; ".join(missing) if missing else None,
            content=ft.Column(
                [
                    ft.Container(
                        width=64,
                        height=64,
                        border_radius=32,
                        bgcolor=COLORS["text"],
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(
                            ft.Icons.LUNCH_DINING, color=COLORS["primary"], size=34
                        ),
                    ),
                    ft.Text(
                        product.name,
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        color=COLORS["text"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Container(
                        padding=8,
                        border_radius=20,
                        bgcolor=pill_bg,
                        content=ft.Text(
                            label, weight=ft.FontWeight.BOLD, color=pill_fg
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
        )

    # ------------------------------------------------------------------
    # Selección
    # ------------------------------------------------------------------
    def _select_product(self, product):
        available, problems = self._availability(product)
        if not available:
            self._alert(f"No se puede usar este producto: {'; '.join(problems)}")
            return
        if len(product.leaves) > 1 or product.extra_ids:
            self.page.show_dialog(
                ProductDialog(product, self._extras, self._availability, self._add_item)
            )
        else:
            leaf = product.leaves[0]
            self._add_item(product.name, leaf.name, {}, leaf.price)

    def _alert(self, message):
        self.page.show_dialog(
            ft.SnackBar(ft.Text(message), bgcolor=COLORS["error"])
        )

    def _select_promo(self):
        self.page.show_dialog(
            PromoDialog(self._promos, self._promo_total, self._add_promo)
        )

    def _add_promo(self, promo):
        key = ("promo", promo.id)
        if key in self._cart:
            self._cart[key].quantity += 1
        else:
            self._cart[key] = CartLine(
                name=promo.name,
                variant="Promo",
                extras={},
                unit_price=promo.price,
                quantity=1,
                bundle=[dict(item) for item in promo.items],
            )
        self._refresh_cart()
        self.update()

    def _add_item(self, name, variant, extras, price):
        key = (name, variant, tuple(sorted(extras.items())))
        if key in self._cart:
            self._cart[key].quantity += 1
        else:
            self._cart[key] = CartLine(
                name=name,
                variant=variant,
                extras=dict(extras),
                unit_price=price,
            )
        self._refresh_cart()
        self.update()

    def _change_quantity(self, key, delta):
        line = self._cart[key]
        line.quantity += delta
        if line.quantity <= 0:
            del self._cart[key]
        self._refresh_cart()
        self.update()

    # ------------------------------------------------------------------
    # Carrito
    # ------------------------------------------------------------------
    @staticmethod
    def _description(line):
        return f"{line.name} {line.variant}".strip()

    @staticmethod
    def _detail(line):
        return ", ".join(f"+{q} {n}" for n, q in sorted(line.extras.items()))

    def _line_item(self, key, line):
        return ft.Column(
            [
                ft.Text(
                    self._description(line),
                    weight=ft.FontWeight.BOLD,
                    color=COLORS["text"],
                ),
                ft.Text(
                    self._detail(line),
                    size=12,
                    color=COLORS["accent"],
                    visible=bool(line.extras),
                ),
                ft.Row(
                    [
                        ft.IconButton(
                            ft.Icons.REMOVE,
                            on_click=lambda e: self._change_quantity(key, -1),
                        ),
                        ft.Text(str(line.quantity), color=COLORS["text"]),
                        ft.IconButton(
                            ft.Icons.ADD,
                            on_click=lambda e: self._change_quantity(key, 1),
                        ),
                        ft.Text(
                            money(line.total_price),
                            color=COLORS["text"],
                        ),
                    ]
                ),
            ],
            spacing=2,
        )

    def _refresh_cart(self):
        self._lines.controls = [
            self._line_item(key, line) for key, line in self._cart.items()
        ]
        total = sum(line.total_price for line in self._cart.values())
        self._total.value = f"Total: {money(total)}"
        self._button_confirm.disabled = not self._cart

    # ------------------------------------------------------------------
    # Confirmación
    # ------------------------------------------------------------------
    def _confirm_order(self):
        if not self._on_confirm or self._button_confirm.disabled:
            return
        if not self._client.value.strip():
            self._ask_without_client()
            return
        self._submit_order()

    def _ask_without_client(self):
        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                bgcolor=COLORS["surface"],
                title=ft.Text("Cliente sin nombre"),
                content=ft.Text("El cliente no tiene nombre. ¿Deseas continuar?"),
                actions=[
                    ft.TextButton(
                        "Cancelar",
                        style=ft.ButtonStyle(
                            color=COLORS["text"], bgcolor=COLORS["secondary"]
                        ),
                        on_click=lambda e: self.page.pop_dialog(),
                    ),
                    ft.FilledButton(
                        "Continuar",
                        style=ft.ButtonStyle(
                            color=COLORS["text"], bgcolor=COLORS["primary"]
                        ),
                        on_click=lambda e: self._continue_without_client(),
                    ),
                ],
            )
        )

    def _continue_without_client(self):
        self.page.pop_dialog()
        self._submit_order()

    def _submit_order(self):
        self._button_confirm.disabled = True
        try:
            self._on_confirm(dict(self._cart), self._client.value, self._notes.value)
            self.page.show_dialog(
                ft.SnackBar(ft.Text("Pedido confirmado"), bgcolor=COLORS["primary"])
            )
        except BusinessError as err:
            self._refresh_cart()
            self.update()
            self.page.show_dialog(
                ft.SnackBar(ft.Text(str(err)), bgcolor=COLORS["error"])
            )
            return
        self._cart.clear()
        self._client.value = ""
        self._notes.value = ""
        self._refresh_cart()
        self.update()
