from src.view.pages.home_page import HomePage


class HomeController:
    def __init__(self, order_model, product_model):
        self._order_model = order_model
        self._product_model = product_model

    def build_home_page(self):
        recent = [
            (
                order.id,
                f"{order.client} • {order.status} • {order.date}",
                order.total_price,
            )
            for order in self._order_model.recent_orders()
        ]
        return HomePage(
            orders_today=self._order_model.count_orders_today(),
            pending_orders=self._order_model.count_orders_by_status("Pendiente"),
            income_month=self._order_model.income_this_month(),
            menu_count=len(self._product_model.get_products()),
            last_orders=recent,
        )
