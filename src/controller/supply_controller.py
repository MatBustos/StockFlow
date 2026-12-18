from src.utils.exceptions import BusinessError
from src.view.pages.supplies.supplies_page import SuppliesPage


class SupplyController:
    def __init__(self, supply_model, product_model):
        self._supply_model = supply_model
        self._product_model = product_model

    def get_no_stock_supplies(self):
        return self._supply_model.no_stock_supplies()

    def build_supply_page(self):
        return SuppliesPage(self)

    def get_supplies(self, search=""):
        return self._supply_model.get_all_supplies(search)

    def save_supply(self, supply_id, name, category, description):
        if supply_id is None:
            self._supply_model.add_supply(name, category, description)
        else:
            self._supply_model.update_supply(supply_id, name, category, description)

    def get_categories(self):
        return self._supply_model.get_categories()

    def update_categories(self, items):
        self._supply_model.update_categories(items)

    def set_available(self, supply_id, available):
        self._supply_model.set_available(supply_id, available)

    def delete_supply(self, supply_id):
        usage = self._product_model.supply_usage(supply_id)
        if usage:
            raise BusinessError(
                f"No se puede borrar el insumo: lo usan {', '.join(usage)}."
            )
        self._supply_model.delete_supply(supply_id)
