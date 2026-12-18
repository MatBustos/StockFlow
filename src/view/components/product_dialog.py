import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import money
from src.utils.exceptions import BusinessError


class ProductDialog(ft.AlertDialog):
    """Selector estilo McDonald's: se recorre el árbol paso a paso con cards.

    Burger Cheese → Grand → Doble → (extras) → Agregar.
    Si una opción no tiene insumos suficientes se muestra "SIN STOCK" y bloquea.
    Si el precio es 0 aparece "PRECIO ESPECIAL" y se tipea el precio al vender.
    """

    def __init__(self, product, extras, availability, on_add):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._product = product
        self._extras = [e for e in extras if e.id in product.extra_ids]
        self._availability = availability
        self._on_add = on_add
        self._path = []  # opciones intermedias elegidas
        self._leaf = None  # opción final elegida
        self._chosen = {}  # {extra: cantidad}

        self._body = ft.Column(tight=True, spacing=12, scroll=ft.ScrollMode.AUTO)
        self._special_price = ft.TextField(
            label="Precio especial ($)",
            value="",
            width=180,
            color=COLORS["text"],
        )
        self._error = ft.Text(color=COLORS["error"], visible=False)
        self._add_button = ft.FilledButton(
            "Agregar",
            style=ft.ButtonStyle(color=COLORS["text"], bgcolor=COLORS["primary"]),
            on_click=lambda e: self._add(),
        )

        self.title = ft.Text(product.name, size=20, color=COLORS["text"])
        self.content = ft.Container(width=480, content=self._body)
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            self._add_button,
        ]
        self._refresh()

    # ------------------------------------------------------------------
    # Navegación del árbol
    # ------------------------------------------------------------------
    def _current_options(self):
        return self._path[-1].children if self._path else self._product.options

    def _select(self, option):
        available, problems = self._availability(option)
        if not available:
            self.page.show_dialog(
                ft.SnackBar(
                    ft.Text(f"No se puede usar esta opción: {'; '.join(problems)}"),
                    bgcolor=COLORS["error"],
                )
            )
            return
        self._error.visible = False
        if option.is_leaf:
            self._leaf = option
        else:
            self._path.append(option)
        self._refresh()
        self.update()

    def _back(self):
        if self._leaf is not None:
            self._leaf = None
        elif self._path:
            self._path.pop()
        self._error.visible = False
        self._refresh()
        self.update()

    def _label(self):
        return " / ".join(n.name for n in [*self._path, self._leaf] if n)

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    def _refresh(self):
        self._body.controls = [self._breadcrumb()]
        if self._leaf is None:
            self._body.controls.append(self._options_grid())
            self._add_button.visible = False
        else:
            self._body.controls += self._extras_rows()
            self._add_button.visible = True
        self._body.controls.append(self._error)
        self._add_button.content = f"Agregar {money(self._unit_price())}"

    def _breadcrumb(self):
        steps = [n.name for n in self._path] + ([self._leaf.name] if self._leaf else [])
        row = [
            ft.Text(
                " / ".join(steps) or self._product.name,
                expand=True,
                size=15,
                weight=ft.FontWeight.BOLD,
                color=COLORS["text"],
            )
        ]
        if steps:
            row.append(
                ft.TextButton(
                    "Volver", icon=ft.Icons.ARROW_BACK, on_click=lambda e: self._back()
                )
            )
        return ft.Row(row, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _options_grid(self):
        return ft.Row(
            wrap=True,
            spacing=12,
            run_spacing=12,
            controls=[self._option_card(option) for option in self._current_options()],
        )

    def _option_card(self, option):
        available, problems = self._availability(option)
        is_leaf = option.is_leaf

        if not available:
            pill, pill_bg, pill_fg = (
                "NO DISPONIBLE",
                COLORS["error"],
                COLORS["surface"],
            )
            icon = ft.Icons.BLOCK
        elif is_leaf and option.price == 0:
            pill, pill_bg, pill_fg = (
                "PRECIO ESPECIAL",
                COLORS["secondary"],
                COLORS["surface"],
            )
            icon = ft.Icons.LUNCH_DINING
        elif is_leaf:
            pill = money(option.price)
            pill_bg, pill_fg = COLORS["primary"], COLORS["text"]
            icon = ft.Icons.LUNCH_DINING
        else:
            count = len(option.leaves)
            pill = f"{count} opción" if count == 1 else f"{count} opciones"
            pill_bg, pill_fg = COLORS["background"], COLORS["text"]
            icon = ft.Icons.CHEVRON_RIGHT

        return ft.Container(
            width=214,
            padding=16,
            border_radius=16,
            bgcolor=COLORS["surface"],
            opacity=1 if available else 0.75,
            shadow=ft.BoxShadow(
                blur_radius=10, color="#22000000", offset=ft.Offset(0, 4)
            ),
            ink=True,
            on_click=lambda e, option=option: self._select(option),
            tooltip="; ".join(problems) if problems else None,
            content=ft.Column(
                [
                    ft.Container(
                        width=64,
                        height=64,
                        border_radius=32,
                        bgcolor=COLORS["text"],
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(icon, color=COLORS["primary"], size=32),
                    ),
                    ft.Text(
                        option.name,
                        size=17,
                        weight=ft.FontWeight.BOLD,
                        color=COLORS["text"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Container(
                        padding=7,
                        border_radius=20,
                        bgcolor=pill_bg,
                        content=ft.Text(
                            pill,
                            size=14,
                            weight=ft.FontWeight.BOLD,
                            color=pill_fg,
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
        )

    def _extras_rows(self):
        rows = []
        if self._leaf.price == 0:
            rows.append(self._special_price)
        if not self._extras:
            rows.append(
                ft.Text("Sin extras disponibles.", size=24, color=COLORS["accent"])
            )
            return rows

        by_category = {}
        for extra in self._extras:
            by_category.setdefault(extra.category or "Otros", []).append(extra)
        for category, items in by_category.items():
            rows.append(
                ft.Text(
                    category.upper(),
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=COLORS["accent"],
                )
            )
            rows.extend(self._extra_row(extra) for extra in items)
        return rows

    def _extra_row(self, extra):
        available, problems = self._availability(extra)
        price = "PRECIO ESPECIAL" if extra.price == 0 else money(extra.price)
        text = (
            f"{extra.name} ({price})"
            if available
            else f"{extra.name} · {'; '.join(problems)}"
        )
        return ft.Row(
            [
                ft.Text(text, expand=True, color=COLORS["text"] if available else COLORS["accent"], size=17 if available else 13),
                ft.IconButton(
                    ft.Icons.REMOVE,
                    visible=available,
                    on_click=lambda e, extra=extra: self._change_extra(extra, -1),
                ),
                ft.Text(
                    str(self._chosen.get(extra.name, 0)),
                    size=15,
                    visible=available,
                    color=COLORS["text"],
                ),
                ft.IconButton(
                    ft.Icons.ADD,
                    visible=available,
                    on_click=lambda e, extra=extra: self._change_extra(extra, 1),
                ),
            ]
        )

    # ------------------------------------------------------------------
    # Extras y precio
    # ------------------------------------------------------------------
    def _change_extra(self, extra, delta):
        quantity = self._chosen.get(extra.name, 0) + delta
        if quantity > 0:
            self._chosen[extra.name] = quantity
        else:
            self._chosen.pop(extra.name, None)
        self._refresh()
        self.update()

    def _unit_price(self):
        if self._leaf is None:
            return 0
        if self._leaf.price == 0:
            try:
                total = float(str(self._special_price.value).replace(",", ".") or 0)
            except ValueError:
                total = 0
        else:
            total = self._leaf.price
        for extra in self._extras:
            total += extra.price * self._chosen.get(extra.name, 0)
        return total

    def _add(self):
        if self._leaf.price == 0 and self._unit_price() <= 0:
            self._error.value = "Ingresá el precio especial."
            self._error.visible = True
            self.update()
            return
        try:
            self._on_add(
                self._product.name,
                self._label(),
                self._chosen,
                self._unit_price(),
            )
        except BusinessError as err:
            self._error.value = str(err)
            self._error.visible = True
            self.update()
            return
        self.page.pop_dialog()
