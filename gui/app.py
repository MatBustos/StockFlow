import tkinter as tk
from tkinter import ttk, messagebox
import logging
from database.db_manager import DatabaseManager
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository
from repositories.category_repo import CategoryRepository
from services.product_service import ProductService
from services.order_service import OrderService
from services.report_service import ReportService
from gui.main_dashboard import MainDashboard
from gui.product_frames import ProductListFrame
from gui.inventory_frame import InventoryFrame
from gui.order_frames import OrderCreationFrame, OrderHistoryFrame
from gui.report_frames import ReportFrame
from utils.constants import (
    APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT, SIDEBAR_WIDTH,
    COLOR_SIDEBAR, COLOR_PRIMARY, COLOR_WHITE, COLOR_BG,
    FONT_FAMILY, FONT_SIZE_NORMAL, FONT_SIZE_LARGE,
)

logger = logging.getLogger(__name__)


class StockFlowApp:
    def __init__(self, db_path: str = "stockflow.db"):
        self.db = DatabaseManager(db_path)
        self.conn = self.db.connect()
        self.db.initialize_schema()

        self.product_repo = ProductRepository(self.conn)
        self.order_repo = OrderRepository(self.conn)
        self.category_repo = CategoryRepository(self.conn)

        self.product_service = ProductService(self.product_repo)
        self.order_service = OrderService(self.order_repo, self.product_repo)
        self.report_service = ReportService(self.product_repo, self.order_repo)

        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(900, 600)

        self._frames = {}
        self._current_frame = None

        self._build_sidebar()
        self._build_content_area()
        self._build_status_bar()

        self._show_frame("dashboard")

    def _build_sidebar(self):
        sidebar = tk.Frame(self.root, width=SIDEBAR_WIDTH, bg=COLOR_SIDEBAR)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        title = tk.Label(sidebar, text=APP_NAME, bg=COLOR_SIDEBAR, fg=COLOR_WHITE,
                         font=(FONT_FAMILY, 16, "bold"), pady=15)
        title.pack(fill=tk.X)

        buttons = [
            ("Panel Principal", "dashboard"),
            ("Productos", "products"),
            ("Inventario", "inventory"),
            ("Nuevo Pedido", "new_order"),
            ("Historial Pedidos", "order_history"),
            ("Informes", "reports"),
        ]

        for text, frame_name in buttons:
            btn = tk.Button(
                sidebar, text=text, bg=COLOR_SIDEBAR, fg=COLOR_WHITE,
                font=(FONT_FAMILY, FONT_SIZE_NORMAL), bd=0, pady=10,
                activebackground=COLOR_PRIMARY, activeforeground=COLOR_WHITE,
                cursor="hand2", anchor=tk.W, padx=20,
                command=lambda n=frame_name: self._show_frame(n),
            )
            btn.pack(fill=tk.X)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLOR_PRIMARY))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLOR_SIDEBAR))

    def _build_content_area(self):
        self.content = tk.Frame(self.root, bg=COLOR_BG)
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _build_status_bar(self):
        self.status_bar = tk.Label(
            self.root, text="Listo", bd=1, relief=tk.SUNKEN,
            anchor=tk.W, padx=10, font=(FONT_FAMILY, FONT_SIZE_NORMAL - 1),
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def _show_frame(self, name: str):
        if self._current_frame:
            self._current_frame.pack_forget()

        if name not in self._frames:
            self._frames[name] = self._create_frame(name)

        frame = self._frames[name]
        frame.pack(in_=self.content, fill=tk.BOTH, expand=True)
        self._current_frame = frame

        if hasattr(frame, "refresh"):
            frame.refresh()

        labels = {
            "dashboard": "Panel Principal",
            "products": "Gestión de Productos",
            "inventory": "Gestión de Inventario",
            "new_order": "Crear Nuevo Pedido",
            "order_history": "Historial de Pedidos",
            "reports": "Informes",
        }
        self.status_bar.config(text=labels.get(name, "Listo"))

    def _create_frame(self, name: str):
        if name == "dashboard":
            return MainDashboard(
                self.content, self.product_service,
                self.order_service, self.report_service,
            )
        elif name == "products":
            return ProductListFrame(
                self.content, self.product_service, self.category_repo,
            )
        elif name == "inventory":
            return InventoryFrame(self.content, self.product_service)
        elif name == "new_order":
            return OrderCreationFrame(
                self.content, self.order_service, self.product_service,
            )
        elif name == "order_history":
            return OrderHistoryFrame(self.content, self.order_service)
        elif name == "reports":
            return ReportFrame(self.content, self.report_service)
        else:
            return ttk.Frame(self.content)

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self):
        self.db.close()
        self.root.destroy()
