import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import flet as ft
from gui.flet_app import StockFlowApp


def main(page: ft.Page):
    app = StockFlowApp(page)


if __name__ == "__main__":
    ft.app(main)
