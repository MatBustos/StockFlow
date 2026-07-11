import flet as ft
from models.product import Product
from utils.validators import ValidationError
from utils.formatters import format_currency
from gui.flet_widgets import COLORS, DataTable, show_snack, error_dialog, confirm_dialog
from gui.flet_widgets import BUTTON_PRIMARY, BUTTON_SUCCESS, BUTTON_DANGER, BUTTON_SECONDARY, BUTTON_GHOST
from gui.flet_categories import CategoryManagerDialog


class ProductsView(ft.Column):
    def __init__(self, app=None, page=None):
        self.app = app
        self._page = page

        self._dt = DataTable(columns=[
            {"key": "name", "label": "Nombre"},
            {"key": "category", "label": "Categoria"},
            {"key": "price", "label": "Precio"},
        ])

        self._search = ft.TextField(
            hint_text="Buscar por nombre o categoria...",
            prefix_icon=ft.Icons.SEARCH, dense=True,
            width=420, bgcolor=COLORS["card"], border_color=COLORS["border"],
            color=COLORS["text"],
            border_radius=10,
            text_size=13,
            on_submit=lambda e: self._do_search(),
        )

        def _btn(text, icon, style, handler):
            return ft.ElevatedButton(
                content=ft.Text(text, size=13),
                icon=icon,
                on_click=handler, style=style,
            )

        super().__init__(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.INVENTORY_2, size=28, color=COLORS["primary"]),
                    ft.Text("Productos", size=24, weight=ft.FontWeight.BOLD,
                            color=COLORS["text"]),
                ]),
                ft.Row([
                    self._search,
                    ft.ElevatedButton(
                        content=ft.Text("Limpiar", size=13),
                        on_click=lambda e: self._load(),
                        style=BUTTON_GHOST,
                    ),
                    ft.Container(expand=True),
                    _btn("Categorias", ft.Icons.CATEGORY, BUTTON_SECONDARY, lambda e: self._manage_cats()),
                    _btn("Nuevo", ft.Icons.ADD, BUTTON_SUCCESS, lambda e: self._add()),
                    _btn("Editar", ft.Icons.EDIT, BUTTON_PRIMARY, lambda e: self._edit()),
                    _btn("Eliminar", ft.Icons.DELETE, BUTTON_DANGER, lambda e: self._delete()),
                ], spacing=8),
                ft.Container(content=self._dt, expand=True),
            ],
            spacing=14, expand=True,
        )
        self._load()

    def _load(self):
        products = self.app.product_service.get_all_products()
        data = [{"id": str(p.id), "name": p.name,
                 "category": p.category_name or "",
                 "price": format_currency(p.price)}
                for p in products]
        self._dt.set_data(data)

    def _do_search(self):
        q = self._search.value.strip()
        if not q:
            self._load()
            return
        products = self.app.product_service.search_products(q)
        data = [{"id": str(p.id), "name": p.name,
                 "category": p.category_name or "",
                 "price": format_currency(p.price)}
                for p in products]
        self._dt.set_data(data)

    def _add(self):
        ProductFormDialog(self._page, self.app.category_repo, on_save=lambda p: (
            self.app.product_service.add_product(p), self._load(),
            show_snack(self._page, "Producto creado")
        ))

    def _edit(self):
        sel = self._dt.get_selected()
        if not sel:
            error_dialog(self._page, "Error", "Seleccione un producto")
            return
        p = self.app.product_service.get_product(int(sel["id"]))
        if p:
            ProductFormDialog(self._page, self.app.category_repo, product=p,
                              on_save=lambda p: (
                                  self.app.product_service.update_product(p), self._load(),
                                  show_snack(self._page, "Producto actualizado")
                              ))

    def _delete(self):
        sel = self._dt.get_selected()
        if not sel:
            error_dialog(self._page, "Error", "Seleccione un producto")
            return
        confirm_dialog(self._page, "Eliminar", f"Eliminar '{sel['name']}'?", lambda: (
            self.app.product_service.delete_product(int(sel["id"])),
            self._load(), show_snack(self._page, "Producto eliminado")
        ))

    def _manage_cats(self):
        CategoryManagerDialog(self._page, self.app.category_repo)
        self._load()


