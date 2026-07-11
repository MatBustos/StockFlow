import flet as ft
from database.db_manager import DatabaseManager
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository
from repositories.category_repo import CategoryRepository
from repositories.expense_repo import ExpenseRepository
from services.product_service import ProductService
from services.order_service import OrderService
from services.balance_service import BalanceService
from services.report_service import ReportService
from gui.flet_dashboard import DashboardView
from gui.flet_products import ProductsView
from gui.flet_inventory import InventoryView
from gui.flet_orders import NewOrderView, OrderHistoryView
from gui.flet_reports import ReportsView
from gui.flet_balance import BalanceView
from gui.flet_widgets import COLORS, SUBTLE_SHADOW, confirm_dialog
import os

_ICON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures", "buho.ico")

NAV_ITEMS = [
    ("Panel", "DASHBOARD"),
    ("Productos", "INVENTORY_2"),
    ("Inventario", "WAREHOUSE"),
    ("Nuevo Pedido", "ADD_SHOPPING_CART"),
    ("Historial", "RECEIPT_LONG"),
    ("Informes", "ASSESSMENT"),
    ("Balance", "ACCOUNT_BALANCE"),
]

NAV_SECTIONS = [
    ("Principal", ["Panel"]),
    ("Operaciones", ["Productos", "Inventario", "Nuevo Pedido"]),
    ("Consultas", ["Historial", "Informes", "Balance"]),
]


class StockFlowApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self._current = "panel"
        self._views = {}
        self._nav_data = []

        page.title = "StockFlow - Inventario y Pedidos"
        page.theme_mode = ft.ThemeMode.DARK
        page.theme = ft.Theme(color_scheme_seed="#6366F1")
        page.window.width = 1280
        page.window.height = 800
        page.window.min_width = 960
        page.window.min_height = 600
        page.window.maximized = True
        page.window.icon = _ICON_PATH
        page.padding = 0
        page.bgcolor = COLORS["bg"]

        def _on_keyboard(e: ft.KeyboardEvent):
            if e.ctrl and e.key == "N":
                self._show_view("nuevo_pedido")
            elif e.ctrl and e.key == "B":
                self._show_view("productos")
                page.update()
                v = self._views.get("productos")
                if v and hasattr(v, "_search"):
                    v._search.focus()
                    page.update()

        page.on_keyboard_event = _on_keyboard

        splash = ft.Container(
            content=ft.Column([
                ft.Image(src=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures", "buho.png"), width=80, height=80),
                ft.Text("StockFlow", size=32, weight=ft.FontWeight.BOLD,
                        color=COLORS["primary"]),
                ft.Text("Cargando...", size=14, color=COLORS["text_secondary"]),
                ft.ProgressBar(width=200, color=COLORS["primary"],
                               bgcolor=COLORS["surface"]),
            ], spacing=16, alignment=ft.MainAxisAlignment.CENTER,
               horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            expand=True,
            bgcolor=COLORS["bg"],
        )
        page.add(splash)
        page.update()

        import asyncio

        async def _finish_loading():
            await asyncio.sleep(1.0)
            self.db = DatabaseManager("stockflow.db")
            self.db.initialize_schema()
            self.product_repo = ProductRepository(self.db)
            self.order_repo = OrderRepository(self.db)
            self.category_repo = CategoryRepository(self.db)
            self.expense_repo = ExpenseRepository(self.db)
            self.product_service = ProductService(self.product_repo, self.category_repo)
            self.order_service = OrderService(self.order_repo, self.product_repo)
            self.balance_service = BalanceService(self.expense_repo, self.order_repo)
            self.report_service = ReportService(self.product_service, self.order_service)
            self._build_ui()
            page.clean()
            self._page_add_ui()
            self._show_view("panel")

        page.run_task(_finish_loading)

    def _build_ui(self):
        self._status = ft.Text("", size=12, color=COLORS["text_secondary"])

        self._logo = ft.Container(
            content=ft.Row([
                ft.Image(src=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures", "buho.png"), width=30, height=30),
                ft.Column([
                    ft.Text("StockFlow", size=22, weight=ft.FontWeight.BOLD,
                            color=COLORS["primary"]),
                    ft.Text("Control de Inventario", size=11,
                            color=COLORS["text_secondary"]),
                ], spacing=2),
            ], spacing=12),
            padding=ft.Padding(20, 28, 20, 20),
            on_click=lambda e: self._show_view("panel"),
        )

        nav_col = ft.Column(spacing=2)

        for section_title, item_labels in NAV_SECTIONS:
            nav_col.controls.append(
                ft.Container(
                    content=ft.Text(section_title, size=10,
                                    color=COLORS["text_secondary"],
                                    weight=ft.FontWeight.BOLD),
                    padding=ft.Padding(20, 16, 20, 6),
                )
            )
            for item_label in item_labels:
                for label, icon_name in NAV_ITEMS:
                    if label == item_label:
                        key = label.lower().replace(" ", "_").replace("ñ", "n")
                        icon = getattr(ft.Icons, icon_name, ft.Icons.CIRCLE)
                        icon_widget = ft.Icon(icon, size=20,
                                              color=COLORS["text_secondary"])
                        text_widget = ft.Text(label, size=13,
                                              color=COLORS["text_secondary"])
                        btn = ft.TextButton(
                            content=ft.Row([icon_widget, text_widget], spacing=12),
                            on_click=lambda e, k=key: self._show_view(k),
                            style=ft.ButtonStyle(
                                padding=ft.Padding(16, 12, 16, 12),
                                shape=ft.RoundedRectangleBorder(radius=10),
                                overlay_color={"": COLORS["hover"]},
                            ),
                        )
                        nav_col.controls.append(
                            ft.Container(content=btn, padding=ft.Padding(8, 0, 8, 0))
                        )
                        self._nav_data.append({
                            "key": key, "btn": btn,
                            "icon": icon_widget, "text": text_widget,
                        })
                        break

        sidebar = ft.Container(
            width=230,
            bgcolor=COLORS["surface"],
            padding=ft.Padding(0, 0, 0, 0),
            content=ft.Column([
                self._logo,
                ft.Divider(color=COLORS["border"], height=1),
                nav_col,
                ft.Container(expand=True),
                ft.Divider(color=COLORS["border"], height=1),
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.CIRCLE, size=6, color=COLORS["success"]),
                        ft.Text("v1.0.0", size=11, color=COLORS["text_secondary"]),
                    ], spacing=8),
                    padding=ft.Padding(20, 14, 20, 14),
                ),
            ]),
        )

        self._switcher = ft.AnimatedSwitcher(
            content=ft.Container(expand=True, bgcolor=COLORS["bg"]),
            transition=ft.AnimatedSwitcherTransition.FADE,
            duration=120,
            switch_in_curve=ft.AnimationCurve.EASE_OUT,
            switch_out_curve=ft.AnimationCurve.EASE_OUT,
            expand=True,
        )

        self._sidebar = sidebar

    def _page_add_ui(self):
        page = self.page
        page.add(
            ft.Column([
                ft.Row([
                    self._sidebar,
                    ft.VerticalDivider(width=1, color=COLORS["border"]),
                    self._switcher,
                ], expand=True),
                ft.Container(
                    content=ft.Row([
                        ft.Text(" ", size=8),
                        self._status,
                        ft.Container(expand=True),
                        ft.Text("StockFlow", size=11, color=COLORS["text_secondary"]),
                        ft.Text(" ", size=8),
                    ]),
                    bgcolor=COLORS["surface"],
                    padding=ft.Padding(24, 10, 24, 10),
                    border=ft.Border(top=ft.BorderSide(1, COLORS["border"])),
                ),
            ], spacing=0, expand=True),
        )

    def _update_nav_active(self, active_key):
        for d in self._nav_data:
            is_active = d["key"] == active_key
            color = COLORS["primary"] if is_active else COLORS["text_secondary"]
            bg = COLORS["sidebar"] if is_active else "transparent"
            d["btn"].style = ft.ButtonStyle(
                bgcolor={"": bg},
                color={"": color},
                shape=ft.RoundedRectangleBorder(radius=10),
                padding=ft.Padding(16, 12, 16, 12),
                overlay_color={"": COLORS["hover"]},
            )
            d["icon"].color = color
            d["text"].color = color
        self.page.update()

    def _show_view(self, key):
        views_map = {
            "panel": (DashboardView, "Panel Principal"),
            "productos": (ProductsView, "Productos"),
            "inventario": (InventoryView, "Inventario"),
            "nuevo_pedido": (NewOrderView, "Nuevo Pedido"),
            "historial": (OrderHistoryView, "Historial de Pedidos"),
            "informes": (ReportsView, "Informes"),
            "balance": (BalanceView, "Balance"),
        }
        if key not in views_map:
            return

        if self._current == "inventario" and key != "inventario":
            inv = self._views.get("inventario")
            if inv and hasattr(inv, 'flush_sync'):
                inv.flush_sync()

        if self._current == "nuevo_pedido" and key != "nuevo_pedido":
            view = self._views.get("nuevo_pedido")
            if view and hasattr(view, 'has_items') and view.has_items():
                def _leave():
                    view._clear()
                    self._do_show_view(key, views_map)
                confirm_dialog(self.page, "Carrito activo",
                               "Si sales, el carrito se borrara y los productos volveran a su stock original.",
                               _leave)
                return

        self._do_show_view(key, views_map)

    def _do_show_view(self, key, views_map):
        if key not in self._views:
            cls, name = views_map[key]
            self._views[key] = cls(app=self, page=self.page)

        _, name = views_map[key]
        self._switcher.content = ft.Container(
            content=self._views[key],
            expand=True, bgcolor=COLORS["bg"],
            padding=ft.Padding(30, 25, 30, 25),
        )
        self._status.value = name
        self._current = key
        self._update_nav_active(key)
        self.page.update()

        if key == "nuevo_pedido":
            self._views[key].refresh_products()
        elif key == "historial":
            self._views[key].refresh_data()
        elif key == "panel":
            self._views[key].refresh()

    def _show_panel(self, e=None): self._show_view("panel")
    def _show_products(self, e=None): self._show_view("productos")
    def _show_inventory(self, e=None): self._show_view("inventario")
    def _show_new_order(self, e=None): self._show_view("nuevo_pedido")
    def _show_orders(self, e=None): self._show_view("historial")
    def _show_reports(self, e=None): self._show_view("informes")
    def _show_balance(self, e=None): self._show_view("balance")
