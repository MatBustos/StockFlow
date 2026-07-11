import flet as ft
from datetime import datetime
from models.order import Order, OrderItem
from utils.validators import ValidationError
from services.order_service import InsufficientStockError
from utils.formatters import format_currency, format_date
from gui.flet_widgets import COLORS, DataTable, show_snack, error_dialog
from gui.flet_widgets import BUTTON_PRIMARY, BUTTON_SUCCESS, BUTTON_DANGER, BUTTON_GHOST, SUBTLE_SHADOW


class NewOrderView(ft.Column):
    def __init__(self, app=None, page=None):
        self.app = app
        self._page = page
        self._cart = []
        self._prod_map = {}
        self._virtual_stock = {}

        self._order_lbl = ft.Text(self._preview(), size=18, weight=ft.FontWeight.BOLD,
                                   color=COLORS["success"])
        self._notes = ft.TextField(hint_text="Notas (opcional)", width=300, dense=True,
                                    bgcolor=COLORS["bg"], color=COLORS["text"],
                                    border_color=COLORS["border"],
                                    border_radius=10,
                                    text_size=13)

        self._prod_dd = ft.Dropdown(
            options=[],
            width=320, dense=True,
            bgcolor=COLORS["bg"], color=COLORS["text"],
            border_color=COLORS["border"],
            border_radius=10,
            text_size=13,
        )
        self._load_products()
        self._qty = ft.TextField(value="1", width=64, dense=True,
                                  bgcolor=COLORS["bg"], color=COLORS["text"],
                                  border_color=COLORS["border"],
                                  border_radius=10,
                                  text_size=13,
                                  keyboard_type=ft.KeyboardType.NUMBER)
        self._cart_dt = DataTable(columns=[
            {"key": "product", "label": "Producto"},
            {"key": "price", "label": "P. Unit."},
            {"key": "qty", "label": "Cant."},
            {"key": "subtotal", "label": "Subtotal"},
        ])
        self._total_lbl = ft.Text("Total: $0", size=20, weight=ft.FontWeight.BOLD,
                                    color=COLORS["success"])

        super().__init__(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.ADD_SHOPPING_CART, size=28,
                            color=COLORS["primary"]),
                    ft.Text("Nuevo Pedido", size=24, weight=ft.FontWeight.BOLD,
                            color=COLORS["text"]),
                ]),
                ft.Container(
                    content=ft.Row([
                        self._order_lbl,
                        ft.Text("Notas:", size=13, color=COLORS["text_secondary"]),
                        self._notes,
                    ], spacing=12),
                    bgcolor=COLORS["surface"], border_radius=12,
                    padding=ft.Padding(20, 14, 20, 14),
                    shadow=SUBTLE_SHADOW,
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Text("Producto:", size=13, color=COLORS["text_secondary"]),
                        self._prod_dd,
                        ft.Text("Cant:", size=13, color=COLORS["text_secondary"]),
                        self._qty,
                        ft.ElevatedButton("Agregar", on_click=lambda e: self._add(),
                                          style=BUTTON_SUCCESS),
                    ], spacing=10, wrap=True),
                    bgcolor=COLORS["surface"], border_radius=12,
                    padding=ft.Padding(20, 14, 20, 14),
                    shadow=SUBTLE_SHADOW,
                ),
                ft.Container(content=self._cart_dt, expand=True),
                ft.Row([
                    self._total_lbl,
                    ft.Container(expand=True),
                    ft.ElevatedButton("Quitar Item",
                        on_click=lambda e: self._remove(),
                        style=BUTTON_DANGER),
                    ft.ElevatedButton("Limpiar",
                        on_click=lambda e: self._clear(),
                        style=BUTTON_GHOST),
                    ft.ElevatedButton("Registrar Pedido",
                        on_click=lambda e: self._confirm(),
                        style=ft.ButtonStyle(
                            bgcolor={"": COLORS["success"]},
                            color={"": "white"},
                            padding=ft.Padding(28, 14, 28, 14),
                            shape=ft.RoundedRectangleBorder(radius=10),
                            elevation={"": 3},
                            overlay_color={"": "rgba(255,255,255,0.1)"},
                        )),
                ], spacing=8),
            ],
            spacing=14, expand=True,
        )

    def _load_products(self):
        prods = self.app.product_service.get_all_products()
        self._prod_map = {}
        self._virtual_stock = {}
        for p in prods:
            self._prod_map[p.name] = p
            cart_qty = sum(i["quantity"] for i in self._cart if i["pid"] == p.id)
            self._virtual_stock[p.id] = p.stock - cart_qty
        self._rebuild_dropdown()

    def _preview(self):
        now = datetime.now()
        return f"{now.strftime('%Y%m%d-%H%M%S')}"

    def _rebuild_dropdown(self):
        prev = self._prod_dd.value
        prev_name = prev.rsplit(" (stock:", 1)[0] if prev and " (stock:" in prev else prev
        self._names = []
        for p in self._prod_map.values():
            virt = self._virtual_stock.get(p.id, p.stock)
            if virt > 0:
                self._names.append(f"{p.name} (stock: {virt})")
        self._prod_dd.options = [ft.dropdown.Option(n) for n in self._names]
        if prev_name:
            for n in self._names:
                if n.startswith(prev_name + " (stock:"):
                    self._prod_dd.value = n
                    break
            else:
                if self._names:
                    self._prod_dd.value = self._names[0]
        elif self._names:
            self._prod_dd.value = self._names[0]

    def has_items(self):
        return len(self._cart) > 0

    def refresh_products(self):
        self._load_products()
        self.update()

    def _add(self):
        sel = self._prod_dd.value
        if not sel:
            error_dialog(self._page, "Error", "Seleccione un producto"); return
        prod_name = sel.rsplit(" (stock:", 1)[0]
        p = self._prod_map.get(prod_name)
        if not p:
            return
        try:
            q = int(self._qty.value)
            if q <= 0:
                raise ValueError
        except ValueError:
            error_dialog(self._page, "Error", "Cantidad invalida"); return
        virt = self._virtual_stock.get(p.id, p.stock)
        if q > virt:
            error_dialog(self._page, "Error",
                         f"Stock insuficiente. Disponible: {virt}"); return
        for item in self._cart:
            if item["pid"] == p.id:
                nq = item["quantity"] + q
                if nq > p.stock:
                    error_dialog(self._page, "Error",
                                 f"Stock insuficiente. Stock total: {p.stock}"); return
                item["quantity"] = nq
                item["line_total"] = nq * p.price
                self._virtual_stock[p.id] = virt - q
                self._rebuild_dropdown()
                self._render()
                return
        self._cart.append({"pid": p.id, "name": p.name, "price": p.price,
                            "quantity": q, "line_total": q * p.price})
        self._virtual_stock[p.id] = virt - q
        self._rebuild_dropdown()
        self._render()

    def _render(self):
        data = [{"product": i["name"], "price": format_currency(i["price"]),
                 "qty": str(i["quantity"]),
                 "subtotal": format_currency(i["line_total"])}
                for i in self._cart]
        self._cart_dt.set_data(data)
        total = sum(i["line_total"] for i in self._cart)
        self._total_lbl.value = f"Total: {format_currency(total)}"
        self.update()

    def _remove(self):
        sel = self._cart_dt.get_selected()
        if not sel:
            error_dialog(self._page, "Error", "Seleccione un item en la tabla")
            return
        for i, item in enumerate(self._cart):
            if item["name"] == sel.get("product"):
                self._virtual_stock[item["pid"]] = self._virtual_stock.get(item["pid"], 0) + item["quantity"]
                self._cart.pop(i)
                self._rebuild_dropdown()
                self._render()
                return

    def _clear(self):
        for item in self._cart:
            self._virtual_stock[item["pid"]] = self._virtual_stock.get(item["pid"], 0) + item["quantity"]
        self._cart = []
        self._rebuild_dropdown()
        self._render()

    def _confirm(self):
        if not self._cart:
            error_dialog(self._page, "Error", "Agregue al menos un producto"); return
        items = [OrderItem(product_id=i["pid"], quantity=i["quantity"],
                           unit_price=i["price"], line_total=i["line_total"],
                           product_name=i["name"]) for i in self._cart]
        order = Order(customer_name="Mostrador", status="pending",
                       notes=self._notes.value.strip(), items=items)
        try:
            self.app.order_service.create_order(order)
            show_snack(self._page,
                       f"Venta: {order.order_number} | {format_currency(order.total_amount)}")
            self._cart = []
            self._virtual_stock = {}
            self._notes.value = ""
            self._order_lbl.value = self._preview()
            self._load_products()
            self._render()
        except (InsufficientStockError, ValidationError) as e:
            error_dialog(self._page, "Error", str(e))


