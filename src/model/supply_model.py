from dataclasses import dataclass

from src.model.product_model import Catalog
from src.utils.exceptions import BusinessError, InsufficientStockError
from src.utils.formatters import qty
from src.utils.text import normalize_text


@dataclass
class Supply:
    """Insumo: la materia prima de la que se hace un producto.

    El catálogo (código, nombre, categoría, descripción) es cualitativo.
    Las cantidades (unidad, stock, mínimo) se manejan en Inventario.
    """

    id: int
    name: str
    unit: str = ""  # g, kg, ml, l, unidad... la decide el negocio
    stock: float = 0
    minimum: float = 0
    code: str = ""
    category: str = ""
    description: str = ""
    available: bool = True


class SupplyModel:
    def __init__(self):
        self.supplies = [
            Supply(1, "Carne", "g", stock=5000, minimum=2000, category="Carnes",
                   description="Picada especial 20% grasa"),
            Supply(2, "Pan brioche", "unidad", stock=60, minimum=20,
                   category="Panadería"),
            Supply(3, "Queso cheddar", "g", stock=2000, minimum=500,
                   category="Lácteos"),
            Supply(4, "Lechuga", "g", stock=1500, minimum=300,
                   category="Vegetales"),
            Supply(5, "Panceta", "g", stock=1200, minimum=300, category="Carnes"),
            Supply(6, "Huevo", "unidad", stock=40, minimum=12, category="Lácteos"),
            Supply(7, "Pan de campo", "unidad", stock=30, minimum=10,
                   category="Panadería"),
            Supply(8, "Salsa especial", "ml", stock=2000, minimum=500,
                   category="Aderezos"),
            Supply(9, "Medallón veggie", "g", stock=3000, minimum=800,
                   category="Carnes", description="A base de lentejas"),
            Supply(10, "Milanesa", "unidad", stock=50, minimum=15, category="Carnes"),
            Supply(11, "Tomate", "g", stock=2000, minimum=400, category="Vegetales"),
            Supply(12, "Gaseosa Coca-Cola 500ml", "unidad", stock=24, minimum=12,
                   category="Bebidas"),
            Supply(13, "Papas congeladas", "g", stock=8000, minimum=2000,
                   category="Vegetales"),
        ]
        for supply in self.supplies:
            supply.code = f"INS-{supply.id:03d}"
        self._catalog = Catalog(
            "insumos",
            ["Carnes", "Panadería", "Lácteos", "Vegetales", "Aderezos", "Bebidas"],
        )

    # ------------------------------------------------------------------
    # Catálogo (cualitativo)
    # ------------------------------------------------------------------
    def get_supplies(self):
        return [s for s in self.supplies if s.available]

    def get_all_supplies(self, search=""):
        search = normalize_text(search)
        return [
            s
            for s in self.supplies
            if search in normalize_text(s.name)
            or search in normalize_text(s.code)
            or search in normalize_text(s.category)
        ]

    def get_supply(self, supply_id):
        for supply in self.supplies:
            if supply.id == supply_id:
                return supply
        raise BusinessError(f"Insumo con ID {supply_id} no encontrado.")

    def add_supply(self, name, category, description):
        name = self._validate(name)
        supply_id = self.next_id(self.supplies)
        self.supplies.append(
            Supply(
                supply_id,
                name,
                code=f"INS-{supply_id:03d}",
                category=(category or "").strip(),
                description=(description or "").strip(),
            )
        )

    def update_supply(self, supply_id, name, category, description):
        supply = self.get_supply(supply_id)
        supply.name = self._validate(name, supply_id)
        supply.category = (category or "").strip()
        supply.description = (description or "").strip()

    def delete_supply(self, supply_id):
        self.supplies.remove(self.get_supply(supply_id))

    def get_categories(self):
        return list(self._catalog.items)

    def update_categories(self, items):
        cleaned = []
        for item in items:
            name = str(item or "").strip()
            if not name:
                raise BusinessError("Las categorías no pueden quedar vacías.")
            if any(normalize_text(c) == normalize_text(name) for c in cleaned):
                raise BusinessError(f"La categoría '{name}' está repetida.")
            cleaned.append(name)
        for category in self._catalog.items:
            if not any(
                normalize_text(category) == normalize_text(n) for n in cleaned
            ):
                used = [s.name for s in self.supplies if s.category == category]
                if used:
                    raise BusinessError(
                        f"No se puede borrar '{category}': la usan {', '.join(used)}."
                    )
        self._catalog.items = cleaned

    # ------------------------------------------------------------------
    # Inventario (cuantitativo): lo único que cambia el stock
    # ------------------------------------------------------------------
    def update_settings(self, supply_id, unit, minimum):
        """Unidad de medida y stock mínimo de un insumo."""
        supply = self.get_supply(supply_id)
        supply.unit = str(unit or "").strip()
        supply.minimum = self._validate_amount(minimum, "El mínimo")

    def adjust_stock(self, supply_id, mode, amount):
        """mode: 'entrada' (+), 'merma' (-) o 'ajuste' (= valor exacto)."""
        supply = self.get_supply(supply_id)
        amount = self._validate_amount(amount, "La cantidad")
        if mode == "entrada":
            supply.stock = round(supply.stock + amount, 3)
        elif mode == "merma":
            if amount > supply.stock:
                raise BusinessError(
                    f"La merma supera el stock de '{supply.name}' "
                    f"({qty(supply.stock)} {supply.unit})."
                )
            supply.stock = round(supply.stock - amount, 3)
        elif mode == "ajuste":
            supply.stock = round(amount, 3)
        else:
            raise BusinessError(f"Modo de ajuste inválido: {mode}")
        return supply.stock

    def update_minimum(self, supply_id, minimum):
        supply = self.get_supply(supply_id)
        supply.minimum = self._validate_amount(minimum, "El mínimo")

    # ------------------------------------------------------------------
    # Consumo de stock (D11): se descuenta al crear y se revierte al cancelar
    # ------------------------------------------------------------------
    def validate_consumption(self, consumption):
        """Rechaza el consumo si no alcanza el stock de algún insumo."""
        problems = []
        for entry in consumption:
            supply = self.get_supply(entry["supply_id"])
            needed = entry["quantity"]
            if supply.stock < needed:
                problems.append(
                    f"{supply.name}: hay {qty(supply.stock)} {supply.unit} "
                    f"y se necesitan {qty(needed)}"
                )
        if problems:
            raise InsufficientStockError(
                "Stock insuficiente. " + "; ".join(problems)
            )

    def consume(self, consumption):
        """Descuenta el stock. Valida antes de tocar nada."""
        self.validate_consumption(consumption)
        for entry in consumption:
            self.get_supply(entry["supply_id"]).stock -= entry["quantity"]

    def restore(self, consumption):
        """Devuelve al stock lo consumido (al cancelar un pedido)."""
        for entry in consumption:
            supply = self.get_supply(entry["supply_id"])
            supply.stock = round(supply.stock + entry["quantity"], 3)

    def set_available(self, supply_id, available):
        self.get_supply(supply_id).available = available

    @staticmethod
    def _validate_amount(value, label):
        try:
            value = float(str(value).replace(",", "."))
        except (TypeError, ValueError):
            raise BusinessError(f"{label} debe ser un número.")
        if value < 0:
            raise BusinessError(f"{label} no puede ser negativa.")
        return round(value, 3)

    def low_stock(self):
        return [s for s in self.supplies if s.available and s.stock <= s.minimum]

    def no_stock_supplies(self):
        return [s for s in self.supplies if s.available and s.stock <= 0]

    @staticmethod
    def next_id(collection):
        if not collection:
            return 1
        return max((item.id for item in collection), default=0) + 1

    def _validate(self, name, supply_id=None):
        name = (name or "").strip()
        if not name:
            raise BusinessError("El nombre del insumo no puede estar vacío.")
        for supply in self.supplies:
            if supply.id != supply_id and normalize_text(supply.name) == normalize_text(
                name
            ):
                raise BusinessError(
                    f"Ya existe un insumo con el nombre '{supply.name}'."
                )
        return name
