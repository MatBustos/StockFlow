from dataclasses import dataclass, field

from src.utils.exceptions import BusinessError
from src.utils.text import normalize_text


@dataclass
class Option:
    name: str
    price: float = 0  # 0 = PRECIO ESPECIAL (se tipea al vender)
    children: list = field(default_factory=list)
    recipe: list = field(
        default_factory=list
    )  # [{"supply_id": int, "quantity": float}]

    @property
    def is_leaf(self):
        return not self.children

    @property
    def leaves(self):
        if self.is_leaf:
            return [self]
        return [leaf for child in self.children for leaf in child.leaves]


@dataclass
class Product:
    id: int
    name: str
    options: list = field(default_factory=list)  # lista de Option (nivel 1)
    extra_ids: list = field(default_factory=list)  # extras permitidos
    category: str = ""
    available: bool = True

    @property
    def leaves(self):
        return [leaf for option in self.options for leaf in option.leaves]

    @property
    def min_price(self):
        prices = [leaf.price for leaf in self.leaves if leaf.price > 0]
        return min(prices, default=0)


@dataclass
class Extra:
    id: int
    name: str
    price: float  # 0 = PRECIO ESPECIAL
    category: str = ""
    recipe: list = field(default_factory=list)  # qué insumos consume
    available: bool = True


@dataclass
class Promo:
    id: int
    name: str
    price: float  # precio de la promo: manda sobre la suma de los productos
    items: list = field(default_factory=list)  # [{"product_id", "variant", "quantity"}]
    category: str = ""
    available: bool = True


@dataclass
class Catalog:
    name: str
    items: list


def options_to_specs(options):
    """Convierte el árbol de Option en datos simples para editarlo."""
    return [
        {
            "name": option.name,
            "price": option.price,
            "children": options_to_specs(option.children),
            "recipe": [dict(item) for item in option.recipe],
        }
        for option in options
    ]


