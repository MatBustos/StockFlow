import customtkinter as ctk
from typing import Optional, List


class ValidatedEntry(ctk.CTkFrame):
    def __init__(self, parent, label: str = "", width: int = 300, placeholder: str = "",
                 height: int = 34, font_size: int = 13):
        super().__init__(parent, fg_color="transparent")

        self._label = ctk.CTkLabel(self, text=label, font=("Segoe UI", 12),
                                     text_color="#bdc3c7", anchor="w")
        self._label.grid(row=0, column=0, sticky="w", pady=(0, 2))

        self._var = ctk.StringVar()
        self._entry = ctk.CTkEntry(
            self, textvariable=self._var, placeholder_text=placeholder,
            width=width, height=height, font=("Segoe UI", font_size),
            fg_color="#1e2a3a", border_color="#0f3460",
            text_color="#ecf0f1",
        )
        self._entry.grid(row=1, column=0, sticky="ew")

        self.grid_columnconfigure(0, weight=1)

    def get(self) -> str:
        return self._var.get()

    def set(self, value: str):
        self._var.set(value)

    def clear(self):
        self._var.set("")

    def set_state(self, state: str):
        self._entry.configure(state=state)

    @property
    def widget(self):
        return self._entry


class ValidatedCombo(ctk.CTkFrame):
    def __init__(self, parent, label: str = "", values: List[str] = None,
                 width: int = 300, height: int = 34, font_size: int = 13):
        super().__init__(parent, fg_color="transparent")

        self._label = ctk.CTkLabel(self, text=label, font=("Segoe UI", 12),
                                     text_color="#bdc3c7", anchor="w")
        self._label.grid(row=0, column=0, sticky="w", pady=(0, 2))

        self._var = ctk.StringVar()
        self._combo = ctk.CTkOptionMenu(
            self, values=values or [], variable=self._var,
            width=width, height=height, font=("Segoe UI", font_size),
            fg_color="#0f3460", button_color="#0f3460",
            text_color="#ecf0f1", dropdown_fg_color="#1e2a3a",
            dropdown_text_color="#ecf0f1",
            dropdown_hover_color="#0f3460",
        )
        self._combo.grid(row=1, column=0, sticky="ew")

        self.grid_columnconfigure(0, weight=1)

    def get(self) -> str:
        return self._var.get()

    def set(self, value: str):
        self._var.set(value)

    def set_values(self, values: List[str]):
        self._combo.configure(values=values)

    def clear(self):
        self._var.set("")
