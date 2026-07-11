from typing import List, Optional

from models.product import Product
from repositories.product_repo import ProductRepository
from repositories.category_repo import CategoryRepository
from utils.validators import (
    validate_non_empty,
    validate_positive_number,
    validate_stock_non_negative,
    validate_sku_format,
    ValidationError,
)


class ProductService:
    def __init__(self, product_repo: ProductRepository, category_repo: CategoryRepository):
        self._repo = product_repo
        self._cat_repo = category_repo

    def add_product(self, product: Product) -> int:
        product.name = validate_non_empty(product.name, "Nombre")
        product.sku = validate_sku_format(validate_non_empty(product.sku, "SKU"))
        product.price = validate_positive_number(product.price, "Precio")
        product.stock = validate_stock_non_negative(product.stock, "Stock")
        product.reorder_level = validate_stock_non_negative(product.reorder_level, "Nivel de reposicion")

        existing = self._repo.get_by_sku(product.sku)
        if existing:
            raise ValidationError(f"Ya existe un producto con el SKU '{product.sku}'.")

        if product.category_id:
            cat = self._cat_repo.get_by_id(product.category_id)
            if not cat:
                raise ValidationError("La categoria seleccionada no existe.")

        return self._repo.insert(product)

    def update_product(self, product: Product):
        product.name = validate_non_empty(product.name, "Nombre")
        product.sku = validate_sku_format(validate_non_empty(product.sku, "SKU"))
        product.price = validate_positive_number(product.price, "Precio")
        product.stock = validate_stock_non_negative(product.stock, "Stock")
        product.reorder_level = validate_stock_non_negative(product.reorder_level, "Nivel de reposicion")

        existing = self._repo.get_by_sku(product.sku)
        if existing and existing.id != product.id:
            raise ValidationError(f"Ya existe un producto con el SKU '{product.sku}'.")

        if product.category_id:
            cat = self._cat_repo.get_by_id(product.category_id)
            if not cat:
                raise ValidationError("La categoria seleccionada no existe.")

        self._repo.update(product)

    def delete_product(self, product_id: int):
        self._repo.delete(product_id)

    def get_product(self, product_id: int) -> Optional[Product]:
        return self._repo.get_by_id(product_id)

    def get_all_products(self, active_only: bool = True) -> List[Product]:
        return self._repo.get_all(active_only=active_only)

    def search_products(self, query: str) -> List[Product]:
        return self._repo.search(query)

    def get_low_stock_products(self) -> List[Product]:
        return self._repo.get_low_stock()

    def update_stock(self, product_id: int, new_stock: int):
        validate_stock_non_negative(new_stock, "Stock")
        self._repo.update_stock(product_id, new_stock)

    def adjust_stock(self, product_id: int, delta: int):
        product = self._repo.get_by_id(product_id)
        if not product:
            raise ValidationError("Producto no encontrado.")
        new_stock = product.stock + delta
        if new_stock < 0:
            raise ValidationError("El stock no puede ser negativo.")
        self._repo.update_stock(product_id, new_stock)

    def get_categories(self) -> list:
        return self._cat_repo.get_for_combo()
