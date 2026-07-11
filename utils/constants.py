APP_NAME = "StockFlow"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 750
MIN_WIDTH = 900
MIN_HEIGHT = 600

LOW_STOCK_THRESHOLD = 5

COLORS = {
    "bg_dark": "#1a1a2e",
    "bg_sidebar": "#16213e",
    "bg_card": "#1e2a3a",
    "accent_blue": "#0f3460",
    "accent_green": "#2ecc71",
    "accent_red": "#e74c3c",
    "accent_yellow": "#f39c12",
    "accent_orange": "#e67e22",
    "text_primary": "#ecf0f1",
    "text_secondary": "#bdc3c7",
    "text_muted": "#7f8c8d",
}

FONTS = {
    "heading": ("Segoe UI", 22, "bold"),
    "subheading": ("Segoe UI", 16, "bold"),
    "body": ("Segoe UI", 13),
    "small": ("Segoe UI", 11),
    "mono": ("Consolas", 12),
}

EXPENSE_CATEGORIES = [
    "Salarios",
    "Alquiler",
    "Insumos",
    "Servicios",
    "Transporte",
    "Mantenimiento",
    "Impuestos",
    "Marketing",
    "Otro",
]

DEFAULT_SEARCH_FIELDS = ["Nombre", "SKU", "ID", "Categoria"]
DEFAULT_INVENTORY_FILTERS = ["Todos", "Stock Bajo", "Sin Stock", "Stock OK"]
