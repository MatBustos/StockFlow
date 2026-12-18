import flet as ft

from src.config.theme import COLORS


class ReportsPage(ft.Column):
    """Pantalla de Informes: se define e implementa al final del proyecto (D13)."""

    def __init__(self):
        super().__init__(expand=True, spacing=16)

        self.controls = [
            ft.Text(
                "Informes", size=24, weight=ft.FontWeight.BOLD, color=COLORS["text"]
            ),
            ft.Container(
                padding=32,
                border_radius=12,
                bgcolor=COLORS["surface"],
                content=ft.Column(
                    [
                        ft.Icon(
                            ft.Icons.ASSESSMENT_OUTLINED,
                            size=48,
                            color=COLORS["accent"],
                        ),
                        ft.Text(
                            "Próximamente",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["text"],
                        ),
                        ft.Text(
                            "Se define al final del proyecto.",
                            color=COLORS["accent"],
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                ),
            ),
        ]
