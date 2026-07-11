import tkinter as tk
from tkinter import ttk
from typing import List, Callable, Optional


def _configure_ttk_style():
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background="#1e2a3a",
        foreground="#ecf0f1",
        fieldbackground="#1e2a3a",
        rowheight=32,
        font=("Segoe UI", 12),
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background="#16213e",
        foreground="#ecf0f1",
        font=("Segoe UI", 12, "bold"),
        relief="flat",
        borderwidth=0,
        padding=(8, 4),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", "#0f3460")],
        foreground=[("active", "#ffffff")],
    )
    style.map(
        "Treeview",
        background=[("selected", "#0f3460")],
        foreground=[("selected", "#ffffff")],
    )

    style.configure(
        "Vertical.TScrollbar",
        background="#16213e",
        troughcolor="#1a1a2e",
        arrowcolor="#ecf0f1",
        bordercolor="#1a1a2e",
    )
    style.configure(
        "Horizontal.TScrollbar",
        background="#16213e",
        troughcolor="#1a1a2e",
        arrowcolor="#ecf0f1",
        bordercolor="#1a1a2e",
    )


class DataTable(ttk.Frame):
    STOCK_LOW = "#e74c3c"
    STOCK_WARN = "#f39c12"
    STOCK_OK = "#2ecc71"

    def __init__(self, parent, columns: List[dict], height: int = 15, on_row_select: Callable = None):
        super().__init__(parent)
        _configure_ttk_style()

        self.columns_config = columns
        self.on_row_select = on_row_select

        col_ids = [c["key"] for c in columns]
        self._tree = ttk.Treeview(self, columns=col_ids, show="headings", height=height)

        self._scrollbar_y = ttk.Scrollbar(self, orient="vertical", command=self._tree.yview)
        self._scrollbar_x = ttk.Scrollbar(self, orient="horizontal", command=self._tree.xview)
        self._tree.configure(yscrollcommand=self._scrollbar_y.set, xscrollcommand=self._scrollbar_x.set)

        self._tree.grid(row=0, column=0, sticky="nsew")
        self._scrollbar_y.grid(row=0, column=1, sticky="ns")
        self._scrollbar_x.grid(row=1, column=0, sticky="ew")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._sort_order: dict[str, bool] = {}
        self._data: List[dict] = []
        self._tag_counter = 0

        self.configure_columns(columns)

        self._tree.bind("<ButtonRelease-1>", self._on_row_click)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    def configure_columns(self, columns: List[dict]):
        display_cols = [c for c in columns if not c.get("hidden", False)]
        col_ids = [c["key"] for c in display_cols]

        self._tree["columns"] = col_ids

        for col in columns:
            key = col["key"]
            if col.get("hidden", False):
                self._tree.heading(key, text="")
                self._tree.column(key, width=0, stretch=False, minwidth=0)
            else:
                text = col.get("label", key)
                width = col.get("width", 120)
                anchor = col.get("anchor", "w")
                self._tree.heading(key, text=text, command=lambda k=key: self._sort_by_column(k))
                self._tree.column(key, width=width, anchor=anchor, minwidth=40)

    def hide_column(self, key: str):
        self._tree.heading(key, text="")
        self._tree.column(key, width=0, stretch=False, minwidth=0)

    def set_data(self, data: List[dict]):
        self._data = data
        self._render()

    def set_data_with_tags(self, data: List[dict], tag_key: str, tag_map: dict):
        self._data = data
        self._tag_map = tag_map
        self._tag_key = tag_key
        self._render_with_tags()

    def _render(self):
        self._tree.delete(*self._tree.get_children())
        for i, row in enumerate(self._data):
            values = []
            for col in self.columns_config:
                key = col["key"]
                val = row.get(key, "")
                values.append(val)
            self._tree.insert("", "end", iid=str(i), values=values)

    def _render_with_tags(self):
        self._tree.delete(*self._tree.get_children())
        self._tag_counter = 0
        for i, row in enumerate(self._data):
            values = []
            for col in self.columns_config:
                key = col["key"]
                val = row.get(key, "")
                values.append(val)

            tag_val = row.get(self._tag_key, "")
            tag = self._tag_map.get(tag_val, "")
            self._tag_counter += 1
            self._tree.insert("", "end", iid=str(i), values=values, tags=(tag,))

        for tag_name, color in self._tag_map.items():
            if callable(color):
                continue
            self._tree.tag_configure(tag_name, foreground=color)

    def _sort_by_column(self, key: str):
        ascending = self._sort_order.get(key, True)
        self._sort_order[key] = not ascending

        def sort_key(row):
            val = row.get(key, "")
            try:
                num = float(str(val).replace("$", "").replace(",", "").strip())
                return num
            except (ValueError, TypeError):
                return str(val).lower()

        self._data.sort(key=sort_key, reverse=not ascending)
        self._render()

    def get_selected(self) -> Optional[dict]:
        sel = self._tree.selection()
        if not sel:
            return None
        idx = int(sel[0])
        if idx < len(self._data):
            return self._data[idx]
        return None

    def get_selected_id(self) -> Optional[int]:
        sel = self.get_selected()
        if sel:
            return sel.get("id")
        return None

    def clear(self):
        self._data = []
        self._tree.delete(*self._tree.get_children())

    def _on_row_click(self, event):
        if self.on_row_select:
            sel = self.get_selected()
            if sel:
                self.on_row_select(sel)

    def _on_select(self, event):
        pass

    @property
    def tree(self):
        return self._tree
