import logging
from typing import List, Optional
from models.product import Product
from repositories.product_repo import ProductRepository
from utils.validators import (
    validate_non_empty,
    validate_positive_number,
    validate_positive_integer,
    validate_sku_format,
    validate_max_length,
)

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    pass


class ProductService:
    def __init__(self, product_repo: ProductRepository):
        self._repo = product_repo

    def add_product(
        self,
        name: str,
        sku: str,
        price: float,
        category_id: Optional[int] = None,
        reorder_level: int = 10,
        description: str = "",
        stock_quantity: int = 0,
    ) -> Product:
        name = validate_non_empty(name, "Nombre del producto")
        name = validate_max_length(name, "Nombre del producto", 200)
        sku = validate_sku_format(sku)
        price = validate_positive_number(price, "Precio")
        reorder_level = validate_positive_integer(reorder_level, "Nivel de reposición")
        stock_quantity = validate_positive_integer(stock_quantity, "Cantidad en stock")

        if self._repo.get_by_sku(sku):
            raise ValidationError(f"El SKU '{sku}' ya existe.")

        product = Product(
            name=name,
            sku=sku,
            unit_price=price,
            category_id=category_id,
            reorder_level=reorder_level,
            description=description,
            stock_quantity=stock_quantity,
        )
        product.id = self._repo.insert(product)
        logger.info(f"Producto creado: {product.name} (SKU: {product.sku})")
        return product

    def update_product(self, product: Product) -> None:
        product.name = validate_non_empty(product.name, "Nombre del producto")
        product.name = validate_max_length(product.name, "Nombre del producto", 200)
        product.sku = validate_sku_format(product.sku)
        product.unit_price = validate_positive_number(product.unit_price, "Precio")
        product.reorder_level = validate_positive_integer(
            product.reorder_level, "Nivel de reposición"
        )

        existing = self._repo.get_by_sku(product.sku)
        if existing and existing.id != product.id:
            raise ValidationError(f"El SKU '{product.sku}' pertenece a otro producto.")

        self._repo.update(product)
        logger.info(f"Producto actualizado: ID {product.id}")

    def delete_product(self, product_id: int) -> None:
        self._repo.delete(product_id)
        logger.info(f"Producto eliminado (lógico): ID {product_id}")

    def get_product(self, product_id: int) -> Optional[Product]:
        return self._repo.get_by_id(product_id)

    def get_all_products(self) -> List[Product]:
        return self._repo.get_all()

    def search_products(self, query: str) -> List[Product]:
        return self._repo.search(query)

    def get_low_stock_products(self) -> List[Product]:
        return self._repo.get_low_stock()

    def update_stock(self, product_id: int, new_quantity: int) -> None:
        new_quantity = validate_positive_integer(new_quantity, "Cantidad en stock")
        self._repo.update_stock(product_id, new_quantity)
        logger.info(f"Stock actualizado para producto ID {product_id}: {new_quantity}")

    def adjust_stock(self, product_id: int, adjustment: int) -> int:
        product = self._repo.get_by_id(product_id)
        if not product:
            raise ValidationError(f"Producto ID {product_id} no encontrado.")
        new_qty = product.stock_quantity + adjustment
        if new_qty < 0:
            raise ValidationError(
                f"El ajuste resultaría en stock negativo ({new_qty})."
            )
        self._repo.update_stock(product_id, new_qty)
        logger.info(
            f"Stock ajustado para {product.name}: {product.stock_quantity} -> {new_qty}"
        )
        return new_qty
