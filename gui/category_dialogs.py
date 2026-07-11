import customtkinter as ctk
from tkinter import messagebox
from typing import Callable, Optional

from models.category import Category
from gui.widgets.form_fields import ValidatedEntry
from utils.constants import COLORS, FONTS


class CategoryFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, category: Optional[Category] = None,
                 on_save: Callable = None):
        super().__init__(parent)
        self.category = category
        self.on_save = on_save
        self.result = None

        self.title("Editar Categoria" if category else "Nueva Categoria")
        self.geometry("400x280")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])
        self.grab_set()

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        title = ctk.CTkLabel(
            container, text=self.title(), font=FONTS["subheading"],
            text_color=COLORS["text_primary"],
        )
        title.pack(pady=(0, 15))

        self._name_field = ValidatedEntry(
            container, label="Nombre", placeholder="Ej: Bebidas",
            width=340,
        )
        self._name_field.pack(pady=5)

        self._desc_field = ValidatedEntry(
            container, label="Descripcion", placeholder="Opcional",
            width=340,
        )
        self._desc_field.pack(pady=5)

        if category:
            self._name_field.set(category.name)
            self._desc_field.set(category.description or "")

        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(pady=(15, 0))

        save_btn = ctk.CTkButton(
            btn_frame, text="Guardar", command=self._save,
            width=120, height=34, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["accent_green"], hover_color="#27ae60",
            text_color="#ffffff",
        )
        save_btn.pack(side="left", padx=5)

        cancel_btn = ctk.CTkButton(
            btn_frame, text="Cancelar", command=self.destroy,
            width=120, height=34, font=("Segoe UI", 12),
            fg_color=COLORS["text_muted"], hover_color="#95a5a6",
            text_color="#ffffff",
        )
        cancel_btn.pack(side="left", padx=5)

    def _save(self):
        name = self._name_field.get().strip()
        if not name:
            messagebox.showwarning("Validacion", "El nombre de la categoria es obligatorio.", parent=self)
            return

        cat = Category(
            id=self.category.id if self.category else None,
            name=name,
            description=self._desc_field.get().strip(),
        )
        self.result = cat
        if self.on_save:
            self.on_save(cat)
        self.destroy()


class CategoryManagerDialog(ctk.CTkToplevel):
    def __init__(self, parent, category_repo):
        super().__init__(parent)
        self._repo = category_repo
        self._parent = parent

        self.title("Gestion de Categorias")
        self.geometry("550x450")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])
        self.grab_set()

        self._build_ui()
        self._load_categories()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            header, text="Gestion de Categorias", font=FONTS["subheading"],
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        add_btn = ctk.CTkButton(
            header, text="+ Nueva", command=self._add_category,
            width=100, height=34, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["accent_green"], hover_color="#27ae60",
            text_color="#ffffff",
        )
        add_btn.pack(side="right")

        from gui.widgets.data_table import DataTable
        columns = [
            {"key": "id", "label": "ID", "width": 50},
            {"key": "name", "label": "Nombre", "width": 200},
            {"key": "description", "label": "Descripcion", "width": 250},
        ]
        self._table = DataTable(self, columns=columns, height=12)
        self._table.pack(fill="both", expand=True, padx=20, pady=10)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(5, 15))

        edit_btn = ctk.CTkButton(
            btn_frame, text="Editar", command=self._edit_category,
            width=100, height=34, font=("Segoe UI", 12),
            fg_color=COLORS["accent_blue"], hover_color="#0a2a4a",
            text_color="#ffffff",
        )
        edit_btn.pack(side="left", padx=(0, 10))

        delete_btn = ctk.CTkButton(
            btn_frame, text="Eliminar", command=self._delete_category,
            width=100, height=34, font=("Segoe UI", 12),
            fg_color=COLORS["accent_red"], hover_color="#c0392b",
            text_color="#ffffff",
        )
        delete_btn.pack(side="left")

    def _load_categories(self):
        categories = self._repo.get_all()
        data = []
        for c in categories:
            data.append({
                "id": c.id, "name": c.name, "description": c.description or "",
            })
        self._table.set_data(data)

    def _add_category(self):
        dialog = CategoryFormDialog(self)
        self.wait_window(dialog)
        if dialog.result:
            self._repo.insert(dialog.result)
            self._load_categories()
            self._notify_parent()

    def _edit_category(self):
        sel = self._table.get_selected()
        if not sel:
            messagebox.showwarning("Seleccionar", "Seleccione una categoria para editar.", parent=self)
            return
        cat = self._repo.get_by_id(sel["id"])
        if not cat:
            return
        dialog = CategoryFormDialog(self, category=cat)
        self.wait_window(dialog)
        if dialog.result:
            self._repo.update(dialog.result)
            self._load_categories()
            self._notify_parent()

    def _delete_category(self):
        sel = self._table.get_selected()
        if not sel:
            messagebox.showwarning("Seleccionar", "Seleccione una categoria para eliminar.", parent=self)
            return
        if messagebox.askyesno("Confirmar", f"Eliminar categoria '{sel['name']}'?", parent=self):
            self._repo.delete(sel["id"])
            self._load_categories()
            self._notify_parent()

    def _notify_parent(self):
        pass
