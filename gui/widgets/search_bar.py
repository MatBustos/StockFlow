import customtkinter as ctk
from typing import Callable, List


class SearchBar(ctk.CTkFrame):
    def __init__(self, parent, fields: List[str], on_search: Callable = None, on_clear: Callable = None):
        super().__init__(parent, fg_color="transparent")

        self.on_search = on_search
        self.on_clear = on_clear

        self._field_var = ctk.StringVar(value=fields[0] if fields else "")
        self._field_menu = ctk.CTkOptionMenu(
            self, values=fields, variable=self._field_var,
            width=120, font=("Segoe UI", 12),
            fg_color="#0f3460", button_color="#0f3460",
            text_color="#ecf0f1",
        )
        self._field_menu.grid(row=0, column=0, padx=(0, 5))

        self._entry_var = ctk.StringVar()
        self._entry = ctk.CTkEntry(
            self, textvariable=self._entry_var,
            placeholder_text="Buscar...", width=250,
            font=("Segoe UI", 13), height=34,
        )
        self._entry.grid(row=0, column=1, padx=5)
        self._entry.bind("<Return>", lambda e: self._do_search())

        self._search_btn = ctk.CTkButton(
            self, text="Buscar", command=self._do_search,
            width=80, height=34, font=("Segoe UI", 12, "bold"),
            fg_color="#2ecc71", hover_color="#27ae60",
            text_color="#ffffff",
        )
        self._search_btn.grid(row=0, column=2, padx=5)

        self._clear_btn = ctk.CTkButton(
            self, text="Limpiar", command=self._do_clear,
            width=80, height=34, font=("Segoe UI", 12),
            fg_color="#7f8c8d", hover_color="#95a5a6",
            text_color="#ffffff",
        )
        self._clear_btn.grid(row=0, column=3, padx=(5, 0))

    def _do_search(self):
        if self.on_search:
            self.on_search(self._field_var.get(), self._entry_var.get().strip())

    def _do_clear(self):
        self._entry_var.set("")
        if self.on_clear:
            self.on_clear()

    def get_field(self) -> str:
        return self._field_var.get()

    def get_value(self) -> str:
        return self._entry_var.get().strip()
