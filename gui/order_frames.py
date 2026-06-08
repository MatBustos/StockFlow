import tkinter as tk
from tkinter import ttk, messagebox
from gui.widgets.data_table import DataTable
from gui.widgets.form_fields import ValidatedEntry
from utils.constants import FONT_FAMILY, FONT_SIZE_TITLE
from utils.formatters import format_currency, format_date
from services.product_service import ValidationError
from services.order_service import InsufficientStockError


class OrderCreationFrame(ttk.Frame):
    def __init__(self, parent, order_service, product_service):
        super().__init__(parent)
        self.order_service = order_service
        self.product_service = product_service
        self._order_items = []

        self._build_form()
        self._build_items_section()
        self._build_buttons()

    def refresh(self):
        self._refresh_product_list()

    def _build_form(self):
        header = ttk.Frame(self)
        header.pack(fill=tk.X, padx=20, pady=(20, 10))
        ttk.Label(header, text="Crear Pedido", font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold")).pack(side=tk.LEFT)

        form = ttk.LabelFrame(self, text="Detalles del Pedido", padding=10)
        form.pack(fill=tk.X, padx=20, pady=(0, 10))

        row1 = ttk.Frame(form)
        row1.pack(fill=tk.X, pady=3)
        ttk.Label(row1, text="Nombre Cliente:", width=15, anchor=tk.W).pack(side=tk.LEFT)
        self.customer_var = tk.StringVar()
        ttk.Entry(row1, textvariable=self.customer_var, width=40).pack(side=tk.LEFT, padx=(0, 20))

        ttk.Label(row1, text="Notas:", width=8, anchor=tk.W).pack(side=tk.LEFT)
        self.notes_var = tk.StringVar()
        ttk.Entry(row1, textvariable=self.notes_var, width=30).pack(side=tk.LEFT)

    def _build_items_section(self):
        item_frame = ttk.LabelFrame(self, text="Agregar Ítem", padding=10)
        item_frame.pack(fill=tk.X, padx=20, pady=(0, 10))

        row = ttk.Frame(item_frame)
        row.pack(fill=tk.X)

        ttk.Label(row, text="Producto:", width=8).pack(side=tk.LEFT)
        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(row, textvariable=self.product_var, state="readonly", width=30)
        self.product_combo.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Label(row, text="Cant:", width=4).pack(side=tk.LEFT)
        self.qty_var = tk.StringVar(value="1")
        ttk.Entry(row, textvariable=self.qty_var, width=8).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(row, text="Agregar al Pedido", command=self._on_add_item).pack(side=tk.LEFT)

        self._refresh_product_list()

        items_label = ttk.LabelFrame(self, text="Ítems del Pedido", padding=10)
        items_label.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 5))

        columns = [
            ("product", "Producto", 200),
            ("qty", "Cant", 60),
            ("price", "Precio Unit.", 90),
            ("total", "Subtotal", 100),
        ]
        self.items_table = DataTable(items_label, columns)
        self.items_table.pack(fill=tk.BOTH, expand=True)

        self.total_label = ttk.Label(items_label, text="Subtotal: $0.00", font=(FONT_FAMILY, 12, "bold"))
        self.total_label.pack(anchor=tk.E, pady=(5, 0))

    def _build_buttons(self):
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=20, pady=(0, 20))

        ttk.Button(btn_frame, text="Quitar Seleccionado", command=self._on_remove_item).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Limpiar Todo", command=self._on_clear).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Enviar Pedido", command=self._on_submit).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="Cancelar", command=self._on_clear).pack(side=tk.RIGHT, padx=10)

    def _refresh_product_list(self):
        products = self.product_service.get_all_products()
        self._products = products
        display = [f"{p.sku} - {p.name} (Stock: {p.stock_quantity})" for p in products]
        self.product_combo["values"] = display
        if display:
            self.product_combo.current(0)

    def _on_add_item(self):
        idx = self.product_combo.current()
        if idx < 0:
            messagebox.showwarning("Sin producto", "Seleccione un producto.")
            return
        try:
            qty = int(self.qty_var.get())
            if qty <= 0:
                raise ValueError("La cantidad debe ser positiva.")
        except ValueError as e:
            messagebox.showwarning("Cantidad inválida", str(e))
            return

        product = self._products[idx]

        for item in self._order_items:
            if item["product_id"] == product.id:
                messagebox.showwarning("Duplicado", "El producto ya está en el pedido. Elimínelo primero para cambiar la cantidad.")
                return

        line_total = product.unit_price * qty
        self._order_items.append({
            "product_id": product.id,
            "product_name": product.name,
            "quantity": qty,
            "unit_price": product.unit_price,
            "line_total": line_total,
        })
        self._refresh_items_table()

    def _on_remove_item(self):
        selected = self.items_table.get_selected()
        if not selected:
            return
        product_name = selected[0]
        self._order_items = [i for i in self._order_items if i["product_name"] != product_name]
        self._refresh_items_table()

    def _on_clear(self):
        self._order_items.clear()
        self.customer_var.set("")
        self.notes_var.set("")
        self.qty_var.set("1")
        self._refresh_items_table()
        self._refresh_product_list()

    def _refresh_items_table(self):
        rows = [
            (i["product_name"], i["quantity"], format_currency(i["unit_price"]), format_currency(i["line_total"]))
            for i in self._order_items
        ]
        self.items_table.set_data(rows)
        total = sum(i["line_total"] for i in self._order_items)
        self.total_label.config(text=f"Subtotal: {format_currency(total)}")

    def _on_submit(self):
        if not self._order_items:
            messagebox.showwarning("Pedido vacío", "Agregue al menos un ítem.")
            return

        customer = self.customer_var.get().strip()
        if not customer:
            messagebox.showwarning("Dato faltante", "Ingrese el nombre del cliente.")
            return

        items = [(i["product_id"], i["quantity"]) for i in self._order_items]

        confirm_items = "\n".join(
            f"  {i['product_name']} x{i['quantity']} = {format_currency(i['line_total'])}"
            for i in self._order_items
        )
        total = sum(i["line_total"] for i in self._order_items)
        msg = (
            f"Cliente: {customer}\n\n"
            f"Ítems:\n{confirm_items}\n\n"
            f"Total: {format_currency(total)}\n\n"
            f"¿Confirmar pedido?"
        )
        if not messagebox.askyesno("Confirmar Pedido", msg):
            return

        try:
            order = self.order_service.create_order(
                customer_name=customer,
                items=items,
                notes=self.notes_var.get(),
            )
            messagebox.showinfo(
                "Pedido Creado",
                f"Pedido {order.order_number} creado exitosamente.\nTotal: {format_currency(order.total_amount)}",
            )
            self._on_clear()
            self._refresh_product_list()
        except InsufficientStockError as e:
            messagebox.showerror("Stock Insuficiente", str(e))
        except ValidationError as e:
            messagebox.showwarning("Error de validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear pedido: {e}")


