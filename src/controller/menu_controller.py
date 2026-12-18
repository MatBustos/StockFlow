from src.view.pages.menu.menu_page import MenuPage


class MenuController:
    def __init__(self, product_model):
        self._product_model = product_model

    def build_menu_page(self):
        return MenuPage(self)

    def get_products(self, search=""):
        return self._product_model.get_all_products(search)

    def save_product(self, product_id, name, category, options, extra_ids):
        if product_id is None:
            self._product_model.add_product(name, category, options, extra_ids)
        else:
            self._product_model.update_product(
                product_id, name, category, options, extra_ids
            )

    def set_available(self, product_id, available):
        self._product_model.set_available(product_id, available)

    def delete_product(self, product_id):
        self._product_model.delete_product(product_id)

    def get_extras(self, search=""):
        return self._product_model.get_all_extras(search)

    def get_supplies(self):
        return self._product_model.get_supplies()

    def save_extra(self, extra_id, name, price, category, recipe):
        if extra_id is None:
            self._product_model.add_extra(name, price, category, recipe)
        else:
            self._product_model.update_extra(extra_id, name, price, category, recipe)

    def set_extra_available(self, extra_id, available):
        self._product_model.set_extra_available(extra_id, available)

    def delete_extra(self, extra_id):
        self._product_model.delete_extra(extra_id)

    def get_promos(self, search=""):
        return self._product_model.get_all_promos(search)

    def save_promo(self, promo_id, name, category, price, items):
        if promo_id is None:
            self._product_model.add_promo(name, category, price, items)
        else:
            self._product_model.update_promo(promo_id, name, category, price, items)

    def get_categories(self, catalog_name):
        return self._product_model.get_categories(catalog_name)

    def update_categories(self, catalog_name, items):
        self._product_model.update_categories(catalog_name, items)

    def set_promo_available(self, promo_id, available):
        self._product_model.set_promo_available(promo_id, available)

    def delete_promo(self, promo_id):
        self._product_model.delete_promo(promo_id)
