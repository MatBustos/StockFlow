import customtkinter as ctk
from typing import Optional
import tkinter as tk

from database.db_manager import DatabaseManager
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository
from repositories.category_repo import CategoryRepository
from repositories.expense_repo import ExpenseRepository
from services.product_service import ProductService
from services.order_service import OrderService
from services.balance_service import BalanceService
from services.report_service import ReportService
from utils.constants import (
    APP_NAME, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT,
    MIN_WIDTH, MIN_HEIGHT, COLORS, FONTS,
)
from gui.main_dashboard import MainDashboard
from gui.product_frames import ProductListFrame
from gui.inventory_frame import InventoryFrame
from gui.order_frames import OrderCreationFrame, OrderHistoryFrame
from gui.report_frames import ReportFrame
from gui.balance_frame import BalanceFrame


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class StockFlowApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.configure(fg_color=COLORS["bg_dark"])

        self._init_database()
        self._init_repositories()
        self._init_services()
        self._init_ui()
        self._show_dashboard()

    def _init_database(self):
        self.db = DatabaseManager("stockflow.db")
        self.db.initialize_schema()

    def _init_repositories(self):
        self.product_repo = ProductRepository(self.db)
        self.order_repo = OrderRepository(self.db)
        self.category_repo = CategoryRepository(self.db)
        self.expense_repo = ExpenseRepository(self.db)

    def _init_services(self):
        self.product_service = ProductService(self.product_repo, self.category_repo)
        self.order_service = OrderService(self.order_repo, self.product_repo)
        self.balance_service = BalanceService(self.expense_repo, self.order_repo)
        self.report_service = ReportService(self.product_service, self.order_service)

    def _init_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._create_sidebar()
        self._create_main_area()
        self._create_status_bar()

    def _create_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=220, fg_color=COLORS["bg_sidebar"], corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        logo = ctk.CTkLabel(
            sidebar, text="StockFlow",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["accent_green"],
            cursor="hand2",
        )
        logo.pack(pady=(25, 10))
        logo.bind("<Button-1>", lambda e: self._show_dashboard())

        subtitle = ctk.CTkLabel(
            sidebar, text="Sistema de Inventario",
            font=("Segoe UI", 11),
            text_color=COLORS["text_secondary"],
        )
        subtitle.pack(pady=(0, 25))

        self._current_frame = None
        self._buttons = []

        nav_items = [
            ("Panel Principal", self._show_dashboard),
            ("Productos", self._show_products),
            ("Inventario", self._show_inventory),
            ("Nuevo Pedido", self._show_new_order),
            ("Historial Pedidos", self._show_order_history),
            ("Informes", self._show_reports),
            ("Balance", self._show_balance),
        ]

        for text, command in nav_items:
            btn = ctk.CTkButton(
                sidebar, text=text, command=command,
                width=190, height=40,
                font=("Segoe UI", 13),
                fg_color="transparent",
                hover_color=COLORS["accent_blue"],
                text_color=COLORS["text_primary"],
                anchor="w",
            )
            btn.pack(pady=3)
            self._buttons.append(btn)

        sidebar.grid_rowconfigure(len(nav_items), weight=1)

        version_label = ctk.CTkLabel(
            sidebar, text=f"v{APP_VERSION}",
            font=("Segoe UI", 10),
            text_color=COLORS["text_muted"],
        )
        version_label.pack(side="bottom", pady=15)

    def _create_main_area(self):
        self._main_container = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"], corner_radius=0)
        self._main_container.grid(row=0, column=1, sticky="nsew")
        self._main_container.grid_columnconfigure(0, weight=1)
        self._main_container.grid_rowconfigure(0, weight=1)

    def _create_status_bar(self):
        self._status_bar = ctk.CTkFrame(self, height=28, fg_color=COLORS["bg_sidebar"], corner_radius=0)
        self._status_bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        self._status_label = ctk.CTkLabel(
            self._status_bar, text="Listo", font=("Segoe UI", 10),
            text_color=COLORS["text_muted"],
        )
        self._status_label.pack(side="left", padx=10)

    def _create_frame(self, frame_class, **kwargs):
        if self._current_frame:
            self._current_frame.destroy()
        frame = frame_class(self._main_container, app=self, **kwargs)
        frame.grid(row=0, column=0, sticky="nsew")
        self._current_frame = frame
        return frame

    def _show_dashboard(self):
        self._create_frame(MainDashboard)
        self._set_status("Panel Principal")

    def _show_products(self):
        self._create_frame(ProductListFrame)
        self._set_status("Gestion de Productos")

    def _show_inventory(self):
        self._create_frame(InventoryFrame)
        self._set_status("Control de Inventario")

    def _show_new_order(self):
        self._create_frame(OrderCreationFrame)
        self._set_status("Nuevo Pedido")

    def _show_order_history(self):
        self._create_frame(OrderHistoryFrame)
        self._set_status("Historial de Pedidos")

    def _show_reports(self):
        self._create_frame(ReportFrame)
        self._set_status("Informes")

    def _show_balance(self):
        self._create_frame(BalanceFrame)
        self._set_status("Balance")

    def _set_status(self, text: str):
        self._status_label.configure(text=text)
