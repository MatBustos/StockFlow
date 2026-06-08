import tkinter as tk
from tkinter import ttk, messagebox
from gui.widgets.data_table import DataTable
from gui.widgets.search_bar import SearchBar
from gui.widgets.form_fields import ValidatedEntry, ValidatedCombo
from utils.constants import FONT_FAMILY, FONT_SIZE_TITLE, FONT_SIZE_NORMAL
from utils.formatters import format_currency
from services.product_service import ValidationError


class ProductListFrame(ttk.Frame):
    def __init__(self, parent, product_service, category_repo, on_edit=None):
        super().__init__(parent)
        self.product_service = product_service
        self.category_repo = category_repo
        self.on_edit = on_edit

        self._build_header()
        self._build_toolbar()
        self._build_table()

    def _build_header(self):
        header = ttk.Frame(self)
        header.pack(fill=tk.X, padx=20, pady=(20, 10))
        ttk.Label(header, text="Productos", font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold")).pack(side=tk.LEFT)

    def _build_toolbar(self):
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=20, pady=(0, 10))

        self.search_bar = SearchBar(toolbar, on_search=self._on_search)
        self.search_bar.pack(side=tk.LEFT)

        btn_frame = ttk.Frame(toolbar)
        btn_frame.pack(side=tk.RIGHT)

        self.add_btn = ttk.Button(btn_frame, text="Agregar Producto", command=self._on_add)
        self.add_btn.pack(side=tk.LEFT, padx=2)

        self.edit_btn = ttk.Button(btn_frame, text="Editar", command=self._on_edit)
        self.edit_btn.pack(side=tk.LEFT, padx=2)

        self.delete_btn = ttk.Button(btn_frame, text="Eliminar", command=self._on_delete)
        self.delete_btn.pack(side=tk.LEFT, padx=2)

    def _build_table(self):
        columns = [
            ("id", "ID", 50),
            ("sku", "SKU", 100),
            ("name", "Nombre", 200),
            ("price", "Precio", 80),
            ("stock", "Stock", 70),
            ("reorder", "Reposición", 70),
            ("status", "Estado", 90),
        ]
        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        self.table = DataTable(table_frame, columns, on_select=self._on_row_select)
        self.table.pack(fill=tk.BOTH, expand=True)

    def refresh(self, query=""):
        try:
            if query:
                products = self.product_service.search_products(query)
            else:
                products = self.product_service.get_all_products()

            rows_with_tags = []
            for p in products:
                if p.stock_quantity == 0:
                    status, tag = "SIN STOCK", "out_stock"
                elif p.stock_quantity <= p.reorder_level:
                    status, tag = "BAJO", "low_stock"
                else:
                    status, tag = "OK", "ok_stock"

                rows_with_tags.append((
                    (p.id, p.sku, p.name, format_currency(p.unit_price),
                     p.stock_quantity, p.reorder_level, status),
                    tag,
                ))
            self.table.set_data_with_tags(rows_with_tags)
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar productos: {e}")

    def _on_search(self, query):
        self.refresh(query)

    def _on_add(self):
        dialog = ProductFormDialog(self, self.product_service, self.category_repo)
        self.wait_window(dialog)
        if dialog.result:
            self.refresh()

    def _on_edit(self):
        product_id = self.table.get_selected_id()
        if not product_id:
            messagebox.showwarning("Sin selección", "Seleccione un producto para editar.")
            return
        product = self.product_service.get_product(int(product_id))
        if product:
            dialog = ProductFormDialog(
                self, self.product_service, self.category_repo, product=product
            )
            self.wait_window(dialog)
            if dialog.result:
                self.refresh()

    def _on_delete(self):
        product_id = self.table.get_selected_id()
        if not product_id:
            messagebox.showwarning("Sin selección", "Seleccione un producto para eliminar.")
            return
        product = self.product_service.get_product(int(product_id))
        if product:
            if messagebox.askyesno(
                "Confirmar eliminación",
                f"¿Eliminar producto '{product.name}' (SKU: {product.sku})?\n\n"
                "Se ocultará el producto pero se conservará el historial de pedidos.",
            ):
                try:
                    self.product_service.delete_product(product.id)
                    self.refresh()
                except Exception as e:
                    messagebox.showerror("Error", f"Error al eliminar producto: {e}")

    def _on_row_select(self, values):
        pass


