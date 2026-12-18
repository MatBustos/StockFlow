import flet as ft

from src.config.theme import COLORS


def configure_window(page: ft.Page):

    # Configuración de la ventana
    page.window.icon = "icon.ico"
    page.title = "StockFlow"
    page.window.maximized = True
    page.window.bgcolor = COLORS["background"]

    # Configuración de la página
    page.bgcolor = COLORS["background"]
    page.theme = ft.Theme(color_scheme_seed=COLORS["primary"])
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.spacing = 0
