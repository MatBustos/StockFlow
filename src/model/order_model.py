from copy import deepcopy
from dataclasses import dataclass, field
from datetime import date, datetime

from src.utils.exceptions import BusinessError
from src.utils.text import normalize_text

STATUSES = ["Pendiente", "Cancelado", "Confirmado"]


@dataclass
class CartLine:
    name: str
    variant: str
    extras: dict
    unit_price: float
    quantity: int = 1
    bundle: list = field(default_factory=list)  # ítems de una promo
    consumption: list = field(default_factory=list)  # congelado: [{supply_id, quantity}]

    @property
    def total_price(self):
        return self.unit_price * self.quantity


@dataclass
class Order:
    id: int
    client: str
    notes: str
    date: str
    status: str
    lines: list[CartLine]
    number: str = ""

    @property
    def total_price(self):
        return sum(line.total_price for line in self.lines)

    def consumption_total(self):
        """Insumos consumidos por todo el pedido (lo que hay que devolver)."""
        totals = {}
        for line in self.lines:
            for entry in line.consumption:
                totals[entry["supply_id"]] = (
                    totals.get(entry["supply_id"], 0) + entry["quantity"]
                )
        return [
            {"supply_id": supply_id, "quantity": quantity}
            for supply_id, quantity in totals.items()
        ]


ejemplo_order = [
    Order(
        id=1,
        client="Ubicacion 1",
        notes="Efectivo",
        date="2024-06-01 21:30:00",
        status="Pendiente",
        lines=[
            CartLine(
                name="Cheese",
                variant="Grand / Doble",
                extras={"Cheddar": 2},
                unit_price=9200,
                quantity=2,
                consumption=[
                    {"supply_id": 1, "quantity": 600},
                    {"supply_id": 2, "quantity": 2},
                    {"supply_id": 3, "quantity": 180},
                    {"supply_id": 4, "quantity": 40},
                    {"supply_id": 13, "quantity": 300},
                ],
            ),
            CartLine(
                name="Gaseosa Coca-Cola",
                variant="500 ml",
                extras={},
                unit_price=2000,
                quantity=1,
                consumption=[{"supply_id": 12, "quantity": 1}],
            ),
        ],
        number="PED-20240601-213000-0001",
    ),
    Order(
        id=2,
        client="Ubicacion 2",
        notes="Tarjeta",
        date="2024-06-02 20:15:00",
        status="Pendiente",
        lines=[
            CartLine(
                name="Bacon",
                variant="Grand / Triple",
                extras={"Huevo": 1},
                unit_price=11800,
                quantity=1,
                consumption=[
                    {"supply_id": 1, "quantity": 450},
                    {"supply_id": 2, "quantity": 1},
                    {"supply_id": 5, "quantity": 90},
                    {"supply_id": 3, "quantity": 90},
                    {"supply_id": 13, "quantity": 150},
                    {"supply_id": 6, "quantity": 1},
                ],
            ),
            CartLine(
                name="Papas",
                variant="Individual",
                extras={},
                unit_price=3000,
                quantity=2,
                consumption=[{"supply_id": 13, "quantity": 300}],
            ),
        ],
        number="PED-20240602-201500-0002",
    ),
    Order(
        id=3,
        client="Ubicacion 3",
        notes="Efectivo",
        date="2024-06-03 13:05:00",
        status="Confirmado",
        lines=[
            CartLine(
                name="Veggie",
                variant="Grand / Doble",
                extras={},
                unit_price=7000,
                quantity=1,
                consumption=[
                    {"supply_id": 9, "quantity": 300},
                    {"supply_id": 2, "quantity": 1},
                    {"supply_id": 4, "quantity": 30},
                ],
            ),
            CartLine(
                name="Sándwich de milanesa",
                variant="Completo",
                extras={"Huevo": 1},
                unit_price=7300,
                quantity=3,
                consumption=[
                    {"supply_id": 10, "quantity": 3},
                    {"supply_id": 2, "quantity": 3},
                    {"supply_id": 4, "quantity": 60},
                    {"supply_id": 11, "quantity": 90},
                    {"supply_id": 6, "quantity": 4},
                    {"supply_id": 13, "quantity": 450},
                ],
            ),
        ],
        number="PED-20240603-130500-0003",
    ),
]


class OrderModel:
    def __init__(self):
        self.orders = deepcopy(ejemplo_order)  # copia profunda: cada instancia es independiente

    def add_order(self, order: Order):
        order.number = self.generate_order_number(order.id, order.date)
        self.orders.append(order)

    def get_orders(self, status="Todos", search=""):
        search_norm = normalize_text(search)
        return [
            order
            for order in self.orders
            if (status == "Todos" or order.status == status)
            and (
                search_norm in normalize_text(order.client)
                or search_norm in str(order.id)
            )
        ]

    def change_order_status(self, order_id, new_status):
        order = self._find_order_by_id(order_id)
        if new_status not in STATUSES:
            raise BusinessError(f"Estado inválido: {new_status}")
        if new_status == "Confirmado" and order.status != "Pendiente":
            raise BusinessError(
                f"No se puede confirmar un pedido que no está pendiente (estado actual: {order.status})"
            )
        if new_status == "Cancelado" and order.status == "Cancelado":
            raise BusinessError("El pedido ya está cancelado")
        order.status = new_status
        return order

    def _find_order_by_id(self, order_id):
        for order in self.orders:
            if order.id == order_id:
                return order
        raise BusinessError(f"No existe un pedido con ID {order_id}")

    def next_order_id(self):
        return max((order.id for order in self.orders), default=0) + 1

    def count_orders_by_status(self, status):
        return sum(1 for order in self.orders if order.status == status)

    def orders_confirmed(self):
        return [order for order in self.orders if order.status == "Confirmado"]

    def count_orders_today(self):
        today_str = date.today().isoformat()
        return sum(1 for order in self.orders if order.date[:10] == today_str)

    def income_this_month(self):
        today = date.today()
        total = 0
        for order in self.orders_confirmed():
            order_date = datetime.fromisoformat(order.date)
            if order_date.month == today.month and order_date.year == today.year:
                total += order.total_price
        return total

    def recent_orders(self, limit=5):
        return sorted(self.orders, key=lambda order: order.id, reverse=True)[:limit]

    def generate_order_number(self, order_id, date_iso):
        date = datetime.fromisoformat(date_iso)
        return f"PED-{date:%Y%m%d}-{date:%H%M%S}-{order_id:04d}"
