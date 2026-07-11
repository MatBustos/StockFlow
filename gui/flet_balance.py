import flet as ft
from datetime import date
from models.expense import Expense
from utils.validators import ValidationError
from utils.formatters import format_currency, format_date_short
from utils.constants import EXPENSE_CATEGORIES
from gui.flet_widgets import COLORS, DataTable, show_snack, error_dialog, CARD_SHADOW, SUBTLE_SHADOW
from gui.flet_widgets import BUTTON_PRIMARY, BUTTON_SUCCESS, BUTTON_DANGER, BUTTON_SECONDARY, BUTTON_WARNING, BUTTON_GHOST, BUTTON_EXCEL


class BalanceView(ft.Column):
    def __init__(self, app=None, page=None):
        self.app = app
        self._page = page
        self._result = None

        self._start = ft.TextField(value="2000-01-01", width=120, dense=True,
                                    bgcolor=COLORS["bg"], color=COLORS["text"],
                                    border_color=COLORS["border"],
                                    border_radius=10,
                                    text_size=13)
        self._end = ft.TextField(value=date.today().isoformat(), width=120, dense=True,
                                  bgcolor=COLORS["bg"], color=COLORS["text"],
                                  border_color=COLORS["border"],
                                  border_radius=10,
                                  text_size=13)

        self._income_lbl = ft.Text("$0", size=26, weight=ft.FontWeight.BOLD,
                                    color=COLORS["success"])
        self._expense_lbl = ft.Text("$0", size=26, weight=ft.FontWeight.BOLD,
                                     color=COLORS["danger"])
        self._result_lbl = ft.Text("$0", size=26, weight=ft.FontWeight.BOLD,
                                    color=COLORS["text"])

        self._desc = ft.TextField(hint_text="Descripcion", width=180, dense=True,
                                    bgcolor=COLORS["bg"], color=COLORS["text"],
                                    border_color=COLORS["border"],
                                    border_radius=10,
                                    text_size=13)
        self._cat = ft.Dropdown(value=EXPENSE_CATEGORIES[0],
                                 options=[ft.dropdown.Option(c) for c in EXPENSE_CATEGORIES],
                                 width=140, dense=True,
                                 bgcolor=COLORS["bg"], color=COLORS["text"],
                                 border_color=COLORS["border"],
                                 border_radius=10,
                                 text_size=13)
        self._amount = ft.TextField(hint_text="Monto", width=100, dense=True,
                                     bgcolor=COLORS["bg"], color=COLORS["text"],
                                     border_color=COLORS["border"],
                                     border_radius=10,
                                     text_size=13,
                                     keyboard_type=ft.KeyboardType.NUMBER)
        self._exp_date = ft.TextField(value=date.today().isoformat(), width=110, dense=True,
                                       bgcolor=COLORS["bg"], color=COLORS["text"],
                                       border_color=COLORS["border"],
                                       border_radius=10,
                                       text_size=13)

        self._income_dt = DataTable(columns=[
            {"key": "order", "label": "Nro Pedido"},
            {"key": "date", "label": "Fecha"},
            {"key": "total", "label": "Total"},
        ])
        self._expense_dt = DataTable(columns=[
            {"key": "desc", "label": "Descripcion"},
            {"key": "cat", "label": "Categoria"},
            {"key": "amount", "label": "Monto"},
            {"key": "date", "label": "Fecha"},
        ], on_select=self._on_select_expense)
        self._sel_expense_id = None

        self._tab_content = ft.Container(content=self._income_dt, expand=True)
        self._tab_income_btn = ft.ElevatedButton(
            content=ft.Text("Ingresos", size=13),
            on_click=lambda e: self._switch_tab(0),
            style=BUTTON_PRIMARY)
        self._tab_expense_btn = ft.ElevatedButton(
            content=ft.Text("Egresos", size=13),
            on_click=lambda e: self._switch_tab(1),
            style=BUTTON_GHOST)

        def _summary_card(label, value_widget, color):
            return ft.Container(
                content=ft.Column([
                    ft.Text(label, size=12, color=COLORS["text_secondary"]),
                    value_widget,
                ], spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor=COLORS["card"],
                border_radius=14,
                padding=ft.Padding(24, 16, 24, 16),
                expand=True,
                shadow=CARD_SHADOW,
                border=ft.Border(top=ft.BorderSide(3, color)),
            )

        super().__init__(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.ACCOUNT_BALANCE, size=28,
                            color=COLORS["primary"]),
                    ft.Text("Balance", size=24, weight=ft.FontWeight.BOLD,
                            color=COLORS["text"]),
                ]),
                ft.Row([
                    ft.Text("Desde:", size=13, color=COLORS["text_secondary"]),
                    self._start,
                    ft.Text("Hasta:", size=13, color=COLORS["text_secondary"]),
                    self._end,
                    ft.ElevatedButton("Calcular", on_click=lambda e: self._load(),
                                      style=BUTTON_SUCCESS),
                ], spacing=10),
                ft.Row([
                    _summary_card("Ingresos", self._income_lbl, COLORS["success"]),
                    _summary_card("Egresos", self._expense_lbl, COLORS["danger"]),
                    _summary_card("Resultado", self._result_lbl, COLORS["primary"]),
                ], spacing=14),
                ft.Container(
                    content=ft.Row([
                        ft.Text("Registrar Gasto", size=15,
                                weight=ft.FontWeight.BOLD,
                                color=COLORS["warning"]),
                        self._desc, self._cat, self._amount,
                        ft.Text("Fecha:", size=13,
                                color=COLORS["text_secondary"]),
                        self._exp_date,
                        ft.ElevatedButton("Registrar",
                            on_click=lambda e: self._add(),
                            style=BUTTON_WARNING),
                    ], spacing=10, wrap=True),
                    bgcolor=COLORS["surface"],
                    border_radius=12,
                    padding=ft.Padding(20, 14, 20, 14),
                    shadow=SUBTLE_SHADOW,
                ),
                ft.Row([
                    self._tab_income_btn, self._tab_expense_btn,
                ], spacing=6),
                ft.Container(content=self._tab_content, expand=True),
                ft.Row([
                    ft.ElevatedButton("Exportar Excel", icon=ft.Icons.FILE_DOWNLOAD,
                        on_click=lambda e: self._export(),
                        style=BUTTON_EXCEL),
                    ft.ElevatedButton("Eliminar Gasto", icon=ft.Icons.DELETE,
                        on_click=lambda e: self._del_expense(),
                        style=BUTTON_DANGER),
                ], spacing=8),
            ],
            spacing=14, expand=True,
        )
        self._load()

    def _on_select_expense(self, row):
        self._sel_expense_id = int(row["id"]) if row else None

    def _load(self):
        self._sel_expense_id = None
        r = self.app.balance_service.calculate_balance(
            self._start.value, self._end.value)
        self._result = r
        net = r["result"]
        self._income_lbl.value = format_currency(r["total_income"])
        self._expense_lbl.value = format_currency(r["total_expenses"])
        self._result_lbl.value = format_currency(net)
        self._result_lbl.color = COLORS["success"] if net >= 0 else COLORS["danger"]

        inc = [{"order": o.order_number,
                "date": format_date_short(o.order_date),
                "total": format_currency(o.total_amount)} for o in r["orders"]]
        self._income_dt.set_data(inc)

        exp = [{"id": str(e.id), "desc": e.description, "cat": e.category,
                "amount": format_currency(e.amount),
                "date": format_date_short(e.expense_date)} for e in r["expenses"]]
        self._expense_dt.set_data(exp)

    def _switch_tab(self, idx):
        self._tab_content.content = self._income_dt if idx == 0 else self._expense_dt
        self._tab_income_btn.style = BUTTON_PRIMARY if idx == 0 else BUTTON_GHOST
        self._tab_expense_btn.style = BUTTON_PRIMARY if idx == 1 else BUTTON_GHOST
        self._page.update()

    def _add(self):
        d = self._desc.value.strip()
        if not d:
            error_dialog(self._page, "Error", "Ingrese descripcion"); return
        try:
            a = float(self._amount.value)
            if a <= 0:
                raise ValueError
        except ValueError:
            error_dialog(self._page, "Error", "Monto invalido"); return
        exp = Expense(description=d, category=self._cat.value, amount=a,
                       expense_date=self._exp_date.value)
        try:
            self.app.balance_service.add_expense(exp)
            self._desc.value = ""; self._amount.value = ""
            self._load(); show_snack(self._page, "Gasto registrado")
        except ValidationError as e:
            error_dialog(self._page, "Error", str(e))

    def _del_expense(self):
        if not self._sel_expense_id:
            error_dialog(self._page, "Error", "Seleccione un gasto en la pestana Egresos")
            return
        from gui.flet_widgets import confirm_dialog
        confirm_dialog(self._page, "Eliminar Gasto",
                       "¿Esta seguro de eliminar este gasto?",
                       on_yes=self._do_delete_expense)

    def _do_delete_expense(self):
        try:
            self.app.balance_service.delete_expense(self._sel_expense_id)
            self._load()
            show_snack(self._page, "Gasto eliminado")
        except Exception as e:
            error_dialog(self._page, "Error", str(e))

    def _export(self):
        r = self.app.balance_service.calculate_balance(
            self._start.value, self._end.value)
        self._result = r
        import tkinter as tk
        from tkinter import filedialog
        from datetime import datetime
        ts = datetime.now().strftime("%Y%m%d_%H%M")
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.asksaveasfilename(
            title="Exportar Balance Excel", defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"Balance_{ts}.xlsx",
        )
        root.destroy()
        if path:
            from utils.excel_exporter import ExcelExporter
            ExcelExporter.export_balance(path, self._result)
            show_snack(self._page, f"Exportado: {path}")
