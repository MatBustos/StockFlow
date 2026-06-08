import tkinter as tk
from tkinter import ttk
from utils.constants import FONT_FAMILY, FONT_SIZE_NORMAL


class ValidatedEntry(ttk.Frame):
    def __init__(self, parent, label, var=None, show=None, **kwargs):
        super().__init__(parent)
        self.label = ttk.Label(self, text=label, width=15, anchor=tk.W)
        self.label.pack(side=tk.LEFT, padx=(0, 5))

        if var is None:
            self.var = tk.StringVar()
        else:
            self.var = var

        self.entry = ttk.Entry(self, textvariable=self.var, width=30, show=show)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def get(self):
        return self.var.get()

    def set(self, value):
        self.var.set(value)

    def clear(self):
        self.var.set("")

    def set_state(self, state):
        self.entry.configure(state=state)


class ValidatedCombo(ttk.Frame):
    def __init__(self, parent, label, values=None, **kwargs):
        super().__init__(parent)
        self.label = ttk.Label(self, text=label, width=15, anchor=tk.W)
        self.label.pack(side=tk.LEFT, padx=(0, 5))

        self.var = tk.StringVar()
        self.combo = ttk.Combobox(self, textvariable=self.var, values=values or [], state="readonly", width=28)
        self.combo.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def get(self):
        return self.var.get()

    def set(self, value):
        self.var.set(value)

    def set_values(self, values):
        self.combo["values"] = values

    def clear(self):
        self.var.set("")
