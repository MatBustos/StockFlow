import customtkinter as ctk
from tkinter import messagebox
from typing import Optional

from models.product import Product
from utils.validators import ValidationError
from gui.widgets.data_table import DataTable
from gui.widgets.search_bar import SearchBar
from gui.widgets.form_fields import ValidatedEntry, ValidatedCombo
from gui.category_dialogs import CategoryManagerDialog, CategoryFormDialog
from utils.constants import COLORS, FONTS, DEFAULT_SEARCH_FIELDS
from utils.formatters import format_currency


class ProductFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, product: Optional[Product] = None,
                 category_repo=None, on_save=None):
        super().__init__(parent)
        self.product = product
        self._cat_repo = category_repo
        self.on_save = on_save
        self.result = None

        self.title("Editar Producto" if product else "Nuevo Producto")
        self.geometry("480x520")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])
        self.grab_set()

        self._build_ui()

        if product:
            self._load_product()

    def _build_ui(self):
        container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        title = ctk.CTkLabel(
            container, text=self.title(), font=FONTS["subheading"],
            text_color=COLORS["text_primary"],
        )
        title.pack(pady=(0, 15))

        self._name_field = ValidatedEntry(
            container, label="Nombre *", placeholder="Nombre del producto",
            width=420,
        )
        self._name_field.pack(pady=5)

        self._sku_field = ValidatedEntry(
            container, label="SKU *", placeholder="Ej: PROD-001",
            width=420,
        )
        self._sku_field.pack(pady=5)

        cat_frame = ctk.CTkFrame(container, fg_color="transparent")
        cat_frame.pack(pady=5, fill="x")
        self._category_combo = ValidatedCombo(
            cat_frame, label="Categoria", values=[], width=310,
        )
        self._category_combo.pack(side="left")

        cat_btn = ctk.CTkButton(
            cat_frame, text="+", command=self._manage_categories,
            width=40, height=34, font=("Segoe UI", 14, "bold"),
            fg_color=COLORS["accent_blue"], hover_color="#0a2a4a",
            text_color="#ffffff",
        )
        cat_btn.pack(side="left", padx=(10, 0))

        price_frame = ctk.CTkFrame(container, fg_color="transparent")
        price_frame.pack(pady=5, fill="x")
        self._price_field = ValidatedEntry(
            price_frame, label="Precio *", placeholder="0.00",
            width=200,
        )
        self._price_field.pack(side="left")
        self._stock_field = ValidatedEntry(
            price_frame, label="Stock *", placeholder="0",
            width=200,
        )
        self._stock_field.pack(side="left", padx=(20, 0))

        self._reorder_field = ValidatedEntry(
            container, label="Nivel de Reposicion *", placeholder="5",
            width=200,
        )
        self._reorder_field.pack(pady=5)

        self._desc_field = ValidatedEntry(
            container, label="Descripcion", placeholder="Opcional",
            width=420,
        )
        self._desc_field.pack(pady=5)

        self._load_categories()

        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(pady=(20, 0))

        save_btn = ctk.CTkButton(
            btn_frame, text="Guardar", command=self._save,
            width=140, height=38, font=("Segoe UI", 13, "bold"),
            fg_color=COLORS["accent_green"], hover_color="#27ae60",
            text_color="#ffffff",
        )
        save_btn.pack(side="left", padx=5)

        cancel_btn = ctk.CTkButton(
            btn_frame, text="Cancelar", command=self.destroy,
            width=140, height=38, font=("Segoe UI", 13),
            fg_color=COLORS["text_muted"], hover_color="#95a5a6",
            text_color="#ffffff",
        )
        cancel_btn.pack(side="left", padx=5)

    def _load_categories(self):
        cats = self._cat_repo.get_for_combo()
        values = [c["name"] for c in cats]
        self._cat_objects = {c["name"]: c["id"] for c in cats}
        self._category_combo.set_values(values)
        if values:
            self._category_combo.set(values[0])

    def _load_product(self):
        self._name_field.set(self.product.name)
        self._sku_field.set(self.product.sku)
        self._price_field.set(str(self.product.price))
        self._stock_field.set(str(self.product.stock))
        self._reorder_field.set(str(self.product.reorder_level))
        self._desc_field.set(self.product.description or "")
        if self.product.category_name:
            self._category_combo.set(self.product.category_name)
        self._sku_field.set_state("readonly")

    def _manage_categories(self):
        CategoryManagerDialog(self, self._cat_repo)
        self._load_categories()

    def _save(self):
        try:
            cat_name = self._category_combo.get()
            cat_id = self._cat_objects.get(cat_name)

            product = Product(
                id=self.product.id if self.product else None,
                name=self._name_field.get().strip(),
                sku=self._sku_field.get().strip().upper(),
                description=self._desc_field.get().strip(),
                price=float(self._price_field.get() or 0),
                stock=int(self._stock_field.get() or 0),
                category_id=cat_id,
                reorder_level=int(self._reorder_field.get() or 5),
            )
            self.result = product
            if self.on_save:
                self.on_save(product)
            self.destroy()
        except ValueError as e:
            messagebox.showwarning("Validacion", f"Dato invalido: {e}", parent=self)
        except Exception as e:
            messagebox.showwarning("Error", str(e), parent=self)


