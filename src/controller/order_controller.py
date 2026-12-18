from datetime import datetime

from src.model.order_model import Order
from src.utils.exceptions import BusinessError
from src.view.pages.history_order_page import OrderPage
from src.view.pages.new_order_page import NewOrderPage


class OrderController:
    def __init__(self, order_model, product_model, supply_model):
        self._product_model = product_model
        self._order_model = order_model
        self._supply_model = supply_model

    def build_new_order_page(self):
        return NewOrderPage(
            self._product_model.get_products(),
            self._product_model.get_extras(),
            self._product_model.get_promos(),
            self._product_model.availability,
            self._product_model.promo_total,
            on_confirm=self.confirm,
        )

    def build_order_page(self):
        return OrderPage(self)

    def get_orders(self, status="Todos", search=""):
        return self._order_model.get_orders(status, search)

    def confirm(self, cart, client, notes):
        if not cart:
            raise BusinessError(
                "El carrito está vacío. Agrega productos antes de confirmar."
            )
        lines = list(cart.values())
        for line in lines:
            line.consumption = self._product_model.line_consumption(line)
        order = Order(
            id=self._order_model.next_order_id(),
            client=client.strip() or "Cliente sin nombre",
            notes=notes,
            date=datetime.now().isoformat(sep=" ", timespec="seconds"),
            status="Pendiente",
            lines=lines,
        )
        consumption = order.consumption_total()
        self._supply_model.consume(consumption)  # D11: descuenta al crear
        try:
            self._order_model.add_order(order)
        except Exception:
            self._supply_model.restore(consumption)  # no se guardó: se revierte
            raise

    def confirm_order(self, order_id):
        self._order_model.change_order_status(order_id, "Confirmado")

    def cancel_order(self, order_id):
        order = self._order_model.change_order_status(order_id, "Cancelado")
        self._supply_model.restore(order.consumption_total())
