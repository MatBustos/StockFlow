from typing import List, Optional

from models.order import Order, OrderItem
from repositories.order_repo import OrderRepository
from repositories.product_repo import ProductRepository
from utils.validators import ValidationError
from utils.formatters import generate_order_number


class InsufficientStockError(ValidationError):
    pass


class OrderService:
    def __init__(self, order_repo: OrderRepository, product_repo: ProductRepository):
        self._order_repo = order_repo
        self._product_repo = product_repo

    def create_order(self, order: Order) -> int:
        if not order.customer_name or not order.customer_name.strip():
            raise ValidationError("El nombre del cliente no puede estar vacio.")

        if not order.items:
            raise ValidationError("El pedido debe tener al menos un producto.")

        for item in order.items:
            if item.quantity <= 0:
                raise ValidationError(f"Cantidad invalida para '{item.product_name}'.")

        for item in order.items:
            product = self._product_repo.get_by_id(item.product_id)
            if not product:
                raise ValidationError(f"Producto '{item.product_name}' no encontrado.")

            if product.stock < item.quantity:
                raise InsufficientStockError(
                    f"Stock insuficiente para '{product.name}'. "
                    f"Disponible: {product.stock}, solicitado: {item.quantity}."
                )

        order.order_number = generate_order_number()
        order.total_amount = sum(item.line_total for item in order.items)

        order_id = self._order_repo.insert(order)

        for item in order.items:
            self._product_repo.deduct_stock(item.product_id, item.quantity)

        return order_id

    def get_order(self, order_id: int) -> Optional[Order]:
        return self._order_repo.get_by_id(order_id)

    def get_all_orders(self, status: Optional[str] = None) -> List[Order]:
        return self._order_repo.get_all(status=status)

    def confirm_order(self, order_id: int):
        self._order_repo.update_status(order_id, "confirmed")

    def cancel_order(self, order_id: int):
        order = self._order_repo.get_by_id(order_id)
        if not order:
            raise ValidationError("Pedido no encontrado.")

        if order.status == "cancelled":
            raise ValidationError("El pedido ya fue cancelado.")

        if order.status != "cancelled":
            for item in order.items:
                self._product_repo.update_stock(
                    item.product_id,
                    self._product_repo.get_by_id(item.product_id).stock + item.quantity,
                )

        self._order_repo.update_status(order_id, "cancelled")
