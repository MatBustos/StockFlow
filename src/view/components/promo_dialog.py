import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import money


class PromoDialog(ft.AlertDialog):
    """Apartado "Seleccionar Promo": el precio de la promo manda sobre la suma."""

    def __init__(self, promos, promo_total, on_add):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._promos = promos
        self._promo_total = promo_total
        self._on_add = on_add

        self.title = ft.Text("Seleccionar Promo", color=COLORS["text"])
        self.content = ft.Container(
            width=520,
            content=ft.Column(
                [
                    ft.Row(
                        wrap=True,
                        spacing=12,
                        run_spacing=12,
                        controls=[self._promo_card(p) for p in promos],
                    )
                ],
                scroll=ft.ScrollMode.AUTO,
                height=360,
                tight=True,
            ),
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog())
        ]

    def _promo_card(self, promo):
        before = self._promo_total(promo.items)
        items = " · ".join(
            f"{item['quantity']}x {item['variant']}" for item in promo.items
        )
        return ft.Container(
            width=240,
            padding=16,
            border_radius=16,
            bgcolor=COLORS["surface"],
            shadow=ft.BoxShadow(
                blur_radius=10, color="#22000000", offset=ft.Offset(0, 4)
            ),
            ink=True,
            on_click=lambda e, promo=promo: self._add(promo),
            content=ft.Column(
                [
                    ft.Container(
                        padding=6,
                        border_radius=20,
                        bgcolor=COLORS["secondary"],
                        content=ft.Text(
                            "PROMO",
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["surface"],
                        ),
                    ),
                    ft.Text(
                        promo.name,
                        size=17,
                        weight=ft.FontWeight.BOLD,
                        color=COLORS["text"],
                    ),
                    ft.Text(items, size=12, color=COLORS["accent"]),
                    ft.Row(
                        [
                            ft.Text(
                                f"antes {money(before)}",
                                size=13,
                                color=COLORS["accent"],
                            ),
                            ft.Text(
                                money(promo.price),
                                size=18,
                                weight=ft.FontWeight.BOLD,
                                color=COLORS["text"],
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ],
                spacing=8,
            ),
        )

    def _add(self, promo):
        self._on_add(promo)
        self.page.pop_dialog()
