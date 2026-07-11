import customtkinter as ctk
from tkinter import filedialog, messagebox
from datetime import date

from models.expense import Expense
from utils.validators import ValidationError
from gui.widgets.data_table import DataTable
from gui.widgets.form_fields import ValidatedEntry, ValidatedCombo
from utils.constants import COLORS, FONTS, EXPENSE_CATEGORIES
from utils.formatters import format_currency, format_date_short


class BalanceFrame(ctk.CTkFrame):
    def __init__(self, parent, app=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            header, text="Balance", font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        self._build_date_filters()
        self._build_summary()
        self._build_expense_form()
        self._build_tables()

        self._load_balance()

    def _build_date_filters(self):
        date_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        date_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        inner = ctk.CTkFrame(date_frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(
            inner, text="Desde:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 5))

        self._start_var = ctk.StringVar(value="2000-01-01")
        self._start_entry = ctk.CTkEntry(
            inner, textvariable=self._start_var, width=110, height=32,
            font=("Segoe UI", 12), placeholder_text="YYYY-MM-DD",
        )
        self._start_entry.pack(side="left", padx=(0, 15))

        ctk.CTkLabel(
            inner, text="Hasta:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 5))

        self._end_var = ctk.StringVar(value=date.today().isoformat())
        self._end_entry = ctk.CTkEntry(
            inner, textvariable=self._end_var, width=110, height=32,
            font=("Segoe UI", 12), placeholder_text="YYYY-MM-DD",
        )
        self._end_entry.pack(side="left", padx=(0, 15))

        search_btn = ctk.CTkButton(
            inner, text="Calcular", command=self._load_balance,
            width=100, height=32, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["accent_green"], hover_color="#27ae60",
            text_color="#ffffff",
        )
        search_btn.pack(side="left", padx=(0, 15))

        export_btn = ctk.CTkButton(
            inner, text="Exportar Excel", command=self._export_csv,
            width=120, height=32, font=("Segoe UI", 12),
            fg_color=COLORS["accent_blue"], hover_color="#0a2a4a",
            text_color="#ffffff",
        )
        export_btn.pack(side="left")

    def _build_summary(self):
        self._summary_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        self._summary_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))

        inner = ctk.CTkFrame(self._summary_frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=12)
        inner.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            inner, text="Ingresos", font=("Segoe UI", 11),
            text_color=COLORS["text_secondary"],
        ).grid(row=0, column=0)
        self._income_label = ctk.CTkLabel(
            inner, text="$0", font=("Segoe UI", 18, "bold"),
            text_color=COLORS["accent_green"],
        )
        self._income_label.grid(row=1, column=0)

        ctk.CTkLabel(
            inner, text="Egresos", font=("Segoe UI", 11),
            text_color=COLORS["text_secondary"],
        ).grid(row=0, column=1)
        self._expense_label = ctk.CTkLabel(
            inner, text="$0", font=("Segoe UI", 18, "bold"),
            text_color=COLORS["accent_red"],
        )
        self._expense_label.grid(row=1, column=1)

        ctk.CTkLabel(
            inner, text="Resultado", font=("Segoe UI", 11),
            text_color=COLORS["text_secondary"],
        ).grid(row=0, column=2)
        self._result_label = ctk.CTkLabel(
            inner, text="$0", font=("Segoe UI", 18, "bold"),
            text_color=COLORS["text_primary"],
        )
        self._result_label.grid(row=1, column=2)

    def _build_expense_form(self):
        form_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        form_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 10))

        inner = ctk.CTkFrame(form_frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(
            inner, text="Registrar Gasto", font=("Segoe UI", 13, "bold"),
            text_color=COLORS["accent_orange"],
        ).pack(side="left", padx=(0, 15))

        self._exp_desc_var = ctk.StringVar()
        self._exp_desc_entry = ctk.CTkEntry(
            inner, textvariable=self._exp_desc_var,
            placeholder_text="Descripcion", width=180, height=32,
            font=("Segoe UI", 12),
        )
        self._exp_desc_entry.pack(side="left", padx=(0, 10))

        self._exp_cat_var = ctk.StringVar(value=EXPENSE_CATEGORIES[0])
        self._exp_cat_combo = ctk.CTkOptionMenu(
            inner, values=EXPENSE_CATEGORIES, variable=self._exp_cat_var,
            width=130, height=32, font=("Segoe UI", 12),
            fg_color=COLORS["accent_blue"], button_color=COLORS["accent_blue"],
            text_color="#ffffff",
        )
        self._exp_cat_combo.pack(side="left", padx=(0, 10))

        self._exp_amount_var = ctk.StringVar()
        self._exp_amount_entry = ctk.CTkEntry(
            inner, textvariable=self._exp_amount_var,
            placeholder_text="Monto", width=100, height=32,
            font=("Segoe UI", 12),
        )
        self._exp_amount_entry.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            inner, text="Fecha:", font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(0, 5))

        self._exp_date_var = ctk.StringVar(value=date.today().isoformat())
        self._exp_date_entry = ctk.CTkEntry(
            inner, textvariable=self._exp_date_var,
            width=110, height=32, font=("Segoe UI", 12),
            placeholder_text="YYYY-MM-DD",
        )
        self._exp_date_entry.pack(side="left", padx=(0, 10))

        add_btn = ctk.CTkButton(
            inner, text="Registrar", command=self._add_expense,
            width=100, height=32, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["accent_orange"], hover_color="#d35400",
            text_color="#ffffff",
        )
        add_btn.pack(side="left")

    def _build_tables(self):
        self._tab_view = ctk.CTkTabview(self, fg_color="transparent")
        self._tab_view.grid(row=4, column=0, sticky="nsew", padx=20, pady=(0, 20))

        self._tab_view.add("Ingresos")
        self._tab_view.add("Egresos")

        income_columns = [
            {"key": "order_number", "label": "Nro Pedido", "width": 170},
            {"key": "customer", "label": "Cliente", "width": 180},
            {"key": "date", "label": "Fecha", "width": 120},
            {"key": "total", "label": "Total", "width": 110, "anchor": "e"},
        ]
        self._income_table = DataTable(
            self._tab_view.tab("Ingresos"), columns=income_columns, height=10
        )
        self._income_table.pack(fill="both", expand=True)

        expense_columns = [
            {"key": "id", "label": "ID", "width": 50, "anchor": "e"},
            {"key": "description", "label": "Descripcion", "width": 220},
            {"key": "category", "label": "Categoria", "width": 120},
            {"key": "amount", "label": "Monto", "width": 110, "anchor": "e"},
            {"key": "expense_date", "label": "Fecha", "width": 110},
        ]
        self._expense_table = DataTable(
            self._tab_view.tab("Egresos"), columns=expense_columns, height=10
        )
        self._expense_table.pack(fill="both", expand=True)

        del_btn = ctk.CTkButton(
            self._tab_view.tab("Egresos"), text="Eliminar Gasto",
            command=self._delete_expense,
            width=130, height=32, font=("Segoe UI", 12),
            fg_color=COLORS["accent_red"], hover_color="#c0392b",
            text_color="#ffffff",
        )
        del_btn.pack(pady=(10, 0), anchor="e")

    def _load_balance(self):
        start = self._start_var.get()
        end = self._end_var.get()
        result = self.app.balance_service.calculate_balance(start, end)

        self._income_label.configure(text=format_currency(result["total_income"]))
        self._expense_label.configure(text=format_currency(result["total_expenses"]))

        net = result["result"]
        self._result_label.configure(
            text=format_currency(net),
            text_color=COLORS["accent_green"] if net >= 0 else COLORS["accent_red"],
        )

        income_data = []
        for o in result["orders"]:
            income_data.append({
                "order_number": o.order_number,
                "customer": o.customer_name or "",
                "date": format_date_short(o.order_date),
                "total": format_currency(o.total_amount),
            })
        self._income_table.set_data(income_data)

        expense_data = []
        for e in result["expenses"]:
            expense_data.append({
                "id": e.id,
                "description": e.description,
                "category": e.category,
                "amount": format_currency(e.amount),
                "expense_date": format_date_short(e.expense_date),
            })
        self._expense_table.set_data(expense_data)

    def _add_expense(self):
        desc = self._exp_desc_var.get().strip()
        amount_str = self._exp_amount_var.get().strip()
        cat = self._exp_cat_var.get()

        if not desc:
            messagebox.showwarning("Validacion", "Ingrese una descripcion.", parent=self)
            return
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validacion", "Monto invalido.", parent=self)
            return

        expense = Expense(
            description=desc, category=cat, amount=amount,
            expense_date=self._exp_date_var.get(),
        )
        try:
            self.app.balance_service.add_expense(expense)
            self._exp_desc_var.set("")
            self._exp_amount_var.set("")
            self._load_balance()
        except ValidationError as e:
            messagebox.showerror("Error", str(e), parent=self)

    def _delete_expense(self):
        sel = self._expense_table.get_selected()
        if not sel:
            messagebox.showwarning("Seleccionar", "Seleccione un gasto.", parent=self)
            return
        if messagebox.askyesno("Confirmar", f"Eliminar gasto '{sel['description']}'?", parent=self):
            self.app.balance_service.delete_expense(sel["id"])
            self._load_balance()

    def _export_csv(self):
        start = self._start_var.get()
        end = self._end_var.get()
        result = self.app.balance_service.calculate_balance(start, end)

        filename = filedialog.asksaveasfilename(
            title="Exportar Balance Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"Balance_{start}_{end}.xlsx",
        )
        if not filename:
            return

        from utils.excel_exporter import ExcelExporter
        ExcelExporter.export_balance(filename, result)
        messagebox.showinfo("Exportado", f"Balance exportado a:\n{filename}", parent=self)