class ProductFormDialog:
    def __init__(self, page, cat_repo, product=None, on_save=None):
        self._page = page
        self._repo = cat_repo
        self._product = product
        self._on_save = on_save

        cats = cat_repo.get_for_combo()
        self._cat_map = {c["name"]: c["id"] for c in cats}
        cat_names = [c["name"] for c in cats]

        def _field(label, hint="", w=300, num=False):
            return ft.TextField(
                label=label, hint_text=hint, width=w, dense=True,
                bgcolor=COLORS["bg"], color=COLORS["text"],
                border_color=COLORS["border"],
                border_radius=10,
                text_size=13,
                label_style=ft.TextStyle(size=12, color=COLORS["text_secondary"]),
                keyboard_type=ft.KeyboardType.NUMBER if num else None,
            )

        self._name = _field("Nombre *", w=440)
        self._sku = _field("SKU *", w=440)
        self._desc = _field("Descripcion", w=440)
        self._price = _field("Precio *", w=210, num=True)
        self._stock = _field("Stock *", w=210, num=True)
        self._reorder = _field("Nivel Reposicion", w=210, num=True)
        self._cat_dd = ft.Dropdown(
            label="Categoria",
            options=[ft.dropdown.Option(n) for n in cat_names],
            width=320, dense=True,
            bgcolor=COLORS["bg"], color=COLORS["text"],
            border_color=COLORS["border"],
            border_radius=10,
            text_size=13,
            label_style=ft.TextStyle(size=12, color=COLORS["text_secondary"]),
        )
        if cat_names:
            self._cat_dd.value = cat_names[0]

        if product:
            self._name.value = product.name
            self._sku.value = product.sku
            self._sku.disabled = True
            self._desc.value = product.description or ""
            self._price.value = str(product.price)
            self._stock.value = str(product.stock)
            self._reorder.value = str(product.reorder_level)
            if product.category_name:
                self._cat_dd.value = product.category_name

        def save(e):
            try:
                cat_name = self._cat_dd.value or ""
                cat_id = self._cat_map.get(cat_name)
                prod = Product(
                    id=product.id if product else None,
                    name=self._name.value.strip(),
                    sku=self._sku.value.strip().upper(),
                    description=self._desc.value.strip(),
                    price=float(self._price.value or 0),
                    stock=int(self._stock.value or 0),
                    category_id=cat_id,
                    reorder_level=int(self._reorder.value or 5),
                )
                if on_save:
                    on_save(prod)
                page.pop_dialog()
            except (ValueError, ValidationError) as e:
                error_dialog(page, "Error", str(e))

        def close(e):
            page.pop_dialog()

        dlg = ft.AlertDialog(
            title=ft.Text("Editar Producto" if product else "Nuevo Producto",
                          size=18, weight=ft.FontWeight.BOLD,
                          color=COLORS["text"]),
            content=ft.Container(
                width=520,
                height=460,
                content=ft.Column([
                    self._name, self._sku, self._desc,
                    ft.Row([self._cat_dd,
                            ft.IconButton(ft.Icons.ADD, tooltip="Categorias",
                                          on_click=lambda e: self._open_cats(),
                                          icon_color=COLORS["primary"])]),
                    ft.Row([self._price, self._stock]), self._reorder,
                    ft.Row([
                        ft.TextButton(content=ft.Text("Cancelar", size=13),
                                      on_click=close),
                        ft.ElevatedButton("Guardar", on_click=save,
                                          style=BUTTON_SUCCESS),
                    ], alignment=ft.MainAxisAlignment.END),
                ], spacing=6, alignment=ft.MainAxisAlignment.SPACE_EVENLY, scroll=ft.ScrollMode.AUTO),
            ),
            shape=ft.RoundedRectangleBorder(radius=14),
            bgcolor=COLORS["surface"],
            title_padding=ft.Padding(24, 16, 24, 2),
            content_padding=ft.Padding(24, 4, 24, 8),
            actions_padding=ft.Padding(20, 8, 20, 8),
        )
        page.show_dialog(dlg)

    def _open_cats(self):
        CategoryManagerDialog(self._page, self._repo)
        cats = self._repo.get_for_combo()
        self._cat_map = {c["name"]: c["id"] for c in cats}
        cat_names = [c["name"] for c in cats]
        self._cat_dd.options = [ft.dropdown.Option(n) for n in cat_names]
        if cat_names:
            self._cat_dd.value = cat_names[0]
        self._page.update()