class ProductFormDialog(tk.Toplevel):
    def __init__(self, parent, product_service, category_repo, product=None):
        super().__init__(parent)
        self.product_service = product_service
        self.category_repo = category_repo
        self.product = product
        self.result = None

        self.title("Editar Producto" if product else "Agregar Nuevo Producto")
        self.geometry("450x400")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._build_form()
        if product:
            self._populate()

    def _build_form(self):
        main = ttk.Frame(self, padding=20)
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="Detalles del Producto", font=(FONT_FAMILY, 13, "bold")).pack(anchor=tk.W, pady=(0, 15))

        self.name_field = ValidatedEntry(main, "Nombre:")
        self.name_field.pack(fill=tk.X, pady=3)

        self.sku_field = ValidatedEntry(main, "SKU:")
        self.sku_field.pack(fill=tk.X, pady=3)

        self.price_field = ValidatedEntry(main, "Precio ($):")
        self.price_field.pack(fill=tk.X, pady=3)

        self.reorder_field = ValidatedEntry(main, "Nivel Reposición:")
        self.reorder_field.pack(fill=tk.X, pady=3)

        self.stock_field = ValidatedEntry(main, "Stock Inicial:")
        self.stock_field.pack(fill=tk.X, pady=3)

        categories = self.category_repo.get_all()
        cat_names = ["(Ninguna)"] + [c.name for c in categories]
        self._categories = categories

        self.category_combo = ValidatedCombo(main, "Categoría:", values=cat_names)
        self.category_combo.pack(fill=tk.X, pady=3)

        self.desc_field = ValidatedEntry(main, "Descripción:")
        self.desc_field.pack(fill=tk.X, pady=3)

        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        ttk.Button(btn_frame, text="Cancelar", command=self.destroy).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Guardar", command=self._on_save).pack(side=tk.RIGHT)

    def _populate(self):
        p = self.product
        self.name_field.set(p.name)
        self.sku_field.set(p.sku)
        self.price_field.set(str(p.unit_price))
        self.reorder_field.set(str(p.reorder_level))
        self.stock_field.set(str(p.stock_quantity))
        self.desc_field.set(p.description or "")

        if p.category_id:
            cat = self.category_repo.get_by_id(p.category_id)
            if cat:
                self.category_combo.set(cat.name)

        self.stock_field.set_state("disabled")

    def _on_save(self):
        try:
            name = self.name_field.get()
            sku = self.sku_field.get()
            price = self.price_field.get()
            reorder = self.reorder_field.get()
            stock = self.stock_field.get()
            desc = self.desc_field.get()

            cat_name = self.category_combo.get()
            category_id = None
            if cat_name and cat_name != "(Ninguna)":
                for c in self._categories:
                    if c.name == cat_name:
                        category_id = c.id
                        break

            if self.product:
                self.product.name = name
                self.product.sku = sku
                self.product.unit_price = float(price) if price else 0
                self.product.reorder_level = int(reorder) if reorder else 10
                self.product.category_id = category_id
                self.product.description = desc
                self.product_service.update_product(self.product)
            else:
                self.product_service.add_product(
                    name=name,
                    sku=sku,
                    price=float(price) if price else 0,
                    category_id=category_id,
                    reorder_level=int(reorder) if reorder else 10,
                    description=desc,
                    stock_quantity=int(stock) if stock else 0,
                )

            self.result = True
            self.destroy()

        except (ValidationError, ValueError) as e:
            messagebox.showwarning("Error de validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar producto: {e}")
