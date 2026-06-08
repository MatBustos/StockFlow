import tkinter as tk
from tkinter import ttk
from utils.constants import COLOR_BG, FONT_FAMILY, FONT_SIZE_NORMAL


class SearchBar(ttk.Frame):
    def __init__(self, parent, placeholder="Buscar...", on_search=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_search = on_search

        self.var = tk.StringVar()
        self.entry = ttk.Entry(self, textvariable=self.var, width=30)
        self.entry.pack(side=tk.LEFT, padx=(0, 5))

        self.search_btn = ttk.Button(self, text="Buscar", command=self._on_search)
        self.search_btn.pack(side=tk.LEFT, padx=(0, 5))

        self.clear_btn = ttk.Button(self, text="Limpiar", command=self._on_clear)
        self.clear_btn.pack(side=tk.LEFT)

        self.entry.bind("<Return>", lambda e: self._on_search())

    def _on_search(self):
        if self.on_search:
            self.on_search(self.var.get())

    def _on_clear(self):
        self.var.set("")
        if self.on_search:
            self.on_search("")

    def get_query(self) -> str:
        return self.var.get()