class OrderHistoryFrame(ttk.Frame):
    def __init__(self, parent, order_service):
        super().__init__(parent)
        self.order_service = order_service

        self._build_header()
        self._build_filter()
        self._build_table()
        self._build_detail_panel()

    def _build_header(self):
        header = ttk.Frame(self)
        header.pack(fill=tk.X, padx=20, pady=(20, 10))
        ttk.Label(header, text="Historial de Pedidos", font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold")).pack(side=tk.LEFT)
        ttk.Button(header, text="Actualizar", command=self.refresh).pack(side=tk.RIGHT)

    def _build_filter(self):
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, padx=20, pady=(0, 10))

        ttk.Label(bar, text="Estado:").pack(side=tk.LEFT, padx=(0, 5))
        self.status_var = tk.StringVar(value="Todos")
        combo = ttk.Combobox(bar, textvariable=self.status_var,
                             values=["Todos", "pending", "confirmed", "cancelled"],
                             state="readonly", width=12)
        combo.pack(side=tk.LEFT)
        combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        ttk.Button(bar, text="Cancelar Pedido", command=self._on_cancel).pack(side=tk.RIGHT, padx=2)
        ttk.Button(bar, text="Confirmar Pedido", command=self._on_confirm).pack(side=tk.RIGHT, padx=2)

    def _build_table(self):
        columns = [
            ("id", "ID", 50),
            ("order_num", "Pedido #", 180),
            ("customer", "Cliente", 150),
            ("date", "Fecha", 130),
            ("total", "Total", 100),
            ("status", "Estado", 90),
        ]
        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))

        self.table = DataTable(table_frame, columns, on_select=self._on_select)
        self.table.pack(fill=tk.BOTH, expand=True)

    def _build_detail_panel(self):
        detail = ttk.LabelFrame(self, text="Detalle del Pedido", padding=10)
        detail.pack(fill=tk.X, padx=20, pady=(0, 20))

        columns = [
            ("product", "Producto", 200),
            ("qty", "Cant", 60),
            ("price", "Precio Unit.", 90),
            ("total", "Subtotal", 100),
        ]
        self.detail_table = DataTable(detail, columns, height=4)
        self.detail_table.pack(fill=tk.X)

    def refresh(self):
        try:
            status = self.status_var.get()
            if status == "Todos":
                orders = self.order_service.get_all_orders()
            else:
                orders = self.order_service.get_all_orders(status=status)

            rows = [
                (o.id, o.order_number, o.customer_name,
                 format_date(o.order_date) if o.order_date else "",
                 format_currency(o.total_amount), o.status.upper())
                for o in orders
            ]
            self.table.set_data(rows)
            self.detail_table.clear()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar pedidos: {e}")

    def _on_select(self, values):
        order_id = int(values[0])
        try:
            order = self.order_service.get_order(order_id)
            detail_rows = [
                (item.product_name, item.quantity,
                 format_currency(item.unit_price), format_currency(item.line_total))
                for item in order.items
            ]
            self.detail_table.set_data(detail_rows)
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar detalle del pedido: {e}")

    def _on_confirm(self):
        selected = self.table.get_selected()
        if not selected:
            messagebox.showwarning("Sin selección", "Seleccione un pedido.")
            return
        order_id = int(selected[0])
        try:
            self.order_service.confirm_order(order_id)
            self.refresh()
        except ValidationError as e:
            messagebox.showwarning("Error", str(e))

    def _on_cancel(self):
        selected = self.table.get_selected()
        if not selected:
            messagebox.showwarning("Sin selección", "Seleccione un pedido.")
            return
        order_id = int(selected[0])
        if messagebox.askyesno("Confirmar cancelación", "¿Cancelar este pedido y restaurar el stock?"):
            try:
                self.order_service.cancel_order(order_id)
                self.refresh()
            except ValidationError as e:
                messagebox.showwarning("Error", str(e))
