from src.view.pages.inventory.inventory_page import InventoryPage


class InventoryController:
    def __init__(self, supply_model):
        self._supply_model = supply_model

    def build_inventory_page(self):
        return InventoryPage(self)

    def get_supplies(self, search=""):
        return self._supply_model.get_all_supplies(search)

    def adjust_stock(self, supply_id, mode, amount):
        return self._supply_model.adjust_stock(supply_id, mode, amount)

    def update_settings(self, supply_id, unit, minimum):
        self._supply_model.update_settings(supply_id, unit, minimum)

    def set_available(self, supply_id, available):
        self._supply_model.set_available(supply_id, available)
