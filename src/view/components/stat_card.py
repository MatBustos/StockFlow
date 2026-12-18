import flet as ft

from src.config.theme import COLORS


class StatCard(ft.Container):
    def __init__(self, title, value, icon, color):
        super().__init__(
            expand=True,
            padding=16,
            border_radius=12,
            bgcolor=COLORS["surface"],
            border=ft.Border(top=ft.BorderSide(4, color)),
        )
        self.content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(title, size=13, color=COLORS["accent"]),
                        ft.Icon(icon, color=color),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Text(
                    str(value), size=28, weight=ft.FontWeight.BOLD, color=COLORS["text"]
                ),
            ],
            tight=True,
        )
