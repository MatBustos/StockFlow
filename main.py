import flet as ft

from src.config.window import configure_window
from src.controller.home_controller import HomeController
from src.controller.inventory_controller import InventoryController
from src.controller.menu_controller import MenuController
from src.controller.order_controller import OrderController
from src.controller.supply_controller import SupplyController
from src.model.order_model import OrderModel
from src.model.product_model import ProductModel
from src.model.supply_model import SupplyModel
from src.view.components.sidebar import Sidebar
from src.view.pages.reports_page import ReportsPage


def main(page: ft.Page):
    configure_window(page)
    supply_model = SupplyModel()
    product_model = ProductModel(supply_model)
    order_model = OrderModel()
    for _order in order_model.get_orders():
        supply_model.consume(_order.consumption_total())  # historial de ejemplo
    home_controller = HomeController(order_model, product_model, supply_model)
    order_controller = OrderController(order_model, product_model, supply_model)
    menu_controller = MenuController(product_model)
    supply_controller = SupplyController(supply_model, product_model)
    inventory_controller = InventoryController(supply_model)
    content = ft.Container(expand=True, padding=30)

    def show(key):
        match key:
            case "inicio":
                content.content = home_controller.build_home_page()
            case "nuevo_pedido":
                content.content = order_controller.build_new_order_page()
            case "pedidos":
                content.content = order_controller.build_order_page()
            case "menu":
                content.content = menu_controller.build_menu_page()
            case "insumos":
                content.content = supply_controller.build_supply_page()
            case "inventario":
                content.content = inventory_controller.build_inventory_page()
            case "informes":
                content.content = ReportsPage()
            case _:
                content.content = ft.Text(f"Página '{key}' no encontrada", size=24)

    def navigate(key):
        show(key)
        content.update()

    show("inicio")  # para que no arranque en blanco

    page.add(
        ft.Row(
            [Sidebar(on_navigate=navigate), content],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
