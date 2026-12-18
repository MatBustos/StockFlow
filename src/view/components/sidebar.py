import flet as ft

from src.config.theme import COLORS

SECCIONES = {
    "Principal": [("inicio", "Inicio", ft.Icons.HOME)],
    "Ventas": [
        ("nuevo_pedido", "Nuevo Pedido", ft.Icons.ADD_SHOPPING_CART),
        ("pedidos", "Pedidos", ft.Icons.RECEIPT_LONG),
    ],
    "Cocina": [
        ("menu", "Menú", ft.Icons.FASTFOOD),
        ("insumos", "Insumos", ft.Icons.INBOX),
        ("inventario", "Inventario", ft.Icons.STORE),
    ],
    "Reportes": [
        ("informes", "Informes", ft.Icons.ASSESSMENT_OUTLINED),
    ],
}


class Sidebar(ft.Container):
    def __init__(self, on_navigate):
        super().__init__(
            width=230,
            padding=12,
            bgcolor=COLORS["text"],
        )

        self._on_navigate = on_navigate
        self._active = "inicio"
        self._build_sidebar()

    def _build_sidebar(self):
        list_controls = [
            ft.Row(
                [
                    ft.Image(
                        src="icon.png", width=30, height=30, fit=ft.BoxFit.CONTAIN
                    ),
                    ft.Text(
                        "StockFlow",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=COLORS["primary"],
                    ),
                ]
            ),
            ft.Text("Gestión de stock y ventas", size=13, color=COLORS["background"]),
            ft.Divider(color=COLORS["accent"], thickness=1, height=20),
        ]
        for title, items in SECCIONES.items():
            list_controls.append(
                ft.Text(
                    title.upper(),
                    size=11,
                    color=COLORS["secondary"],
                    weight=ft.FontWeight.BOLD,
                ),
            )
            list_controls += [self._build_item(*item) for item in items]
        self.content = ft.Column(
            controls=list_controls,
            spacing=6,
            alignment=ft.MainAxisAlignment.START,
            scroll=ft.ScrollMode.AUTO,
        )

    def _build_item(self, key, text, icon):
        is_active = key == self._active
        color = COLORS["text"] if is_active else COLORS["background"]
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(icon, color=color),
                    ft.Text(text, color=color),
                ],
            ),
            padding=8,
            border_radius=8,
            bgcolor=COLORS["primary"] if is_active else None,
            ink=True,
            ink_color=COLORS["primary"],
            on_click=lambda e: self._select(key),
        )

    def _select(self, key):
        self._active = key
        self._build_sidebar()
        self.update()
        self._on_navigate(key)
