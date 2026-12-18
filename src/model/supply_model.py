from dataclasses import dataclass

from src.utils.exceptions import BusinessError
from src.utils.text import normalize_text


@dataclass
class Supply:
    """Insumo: la materia prima de la que se hace un producto."""

    id: int
    name: str
    unit: str  # g, kg, ml, l, unidad... la decide el negocio
    stock: float = 0
    minimum: float = 0
    available: bool = True


class SupplyModel:
    def __init__(self):
        self.supplies = [
            Supply(1, "Carne", "g", stock=5000, minimum=2000),
            Supply(2, "Pan brioche", "unidad", stock=60, minimum=20),
            Supply(3, "Queso cheddar", "g", stock=2000, minimum=500),
            Supply(4, "Lechuga", "g", stock=1500, minimum=300),
            Supply(5, "Panceta", "g", stock=1200, minimum=300),
            Supply(6, "Huevo", "unidad", stock=40, minimum=12),
            Supply(7, "Pan de campo", "unidad", stock=30, minimum=10),
            Supply(8, "Salsa especial", "ml", stock=2000, minimum=500),
            Supply(9, "Medallón veggie", "g", stock=3000, minimum=800),
            Supply(10, "Milanesa", "unidad", stock=50, minimum=15),
            Supply(11, "Tomate", "g", stock=2000, minimum=400),
            Supply(12, "Gaseosa Coca-Cola 500ml", "unidad", stock=24, minimum=12),
            Supply(13, "Papas congeladas", "g", stock=8000, minimum=2000),
        ]

    def get_supplies(self):
        return [s for s in self.supplies if s.available]

    def get_all_supplies(self, search=""):
        search = normalize_text(search)
        return [s for s in self.supplies if search in normalize_text(s.name)]

    def get_supply(self, supply_id):
        for supply in self.supplies:
            if supply.id == supply_id:
                return supply
        raise BusinessError(f"Insumo con ID {supply_id} no encontrado.")

    def add_supply(self, name, unit, stock, minimum):
        name, unit, stock, minimum = self._validate(name, unit, stock, minimum)
        self.supplies.append(
            Supply(self.next_id(self.supplies), name, unit, stock, minimum)
        )

    def update_supply(self, supply_id, name, unit, stock, minimum):
        supply = self.get_supply(supply_id)
        name, unit, stock, minimum = self._validate(
            name, unit, stock, minimum, supply_id
        )
        supply.name = name
        supply.unit = unit
        supply.stock = stock
        supply.minimum = minimum

    def set_available(self, supply_id, available):
        self.get_supply(supply_id).available = available

    def delete_supply(self, supply_id):
        self.supplies.remove(self.get_supply(supply_id))

    def low_stock(self):
        return [s for s in self.supplies if s.available and s.stock <= s.minimum]

    @staticmethod
    def next_id(collection):
        if not collection:
            return 1
        return max((item.id for item in collection), default=0) + 1

    def _validate(self, name, unit, stock, minimum, supply_id=None):
        name = (name or "").strip()
        unit = (unit or "").strip()
        if not name:
            raise BusinessError("El nombre del insumo no puede estar vacío.")
        if not unit:
            raise BusinessError("El insumo necesita una unidad de medida.")
        for supply in self.supplies:
            if supply.id != supply_id and normalize_text(supply.name) == normalize_text(
                name
            ):
                raise BusinessError(
                    f"Ya existe un insumo con el nombre '{supply.name}'."
                )
        try:
            stock = float(stock)
            minimum = float(minimum)
        except (TypeError, ValueError):
            raise BusinessError("El stock y el mínimo deben ser números.")
        if stock < 0 or minimum < 0:
            raise BusinessError("El stock y el mínimo no pueden ser negativos.")
        return name, unit, stock, minimum

    def no_stock_supplies(self):
        return [s for s in self.supplies if s.available and s.stock <= 0]
