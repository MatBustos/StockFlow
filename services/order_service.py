import logging
from typing import List, Tuple
from models.order import Order, OrderItem
from repositories.order_repo import OrderRepository
from repositories.product_repo import ProductRepository
from services.product_service import ValidationError
from utils.formatters import generate_order_number

logger = logging.getLogger(__name__)


class InsufficientStockError(ValidationError):
    pass


class OrderService:
    def __init__(
        self, order_repo: OrderRepository, product_repo: ProductRepository
    ):
        self._order_repo = order_repo
        self._product_repo = product_repo

    def create_order(
        self,
        customer_name: str,
        items: List[Tuple[int, int]],
        notes: str = "",
    ) -> Order:
        if not customer_name or not customer_name.strip():
            raise ValidationError("El nombre del cliente es obligatorio.")
        customer_name = customer_name.strip()
        if len(customer_name) > 200:
            raise ValidationError("El nombre del cliente no puede superar los 200 caracteres.")
        if not items:
            raise ValidationError("El pedido debe tener al menos un ítem.")

        order = Order(customer_name=customer_name, notes=notes)
        total = 0.0

        for product_id, quantity in items:
            product = self._product_repo.get_by_id(product_id)
            if not product:
                raise ValidationError(f"Producto ID {product_id} no encontrado.")
            if quantity <= 0:
                raise ValidationError(
                    f"La cantidad de '{product.name}' debe ser mayor a cero."
                )
            if product.stock_quantity < quantity:
                raise InsufficientStockError(
                    f"Stock insuficiente para '{product.name}': "
                    f"disponible {product.stock_quantity}, solicitado {quantity}."
                )

            line_total = product.unit_price * quantity
            order.items.append(
                OrderItem(
                    product_id=product_id,
                    quantity=quantity,
                    unit_price=product.unit_price,
                    line_total=line_total,
                    product_name=product.name,
                )
            )
            total += line_total

        order.total_amount = round(total, 2)
        order.order_number = generate_order_number()

        order.id = self._order_repo.insert(order)

        for item in order.items:
            product = self._product_repo.get_by_id(item.product_id)
            new_qty = product.stock_quantity - item.quantity
            self._product_repo.update_stock(item.product_id, new_qty)
            logger.info(
                f"Stock descontado: {product.name} "
                f"{product.stock_quantity} -> {new_qty}"
            )

        logger.info(
            f"Pedido {order.order_number} creado para {customer_name}, "
            f"total: ${order.total_amount:.2f}"
        )
        return order

    def get_order(self, order_id: int) -> Order:
        order = self._order_repo.get_by_id(order_id)
        if not order:
            raise ValidationError(f"Pedido ID {order_id} no encontrado.")
        return order

    def get_all_orders(self, status: str = None) -> List[Order]:
        return self._order_repo.get_all(status=status)

    def cancel_order(self, order_id: int) -> None:
        order = self.get_order(order_id)
        if order.status == "cancelled":
            raise ValidationError("El pedido ya está cancelado.")

        for item in order.items:
            product = self._product_repo.get_by_id(item.product_id)
            if product:
                new_qty = product.stock_quantity + item.quantity
                self._product_repo.update_stock(item.product_id, new_qty)
                logger.info(
                    f"Stock restaurado: {product.name} "
                    f"{product.stock_quantity} -> {new_qty}"
                )

        self._order_repo.update_status(order_id, "cancelled")
        logger.info(f"Pedido {order.order_number} cancelado, stock restaurado.")

    def confirm_order(self, order_id: int) -> None:
        order = self.get_order(order_id)
        if order.status != "pending":
            raise ValidationError(f"Solo se pueden confirmar pedidos pendientes. Estado actual: {order.status}")
        self._order_repo.update_status(order_id, "confirmed")
        logger.info(f"Pedido {order.order_number} confirmado.")