class OrderHistoryView(ft.Column):
    def __init__(self, app=None, page=None):
        self.app = app
        self._page = page
        self._orders = []

        self._dt = DataTable(columns=[
            {"key": "id", "label": "ID"},
            {"key": "order_number", "label": "Nro Pedido"},
            {"key": "order_date", "label": "Fecha"},
            {"key": "status", "label": "Estado"},
            {"key": "total", "label": "Total"},
        ], on_select=lambda row: self._on_row_click())

        self._status_filter = ft.Dropdown(
            value="Todos",
            options=[ft.dropdown.Option(s) for s in
                     ["Todos", "Pendiente", "Confirmado", "Cancelado"]],
            width=140, dense=True,
            bgcolor=COLORS["bg"], color=COLORS["text"],
            border_color=COLORS["border"],
            border_radius=10,
            text_size=13,
        )

        self._detail_title = ft.Text("", size=15, weight=ft.FontWeight.BOLD,
                                      color=COLORS["text"])
        self._detail_content = ft.Column([], spacing=4)
        self._detail_actions = ft.Row([], spacing=8)
        self._detail_container = ft.Container(
            content=ft.Column([
                self._detail_title,
                self._detail_content,
                self._detail_actions,
            ], spacing=10),
            bgcolor=COLORS["surface"],
            border_radius=12,
            padding=ft.Padding(20, 14, 20, 14),
            visible=False,
        )

        super().__init__(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.RECEIPT_LONG, size=28, color=COLORS["primary"]),
                    ft.Text("Historial de Pedidos", size=24, weight=ft.FontWeight.BOLD,
                            color=COLORS["text"]),
                    ft.Container(expand=True),
                    ft.Text("Estado:", size=13, color=COLORS["text_secondary"]),
                    self._status_filter,
                    ft.ElevatedButton("Filtrar",
                        on_click=lambda e: self._load(),
                        style=BUTTON_PRIMARY,
                        height=34),
                ]),
                ft.Container(content=self._dt, expand=True),
                self._detail_container,
            ],
            spacing=14, expand=True,
        )
        self._load()

    def refresh_data(self):
        self._load()

    def _on_row_click(self):
        self._show_detail()

    def _load(self):
        s_raw = self._status_filter.value
        smap = {"Todos": None, "Pendiente": "pending", "Confirmado": "confirmed",
                "Cancelado": "cancelled"}
        s = smap.get(s_raw)
        self._orders = self.app.order_service.get_all_orders(s)
        display = {"pending": "Pendiente", "confirmed": "Confirmado",
                   "cancelled": "Cancelado"}
        data = [{"id": str(o.id), "order_number": o.order_number,
                 "order_date": format_date(o.order_date),
                 "status": display.get(o.status, o.status),
                 "total": format_currency(o.total_amount)}
                for o in self._orders]
        self._dt.set_data(data)
        self._detail_container.visible = False
        self._page.update()

    def _show_detail(self):
        sel = self._dt.get_selected()
        if not sel:
            self._detail_container.visible = False
            self._page.update()
            return

        oid = int(sel["id"])
        order = next((o for o in self._orders if o.id == oid), None)
        if not order:
            return

        display = {"pending": "Pendiente", "confirmed": "Confirmado",
                   "cancelled": "Cancelado"}
        self._detail_title.value = f"Pedido {order.order_number} — {display.get(order.status, order.status)}"

        lines = []
        lines.append(ft.Text(f"Cliente: {order.customer_name or 'Mostrador'}", size=13,
                             color=COLORS["text"]))
        lines.append(ft.Text(f"Fecha: {format_date(order.order_date)}", size=13,
                             color=COLORS["text_secondary"]))
        if order.notes:
            lines.append(ft.Text(f"Notas: {order.notes}", size=13,
                                 color=COLORS["text_secondary"]))
        lines.append(ft.Divider(color=COLORS["border"], height=8))
        lines.append(ft.Text("Productos:", size=13, weight=ft.FontWeight.BOLD,
                             color=COLORS["text"]))
        for it in order.items:
            lines.append(ft.Text(
                f"  • {it.product_name} — {it.quantity}x {format_currency(it.unit_price)} = {format_currency(it.line_total)}",
                size=12, color=COLORS["text_secondary"]))
        self._detail_content.controls = lines

        actions = []
        if order.status == "pending":
            actions.append(ft.ElevatedButton("Confirmar",
                on_click=lambda e, o=order: self._change_status(o, "confirmed"),
                style=BUTTON_SUCCESS))
            actions.append(ft.ElevatedButton("Cancelar",
                on_click=lambda e, o=order: self._change_status(o, "cancelled"),
                style=BUTTON_DANGER))
        if order.status == "confirmed":
            actions.append(ft.ElevatedButton("Cancelar",
                on_click=lambda e, o=order: self._change_status(o, "cancelled"),
                style=BUTTON_DANGER))
        actions.append(ft.ElevatedButton("Cerrar",
            on_click=lambda e: self._close_detail(),
            style=BUTTON_GHOST))
        self._detail_actions.controls = actions

        self._detail_container.visible = True
        self._page.update()

    def _close_detail(self):
        self._detail_container.visible = False
        self._page.update()

    def _change_status(self, order, new_status):
        try:
            self.app.order_repo.update_status(order.id, new_status)

            sc = self._dt._sort_col
            sa = self._dt._sort_asc
            self._load()
            if sc is not None and sa is not None:
                self._dt._on_sort(sc)
                if sa is False:
                    self._dt._on_sort(sc)

            self._close_detail()
            show_snack(self._page, f"Pedido {order.order_number} actualizado")
        except Exception as e:
            error_dialog(self._page, "Error", str(e))
        self._page.update()
