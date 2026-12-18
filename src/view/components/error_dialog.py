import flet as ft

from src.config.theme import COLORS


def show_error(page, message, title="No se pudo guardar"):
    """Aviso de error como diálogo modal, en vez de un label chiquito."""
    page.show_dialog(
        ft.AlertDialog(
            modal=True,
            bgcolor=COLORS["surface"],
            title=ft.Text(title, color=COLORS["text"]),
            content=ft.Text(message, color=COLORS["text"]),
            actions=[
                ft.FilledButton(
                    "Entendido",
                    style=ft.ButtonStyle(
                        bgcolor=COLORS["error"], color=COLORS["surface"]
                    ),
                    on_click=lambda e: page.pop_dialog(),
                )
            ],
        )
    )
