import flet as ft

from src.config.theme import COLORS

DISABLED_GREY = "#BDBDBD"


def save_button(on_click, label="Guardar"):
    """Botón de guardar: amarillo del tema cuando se puede usar, gris cuando no."""
    return ft.FilledButton(
        label,
        style=ft.ButtonStyle(bgcolor=DISABLED_GREY, color=COLORS["surface"]),
        on_click=on_click,
    )


def refresh_save_button(button, valid):
    """Cambia el color del botón según si se puede guardar o no.

    Flet no atenúa un botón al que se le fijó el color a mano: hay que
    cambiarlo según el estado.
    """
    button.disabled = not valid
    button.style = (
        ft.ButtonStyle(bgcolor=COLORS["primary"], color=COLORS["text"])
        if valid
        else ft.ButtonStyle(bgcolor=DISABLED_GREY, color=COLORS["surface"])
    )
