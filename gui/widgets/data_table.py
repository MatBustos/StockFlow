import tkinter as tk
from tkinter import ttk
from utils.constants import COLOR_BG, FONT_FAMILY, FONT_SIZE_NORMAL, TREEVIEW_ROW_HEIGHT


class DataTable(ttk.Frame):
    def __init__(self, parent, columns, on_select=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.columns = columns
        self.on_select = on_select

        col_ids = [c[0] for c in columns]
        self.tree = ttk.Treeview(self, columns=col_ids, show="headings", selectmode="browse")

        for col_id, header, width in columns:
            self.tree.heading(col_id, text=header)
            self.tree.column(col_id, width=width, minwidth=50)

        vsb = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        if on_select:
            self.tree.bind("<<TreeviewSelect>>", self._on_select)

        self.tree.tag_configure("low_stock", foreground="#e74c3c")
        self.tree.tag_configure("ok_stock", foreground="#27ae60")
        self.tree.tag_configure("out_stock", foreground="#e74c3c", font=(FONT_FAMILY, FONT_SIZE_NORMAL, "bold"))

    def _on_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0])["values"]
            self.on_select(values)

    def set_data(self, rows):
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", tk.END, values=row)

    def set_data_with_tags(self, rows_with_tags):
        self.tree.delete(*self.tree.get_children())
        for values, tags in rows_with_tags:
            self.tree.insert("", tk.END, values=values, tags=tags)

    def get_selected(self):
        selected = self.tree.selection()
        if selected:
            return self.tree.item(selected[0])["values"]
        return None

    def get_selected_id(self):
        values = self.get_selected()
        if values:
            return values[0]
        return None

    def clear(self):
        self.tree.delete(*self.tree.get_children())