class ProductListFrame(ctk.CTkFrame):
    def __init__(self, parent, app=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header, text="Productos", font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w")

        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")

        cat_btn = ctk.CTkButton(
            btn_frame, text="Categorias", command=self._manage_categories,
            width=110, height=34, font=("Segoe UI", 12),
            fg_color=COLORS["accent_blue"], hover_color="#0a2a4a",
            text_color="#ffffff",
        )
        cat_btn.pack(side="left", padx=5)

        add_btn = ctk.CTkButton(
            btn_frame, text="+ Nuevo Producto", command=self._add_product,
            width=140, height=34, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["accent_green"], hover_color="#27ae60",
            text_color="#ffffff",
        )
        add_btn.pack(side="left", padx=5)

        self._search = SearchBar(
            self, fields=DEFAULT_SEARCH_FIELDS,
            on_search=self._on_search, on_clear=self._load_products,
        )
        self._search.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        columns = [
            {"key": "id", "label": "ID", "width": 50, "anchor": "e"},
            {"key": "name", "label": "Nombre", "width": 180},
            {"key": "sku", "label": "SKU", "width": 100},
            {"key": "category_name", "label": "Categoria", "width": 120},
            {"key": "price", "label": "Precio", "width": 90, "anchor": "e"},
            {"key": "stock", "label": "Stock", "width": 80, "anchor": "e"},
            {"key": "reorder_level", "label": "Repo.", "width": 70, "anchor": "e"},
            {"key": "description", "label": "Descripcion", "width": 200},
        ]
        self._table = DataTable(self, columns=columns, height=16, on_row_select=self._on_select)
        self._table.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))

        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))

        self._edit_btn = ctk.CTkButton(
            action_frame, text="Editar", command=self._edit_product,
            width=100, height=34, font=("Segoe UI", 12),
            fg_color=COLORS["accent_blue"], hover_color="#0a2a4a",
            text_color="#ffffff", state="disabled",
        )
        self._edit_btn.pack(side="left", padx=(0, 10))

        self._delete_btn = ctk.CTkButton(
            action_frame, text="Eliminar", command=self._delete_product,
            width=100, height=34, font=("Segoe UI", 12),
            fg_color=COLORS["accent_red"], hover_color="#c0392b",
            text_color="#ffffff", state="disabled",
        )
        self._delete_btn.pack(side="left")

        self._load_products()

    def _on_select(self, row):
        has_selection = row is not None
        state = "normal" if has_selection else "disabled"
        self._edit_btn.configure(state=state)
        self._delete_btn.configure(state=state)

    def _load_products(self):
        products = self.app.product_service.get_all_products()
        data = []
        for p in products:
            data.append({
                "id": p.id, "name": p.name, "sku": p.sku,
                "category_name": p.category_name, "price": format_currency(p.price),
                "stock": p.stock, "reorder_level": p.reorder_level,
                "description": p.description or "",
            })
        self._table.set_data(data)
        self._on_select(None)

    def _on_search(self, field, value):
        if not value:
            self._load_products()
            return
        products = self.app.product_service.search_products(value)
        data = []
        for p in products:
            data.append({
                "id": p.id, "name": p.name, "sku": p.sku,
                "category_name": p.category_name, "price": format_currency(p.price),
                "stock": p.stock, "reorder_level": p.reorder_level,
                "description": p.description or "",
            })
        self._table.set_data(data)
        self._on_select(None)

    def _add_product(self):
        dialog = ProductFormDialog(
            self, category_repo=self.app.category_repo,
            on_save=self._save_new_product,
        )

    def _save_new_product(self, product: Product):
        try:
            self.app.product_service.add_product(product)
            self._load_products()
        except ValidationError as e:
            messagebox.showerror("Error", str(e), parent=self)

    def _edit_product(self):
        sel = self._table.get_selected()
        if not sel:
            return
        product = self.app.product_service.get_product(sel["id"])
        if not product:
            return
        dialog = ProductFormDialog(
            self, product=product, category_repo=self.app.category_repo,
            on_save=self._save_edit_product,
        )

    def _save_edit_product(self, product: Product):
        try:
            self.app.product_service.update_product(product)
            self._load_products()
        except ValidationError as e:
            messagebox.showerror("Error", str(e), parent=self)

    def _delete_product(self):
        sel = self._table.get_selected()
        if not sel:
            return
        if messagebox.askyesno("Confirmar", f"Eliminar '{sel['name']}'?", parent=self):
            self.app.product_service.delete_product(sel["id"])
            self._load_products()

    def _manage_categories(self):
        dialog = CategoryManagerDialog(self, self.app.category_repo)
        self.wait_window(dialog)
        self._load_products()