class ProductModel:
    def __init__(self, supply_model):
        self._supplies_model = supply_model
        self.products = [
            Product(
                1,
                "Cheese",
                self._build_options(
                    [
                        {
                            "name": "Grand",
                            "children": [
                                {
                                    "name": "Simple",
                                    "price": 6000,
                                    "recipe": self._recipe(
                                        (1, 150), (2, 1), (3, 30), (4, 20), (13, 150)
                                    ),
                                },
                                {
                                    "name": "Doble",
                                    "price": 8000,
                                    "recipe": self._recipe(
                                        (1, 300), (2, 1), (3, 60), (4, 20), (13, 150)
                                    ),
                                },
                                {
                                    "name": "Triple",
                                    "price": 10000,
                                    "recipe": self._recipe(
                                        (1, 450), (2, 1), (3, 90), (4, 30), (13, 150)
                                    ),
                                },
                            ],
                        },
                        {
                            "name": "Especialidad de la casa",
                            "children": [
                                {
                                    "name": "Simple",
                                    "price": 7500,
                                    "recipe": self._recipe(
                                        (1, 150),
                                        (7, 1),
                                        (3, 30),
                                        (8, 20),
                                        (4, 20),
                                        (13, 150),
                                    ),
                                },
                                {
                                    "name": "Doble",
                                    "price": 9500,
                                    "recipe": self._recipe(
                                        (1, 300), (7, 1), (3, 60), (8, 20), (13, 150)
                                    ),
                                },
                            ],
                        },
                    ]
                ),
                extra_ids=[2, 3],
                category="Hamburguesas",
            ),
            Product(
                2,
                "Bacon",
                self._build_options(
                    [
                        {
                            "name": "Grand",
                            "children": [
                                {
                                    "name": "Simple",
                                    "price": 7000,
                                    "recipe": self._recipe(
                                        (1, 150), (2, 1), (5, 30), (3, 30), (13, 150)
                                    ),
                                },
                                {
                                    "name": "Doble",
                                    "price": 9000,
                                    "recipe": self._recipe(
                                        (1, 300), (2, 1), (5, 60), (3, 60), (13, 150)
                                    ),
                                },
                                {
                                    "name": "Triple",
                                    "price": 11000,
                                    "recipe": self._recipe(
                                        (1, 450), (2, 1), (5, 90), (3, 90), (13, 150)
                                    ),
                                },
                            ],
                        },
                        {
                            "name": "BigBang",
                            "price": 15000,
                            "recipe": self._recipe(
                                (1, 600), (2, 2), (5, 120), (3, 120), (13, 300)
                            ),
                        },
                    ]
                ),
                extra_ids=[2, 6],
                category="Hamburguesas",
            ),
            Product(
                3,
                "Veggie",
                self._build_options(
                    [
                        {
                            "name": "Grand",
                            "children": [
                                {
                                    "name": "Simple",
                                    "price": 5000,
                                    "recipe": self._recipe((9, 150), (2, 1), (4, 30)),
                                },
                                {
                                    "name": "Doble",
                                    "price": 7000,
                                    "recipe": self._recipe((9, 300), (2, 1), (4, 30)),
                                },
                            ],
                        }
                    ]
                ),
                extra_ids=[],
                category="Hamburguesas",
            ),
            Product(
                4,
                "Sándwich de milanesa",
                self._build_options(
                    [
                        {
                            "name": "Clásico",
                            "price": 5500,
                            "recipe": self._recipe(
                                (10, 1), (2, 1), (4, 20), (11, 30), (13, 150)
                            ),
                        },
                        {
                            "name": "Completo",
                            "price": 6500,
                            "recipe": self._recipe(
                                (10, 1), (2, 1), (4, 20), (11, 30), (6, 1), (13, 150)
                            ),
                        },
                    ]
                ),
                extra_ids=[6, 2],
                category="Sándwiches",
            ),
            Product(
                5,
                "Gaseosa Coca-Cola",
                self._build_options(
                    [{"name": "500 ml", "price": 2000, "recipe": self._recipe((12, 1))}]
                ),
                extra_ids=[],
                category="Bebidas",
            ),
            Product(
                6,
                "Papas",
                self._build_options(
                    [
                        {
                            "name": "Individual",
                            "price": 3000,
                            "recipe": self._recipe((13, 150)),
                        },
                        {
                            "name": "Familiar",
                            "price": 5500,
                            "recipe": self._recipe((13, 400)),
                        },
                    ]
                ),
                extra_ids=[2],
                category="Guarniciones",
            ),
        ]
        self._extras = [
            Extra(1, "Cono de papas", 2500, "Guarniciones", self._recipe((13, 150))),
            Extra(2, "Cheddar", 600, "Agregados", self._recipe((3, 30))),
            Extra(3, "Bacon", 1000, "Carnes", self._recipe((5, 30))),
            Extra(4, "Aros", 2000, "Guarniciones", self._recipe((13, 120))),
            Extra(5, "Nuggets", 2500, "Guarniciones", self._recipe((10, 4))),
            Extra(6, "Huevo", 800, "Agregados", self._recipe((6, 1))),
            Extra(7, "Gaseosa Coca-Cola 500ml", 2000, "Bebidas", self._recipe((12, 1))),
        ]
        self._promos = [
            Promo(
                1,
                "Promo Pareja",
                14000,
                [
                    {"product_id": 1, "variant": "Grand / Doble", "quantity": 2},
                    {"product_id": 5, "variant": "500 ml", "quantity": 2},
                ],
                category="Para compartir",
            ),
            Promo(
                2,
                "Promo BigBang",
                17000,
                [
                    {"product_id": 2, "variant": "BigBang", "quantity": 1},
                    {"product_id": 6, "variant": "Individual", "quantity": 1},
                    {"product_id": 5, "variant": "500 ml", "quantity": 1},
                ],
                category="Para compartir",
            ),
        ]
        self._catalogs = {
            "productos": Catalog(
                "productos", ["Hamburguesas", "Sándwiches", "Bebidas", "Guarniciones"]
            ),
            "extras": Catalog(
                "extras", ["Agregados", "Carnes", "Guarniciones", "Bebidas"]
            ),
            "promos": Catalog("promos", ["Para compartir", "Individuales"]),
        }

    # ------------------------------------------------------------------
    # Catálogos de categorías (uno por dominio)
    # ------------------------------------------------------------------
    def get_catalog(self, name):
        catalog = self._catalogs.get(name)
        if catalog is None:
            raise BusinessError(f"No existe el catálogo '{name}'.")
        return catalog

    def get_categories(self, catalog_name):
        return list(self.get_catalog(catalog_name).items)

    def update_categories(self, catalog_name, items):
        catalog = self.get_catalog(catalog_name)
        cleaned = []
        for item in items:
            name = str(item or "").strip()
            if not name:
                raise BusinessError("Las categorías no pueden quedar vacías.")
            if any(normalize_text(c) == normalize_text(name) for c in cleaned):
                raise BusinessError(f"La categoría '{name}' está repetida.")
            cleaned.append(name)
        removed = [
            c
            for c in catalog.items
            if not any(normalize_text(c) == normalize_text(n) for n in cleaned)
        ]
        for category in removed:
            self._assert_category_unused(catalog_name, category)
        catalog.items = cleaned

    def _assert_category_unused(self, catalog_name, category):
        used = {
            "productos": [p.name for p in self.products if p.category == category],
            "extras": [e.name for e in self._extras if e.category == category],
            "promos": [p.name for p in self._promos if p.category == category],
        }.get(catalog_name, [])
        if used:
            raise BusinessError(
                f"No se puede borrar '{category}': la usan {', '.join(used)}."
            )

    # ------------------------------------------------------------------
    # Productos
    # ------------------------------------------------------------------
    def get_products(self):
        return [p for p in self.products if p.available]

    def get_all_products(self, search=""):
        search = normalize_text(search)
        return [
            p
            for p in self.products
            if search in normalize_text(p.name)
            or search in normalize_text(p.category)
        ]

    def add_product(self, name, category, options, extra_ids):
        name = self._validate_product(name, options, extra_ids)
        self.products.append(
            Product(
                id=self.next_id(self.products),
                name=name,
                options=self._build_options(options),
                extra_ids=list(extra_ids),
                category=(category or "").strip(),
            )
        )

    def update_product(self, product_id, name, category, options, extra_ids):
        product = self._find_product(product_id)
        name = self._validate_product(name, options, extra_ids, product_id)
        product.name = name
        product.category = (category or "").strip()
        product.options = self._build_options(options)
        product.extra_ids = list(extra_ids)

    def set_available(self, product_id, available):
        self._find_product(product_id).available = available

    def delete_product(self, product_id):
        self.products.remove(self._find_product(product_id))

    def get_extras_for(self, product):
        return [e for e in self._extras if e.id in product.extra_ids and e.available]

    # ------------------------------------------------------------------
    # Extras
    # ------------------------------------------------------------------
    def get_extras(self):
        return [e for e in self._extras if e.available]

    def get_all_extras(self, search=""):
        search = normalize_text(search)
        return [
            e
            for e in self._extras
            if search in normalize_text(e.name) or search in normalize_text(e.category)
        ]

    def add_extra(self, name, price, category, recipe):
        name, price = self._validate_extra(name, price)
        recipe = self._validate_recipe(recipe or [], name)
        self._extras.append(
            Extra(
                self.next_id(self._extras),
                name,
                price,
                (category or "").strip(),
                recipe,
            )
        )

    def update_extra(self, extra_id, name, price, category, recipe):
        extra = self._find_extra(extra_id)
        name, price = self._validate_extra(name, price, extra_id)
        extra.name = name
        extra.price = price
        extra.category = (category or "").strip()
        extra.recipe = self._validate_recipe(recipe or [], name)

    def set_extra_available(self, extra_id, available):
        self._find_extra(extra_id).available = available

    def delete_extra(self, extra_id):
        self._extras.remove(self._find_extra(extra_id))

    # ------------------------------------------------------------------
    # Promos
    # ------------------------------------------------------------------
    def get_promos(self):
        return [p for p in self._promos if p.available]

    def get_all_promos(self, search=""):
        search = normalize_text(search)
        return [
            p
            for p in self._promos
            if search in normalize_text(p.name) or search in normalize_text(p.category)
        ]

    def add_promo(self, name, category, price, items):
        name, price = self._validate_promo(name, price, items)
        self._promos.append(
            Promo(
                self.next_id(self._promos),
                name,
                price,
                self._copy_items(items),
                category=(category or "").strip(),
            )
        )

    def update_promo(self, promo_id, name, category, price, items):
        promo = self._find_promo(promo_id)
        name, price = self._validate_promo(name, price, items, promo_id)
        promo.name = name
        promo.category = (category or "").strip()
        promo.price = price
        promo.items = self._copy_items(items)

    def set_promo_available(self, promo_id, available):
        self._find_promo(promo_id).available = available

    def delete_promo(self, promo_id):
        self._promos.remove(self._find_promo(promo_id))

    def promo_total(self, items):
        """Lo que costarían los productos solos (para mostrar el ahorro)."""
        total = 0
        for item in items:
            leaf = self.find_leaf(item["product_id"], item["variant"])
            total += leaf.price * item["quantity"]
        return total

    @staticmethod
    def _copy_items(items):
        return [dict(item) for item in items]

    # ------------------------------------------------------------------
    # Disponibilidad derivada del stock (idea 7)
    # ------------------------------------------------------------------
    def _missing(self, recipe):
        """Problemas para producir una receta: insumos inhabilitados o sin stock.

        Devuelve frases listas para mostrar, ej: 'Carne (insumo inhabilitado)'.
        """
        problems = []
        for item in recipe:
            supply = self._supplies_model.get_supply(item["supply_id"])
            quantity = item.get("quantity") or 0
            if not supply.available:
                problems.append(f"{supply.name} (insumo inhabilitado)")
            elif supply.stock < quantity:
                problems.append(f"{supply.name} (stock insuficiente)")
        return problems

    def missing_supplies(self, option):
        return self._missing(option.recipe)

    def availability(self, item):
        """(disponible, faltantes) para un producto, una opción, hoja o extra."""
        if isinstance(item, Extra):
            missing = self._missing(item.recipe)
            return (not missing, missing)
        if isinstance(item, Product):
            leaves = item.leaves
        elif item.is_leaf:
            leaves = [item]
        else:
            leaves = item.leaves
        for leaf in leaves:
            if not self._missing(leaf.recipe):
                return (True, [])
        return (False, self._missing(leaves[0].recipe) if leaves else [])

    # ------------------------------------------------------------------
    # Árbol de opciones
    # ------------------------------------------------------------------
    @staticmethod
    def leaf_labels(product):
        """{etiqueta: hoja} para todas las hojas (ej: 'Grand / Doble')."""
        labels = {}

        def walk(options, path):
            for option in options:
                here = [*path, option.name]
                if option.is_leaf:
                    labels[" / ".join(here)] = option
                else:
                    walk(option.children, here)

        walk(product.options, [])
        return labels

    def find_leaf(self, product_id, variant):
        product = self._find_product(product_id)
        leaf = self.leaf_labels(product).get(variant)
        if leaf is None:
            raise BusinessError(f"La opción '{variant}' no existe en '{product.name}'.")
        return leaf

    # ------------------------------------------------------------------
    # Consumo congelado por línea de pedido (D10 + D11)
    # ------------------------------------------------------------------
    def line_consumption(self, line):
        """Insumos que consume una línea, calculados al momento de vender.

        Se guardan en el pedido para devolver exactamente lo mismo al cancelar,
        aunque la receta cambie después.
        """
        consumption = {}

        def add(recipe, times):
            for entry in recipe:
                supply_id = entry["supply_id"]
                consumption[supply_id] = (
                    consumption.get(supply_id, 0) + entry["quantity"] * times
                )

        if line.bundle:  # promo: explota los productos que incluye
            for item in line.bundle:
                leaf = self.find_leaf(item["product_id"], item["variant"])
                add(leaf.recipe, item["quantity"])
        else:
            product = self._find_product_by_name(line.name)
            leaf = self.leaf_labels(product).get(line.variant)
            if leaf is None:
                raise BusinessError(
                    f"La opción '{line.variant}' no existe en '{line.name}'."
                )
            add(leaf.recipe, 1)

        for extra_name, extra_quantity in line.extras.items():
            add(self._find_extra_by_name(extra_name).recipe, extra_quantity)

        return [
            {"supply_id": supply_id, "quantity": quantity * line.quantity}
            for supply_id, quantity in consumption.items()
        ]

    def _find_product_by_name(self, name):
        for product in self.products:
            if normalize_text(product.name) == normalize_text(name):
                return product
        raise BusinessError(f"El producto '{name}' ya no existe.")

    def _find_extra_by_name(self, name):
        for extra in self._extras:
            if normalize_text(extra.name) == normalize_text(name):
                return extra
        raise BusinessError(f"El extra '{name}' ya no existe.")

    def supply_usage(self, supply_id):
        """Productos y extras que usan un insumo en su receta."""
        usage = []
        for product in self.products:
            if any(
                e["supply_id"] == supply_id
                for leaf in product.leaves
                for e in leaf.recipe
            ):
                usage.append(product.name)
        for extra in self._extras:
            if any(e["supply_id"] == supply_id for e in extra.recipe):
                usage.append(extra.name)
        return usage

    # ------------------------------------------------------------------
    # Internos
    # ------------------------------------------------------------------
    @staticmethod
    def next_id(collection):
        if not collection:
            return 1
        return max((item.id for item in collection), default=0) + 1

    @staticmethod
    def _build_options(specs):
        """Construye la lista de Option a partir de datos simples."""
        return [
            Option(
                name=str(spec["name"]).strip(),
                price=float(spec.get("price") or 0),
                children=ProductModel._build_options(spec.get("children") or []),
                recipe=[dict(item) for item in spec.get("recipe") or []],
            )
            for spec in specs
        ]

    @staticmethod
    def _recipe(*pairs):
        return [
            {"supply_id": supply_id, "quantity": quantity}
            for supply_id, quantity in pairs
        ]

    def get_supplies(self):
        return self._supplies_model.get_supplies()

    def _validate_product(self, name, options, extra_ids, product_id=None):
        name = (name or "").strip()
        if not name:
            raise BusinessError("El nombre del producto no puede estar vacío.")
        for product in self.products:
            if product.id != product_id and normalize_text(
                product.name
            ) == normalize_text(name):
                raise BusinessError(
                    f"Ya existe un producto con el nombre '{product.name}'."
                )
        self._validate_options(options)
        for extra_id in extra_ids:
            self._find_extra(extra_id)
        return name

    def _validate_options(self, options, level=1):
        if not options:
            raise BusinessError("El producto necesita al menos una opción.")
        seen = set()
        for spec in options:
            name = str(spec.get("name") or "").strip()
            if not name:
                raise BusinessError(f"Falta el nombre de una opción del nivel {level}.")
            key = normalize_text(name)
            if key in seen:
                raise BusinessError(
                    f"La opción '{name}' está repetida en el mismo nivel."
                )
            seen.add(key)
            children = spec.get("children") or []
            if children:
                if spec.get("recipe"):
                    raise BusinessError(
                        f"'{name}' tiene sub-opciones: la receta se define en las "
                        "opciones finales."
                    )
                self._validate_options(children, level + 1)
            else:
                if (spec.get("price") or 0) < 0:
                    raise BusinessError(f"El precio de '{name}' no puede ser negativo.")
                if not spec.get("recipe"):
                    raise BusinessError(
                        f"'{name}' no tiene receta: no se puede saber de qué está "
                        "hecha. Agregale ingredientes con el botón de receta."
                    )
                self._validate_recipe(spec.get("recipe") or [], name)

    def _validate_recipe(self, recipe, name):
        if not recipe:
            raise BusinessError(
                f"'{name}' no tiene receta: no se puede saber de qué está hecha. "
                "Agregale ingredientes con el botón de receta."
            )
        seen = set()
        result = []
        for item in recipe:
            supply_id = item.get("supply_id")
            self._supplies_model.get_supply(supply_id)  # lanza si no existe
            quantity = item.get("quantity") or 0
            if quantity <= 0:
                raise BusinessError(
                    f"La cantidad de un ingrediente de '{name}' debe ser mayor a cero."
                )
            if supply_id in seen:
                raise BusinessError(f"'{name}' repite un ingrediente en su receta.")
            seen.add(supply_id)
            result.append({"supply_id": supply_id, "quantity": quantity})
        return result

    def _validate_extra(self, name, price, extra_id=None):
        name = (name or "").strip()
        if not name:
            raise BusinessError("El nombre del extra no puede estar vacío.")
        if price < 0:
            raise BusinessError("El precio del extra no puede ser negativo.")
        for extra in self._extras:
            if extra.id != extra_id and normalize_text(extra.name) == normalize_text(
                name
            ):
                raise BusinessError(f"Ya existe un extra con el nombre '{extra.name}'.")
        return name, price

    def _validate_promo(self, name, price, items, promo_id=None):
        name = (name or "").strip()
        if not name:
            raise BusinessError("El nombre de la promo no puede estar vacío.")
        for promo in self._promos:
            if promo.id != promo_id and normalize_text(promo.name) == normalize_text(
                name
            ):
                raise BusinessError(
                    f"Ya existe una promo con el nombre '{promo.name}'."
                )
        if price < 0:
            raise BusinessError("El precio de la promo no puede ser negativo.")
        if not items:
            raise BusinessError("La promo necesita al menos un producto.")
        seen = set()
        for item in items:
            self.find_leaf(item.get("product_id"), item.get("variant"))
            if (item.get("quantity") or 0) <= 0:
                raise BusinessError(
                    "La cantidad de cada producto debe ser mayor a cero."
                )
            key = (item["product_id"], item["variant"])
            if key in seen:
                raise BusinessError(f"'{item['variant']}' está repetido en la promo.")
            seen.add(key)

        return name, price

    def _find_product(self, product_id):
        for product in self.products:
            if product.id == product_id:
                return product
        raise BusinessError(f"Producto con ID {product_id} no encontrado.")

    def _find_extra(self, extra_id):
        for extra in self._extras:
            if extra.id == extra_id:
                return extra
        raise BusinessError(f"Extra con ID {extra_id} no encontrado.")

    def _find_promo(self, promo_id):
        for promo in self._promos:
            if promo.id == promo_id:
                return promo
        raise BusinessError(f"Promo con ID {promo_id} no encontrada.")
