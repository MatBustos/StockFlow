import flet as ft

from src.config.theme import COLORS
from src.model.product_model import options_to_specs
from src.utils.exceptions import BusinessError
from src.utils.formatters import qty
from src.view.components.catalog_dialog import CatalogDialog
from src.view.components.error_dialog import show_error
from src.view.components.extras_dialog import ExtrasDialog
from src.view.components.recipe_dialog import RecipeDialog
from src.view.components.save_button import refresh_save_button, save_button


class ProductFormDialog(ft.AlertDialog):
    """Alta y edición de un producto con su árbol de opciones libre.

    El jefe de negocio define la profundidad que quiera:
    Burger Cheese → Grand → Doble, o Burger Cheese → BigBang (sin hijos).
    """

    def __init__(self, on_save, extras, supplies, get_categories, save_categories, product=None):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._on_save = on_save
        self._product = product
        self._extras = extras
        self._supplies = supplies
        self._get_categories = get_categories
        self._save_categories = save_categories
        self._extra_ids = set(product.extra_ids) if product else set()

        self._specs = (
            options_to_specs(product.options)
            if product
            else [{"name": "", "price": "", "children": []}]
        )
        self._prices_to_text(self._specs)

        self._name = ft.TextField(
            label="Nombre",
            value=product.name if product else "",
            color=COLORS["text"],
            hint_text="Ej: Burger Cheese",
            on_change=lambda e: self._update_button(),
        )
        self._category = ft.Dropdown(
            label="Categoría",
            value=product.category if product else None,
            options=[ft.dropdown.Option(c, c) for c in self._get_categories()],
            expand=True,
        )
        self._tree = ft.Column(expand=True, spacing=4)
        self._extras_summary = ft.Text("", color=COLORS["text"], expand=True)
        self._extras_button = ft.TextButton(
            "Elegir extras",
            icon=ft.Icons.CHECKLIST,
            on_click=lambda e: self._open_extras(),
        )
        self._button = save_button(lambda e: self._save())
        self._refresh()

        self.title = ft.Text(
            "Editar Producto" if product else "Nuevo Producto", color=COLORS["text"]
        )
        self.content = ft.Container(
            height=520,
            width=560,
            content=ft.Column(
                [
                    self._name,
                    ft.Row(
                        [
                            self._category,
                            ft.IconButton(
                                ft.Icons.LIST_ALT,
                                icon_size=18,
                                tooltip="Administrar categorías",
                                on_click=lambda e: self._open_catalog(),
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Row(
                        [
                            self._section_label("OPCIONES"),
                            ft.IconButton(
                                ft.Icons.ADD,
                                icon_size=18,
                                tooltip="Agregar opción",
                                on_click=lambda e: self._add_node(self._specs),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    self._tree,
                    self._section_label("EXTRAS PERMITIDOS"),
                    ft.Row(
                        [self._extras_summary, self._extras_button],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            self._button,
        ]
        self._update_button()

    # ------------------------------------------------------------------
    # Validación en vivo
    # ------------------------------------------------------------------
    def _valid(self):
        if not (self._name.value or "").strip():
            return False
        return self._any_sellable(self._specs)

    def _any_sellable(self, nodes):
        """Al menos una opción final con precio: si no, no hay nada que vender."""
        for node in nodes:
            if node.get("children"):
                if self._any_sellable(node["children"]):
                    return True
            elif str(node.get("price") or "").strip():
                return True
        return False

    def _update_button(self):
        refresh_save_button(self._button, self._valid())

    def _edit_node(self, node, field, value):
        node[field] = value
        self._update_button()

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    @staticmethod
    def _section_label(text):
        return ft.Text(text, size=12, weight=ft.FontWeight.BOLD, color=COLORS["accent"])

    @staticmethod
    def _prices_to_text(nodes):
        for node in nodes:
            node["price"] = qty(node["price"]) if node["price"] else ""
            ProductFormDialog._prices_to_text(node["children"])

    def _refresh(self):
        self._tree.controls = self._node_rows(self._specs, 0)
        self._update_button()
        names = [extra.name for extra in self._extras if extra.id in self._extra_ids]
        if not names:
            self._extras_summary.value = "Ninguno"
        else:
            shown = ", ".join(names[:4])
            rest = len(names) - 4
            self._extras_summary.value = shown + (f"  y {rest} más" if rest > 0 else "")

    def _node_rows(self, nodes, depth):
        rows = []
        for index, node in enumerate(nodes):
            rows.append(self._node_row(nodes, index, depth))
            if node["children"]:
                rows.extend(self._node_rows(node["children"], depth + 1))
        return rows

    def _node_row(self, nodes, index, depth):
        node = nodes[index]
        is_leaf = not node["children"]
        return ft.Row(
            [
                ft.Container(width=depth * 22),
                ft.TextField(
                    label=f"Opción (nivel {depth + 1})",
                    value=node["name"],
                    expand=True,
                    dense=True,
                    on_change=lambda e, node=node: self._edit_node(
                        node, "name", e.control.value
                    ),
                ),
                ft.TextField(
                    label="Precio ($)",
                    value=node["price"],
                    width=110,
                    dense=True,
                    visible=is_leaf,
                    on_change=lambda e, node=node: self._edit_node(
                        node, "price", e.control.value
                    ),
                ),
                ft.IconButton(
                    ft.Icons.SET_MEAL,
                    icon_size=18,
                    tooltip="Receta",
                    visible=is_leaf,
                    on_click=lambda e, node=node: self._open_recipe(node),
                ),
                ft.IconButton(
                    ft.Icons.ADD,
                    icon_size=18,
                    tooltip=f"Agregar sub-opción (nivel {depth + 2})",
                    on_click=lambda e, nodes=nodes, index=index: self._add_child(
                        nodes, index
                    ),
                ),
                ft.IconButton(
                    ft.Icons.DELETE,
                    icon_size=18,
                    icon_color=COLORS["error"],
                    tooltip="Eliminar opción",
                    on_click=lambda e, nodes=nodes, index=index: self._remove_node(
                        nodes, index
                    ),
                ),
            ],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    # ------------------------------------------------------------------
    # Edición del árbol
    # ------------------------------------------------------------------
    def _add_node(self, nodes):
        nodes.append({"name": "", "price": "", "children": []})
        self._refresh()
        self.update()

    def _add_child(self, nodes, index):
        node = nodes[index]
        node["children"].append({"name": "", "price": "", "children": []})
        node["price"] = ""  # deja de ser hoja: el precio pasa a los hijos
        self._refresh()
        self.update()

    def _remove_node(self, nodes, index):
        nodes.pop(index)
        self._refresh()
        self.update()

    def _open_extras(self):
        def save(selected):
            self._extra_ids = set(selected)
            self._refresh()
            self.update()

        self.page.show_dialog(ExtrasDialog(self._extras, self._extra_ids, save))

    # ------------------------------------------------------------------
    # Guardado
    # ------------------------------------------------------------------
    def _read_options(self):
        return self._read_nodes(self._specs)

    def _open_catalog(self):
        def save(items):
            self._save_categories(items)
            self._refresh_categories()
            self.update()

        self.page.show_dialog(
            CatalogDialog("Categorías de productos", self._get_categories(), save)
        )

    def _refresh_categories(self):
        categories = self._get_categories()
        self._category.options = [ft.dropdown.Option(c, c) for c in categories]
        if self._category.value not in categories:
            self._category.value = None

    def _open_recipe(self, node):
        def save(recipe):
            node["recipe"] = recipe
            self._refresh()
            self.update()

        self.page.show_dialog(RecipeDialog(self._supplies, node, save))

    def _read_nodes(self, nodes):
        result = []
        for node in nodes:
            children = self._read_nodes(node["children"])
            price = 0
            if not children:
                try:
                    price = float(str(node["price"]).replace(",", "."))
                except ValueError:
                    raise BusinessError(
                        f"Precio inválido para '{node['name'].strip() or 'sin nombre'}'"
                    )
            result.append(
                {
                    "name": node["name"],
                    "price": price,
                    "children": children,
                    "recipe": [dict(item) for item in node.get("recipe") or []],
                }
            )
        return result

    def _save(self):
        try:
            self._on_save(
                self._product.id if self._product else None,
                self._name.value,
                self._category.value,
                self._read_options(),
                sorted(self._extra_ids),
            )
        except BusinessError as err:
            show_error(self.page, str(err))
            return
        self.page.pop_dialog()
