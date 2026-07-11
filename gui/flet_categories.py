import flet as ft
from models.category import Category
from gui.flet_widgets import COLORS, DataTable, error_dialog, confirm_dialog
from gui.flet_widgets import BUTTON_PRIMARY, BUTTON_SUCCESS, BUTTON_DANGER


class CategoryManagerDialog:
    def __init__(self, page, cat_repo):
        self._page = page
        self._repo = cat_repo

        self._dt = DataTable(columns=[
            {"key": "id", "label": "ID"},
            {"key": "name", "label": "Nombre"},
            {"key": "desc", "label": "Descripcion"},
        ])
        self._refresh()

        def close(e):
            page.pop_dialog()

        dlg = ft.AlertDialog(
            title=ft.Text("Gestion de Categorias", size=18,
                          weight=ft.FontWeight.BOLD, color=COLORS["text"]),
            content=ft.Container(
                width=580,
                height=480,
                content=ft.Column([
                    ft.ElevatedButton("+ Nueva Categoria",
                        on_click=lambda e: self._add(),
                        style=BUTTON_SUCCESS),
                    ft.Container(content=self._dt, expand=True),
                    ft.Row([
                        ft.ElevatedButton("Editar",
                            on_click=lambda e: self._edit(),
                            style=BUTTON_PRIMARY),
                        ft.ElevatedButton("Eliminar",
                            on_click=lambda e: self._delete(),
                            style=BUTTON_DANGER),
                        ft.Container(expand=True),
                        ft.TextButton(content=ft.Text("Cerrar", size=13),
                                      on_click=close),
                    ]),
                ], spacing=14),
            ),
            shape=ft.RoundedRectangleBorder(radius=14),
            bgcolor=COLORS["surface"],
            title_padding=ft.Padding(28, 24, 28, 8),
            content_padding=ft.Padding(28, 8, 28, 20),
            actions_padding=ft.Padding(20, 12, 20, 16),
        )
        page.show_dialog(dlg)

    def _refresh(self):
        cats = self._repo.get_all()
        data = [{"id": str(c.id), "name": c.name, "desc": c.description or ""}
                for c in cats]
        self._dt.set_data(data)

    def _add(self):
        self._form_dialog(None)

    def _edit(self):
        sel = self._dt.get_selected()
        if not sel:
            error_dialog(self._page, "Error", "Seleccione una categoria")
            return
        cat = self._repo.get_by_id(int(sel["id"]))
        if cat:
            self._form_dialog(cat)

    def _delete(self):
        sel = self._dt.get_selected()
        if not sel:
            error_dialog(self._page, "Error", "Seleccione una categoria")
            return
        confirm_dialog(self._page, "Eliminar",
                       f"Eliminar categoria '{sel['name']}'?", lambda: (
            self._repo.delete(int(sel["id"])),
            self._refresh(),
            self._page.update(),
        ))

    def _form_dialog(self, category):
        name_field = ft.TextField(label="Nombre *", width=380, dense=True,
                                   bgcolor=COLORS["bg"], color=COLORS["text"],
                                   border_color=COLORS["border"],
                                   border_radius=10,
                                   text_size=13,
                                   label_style=ft.TextStyle(
                                       size=12, color=COLORS["text_secondary"]))
        desc_field = ft.TextField(label="Descripcion", width=380, dense=True,
                                   bgcolor=COLORS["bg"], color=COLORS["text"],
                                   border_color=COLORS["border"],
                                   border_radius=10,
                                   text_size=13,
                                   label_style=ft.TextStyle(
                                       size=12, color=COLORS["text_secondary"]))
        if category:
            name_field.value = category.name
            desc_field.value = category.description or ""

        def save(e):
            name = name_field.value.strip()
            if not name:
                error_dialog(self._page, "Error", "Nombre obligatorio")
                return
            cat = Category(id=category.id if category else None,
                           name=name, description=desc_field.value.strip())
            if category:
                self._repo.update(cat)
            else:
                self._repo.insert(cat)
            self._page.pop_dialog()
            self._refresh()
            self._page.update()

        inner_dlg = ft.AlertDialog(
            title=ft.Text("Editar Categoria" if category else "Nueva Categoria",
                          size=18, weight=ft.FontWeight.BOLD,
                          color=COLORS["text"]),
            content=ft.Container(
                width=420,
                content=ft.Column([
                    name_field, desc_field,
                    ft.Row([
                        ft.TextButton(content=ft.Text("Cancelar", size=13),
                                      on_click=lambda e: self._page.pop_dialog()),
                        ft.ElevatedButton("Guardar", on_click=save,
                                          style=BUTTON_SUCCESS),
                    ], alignment=ft.MainAxisAlignment.END),
                ], spacing=10, tight=True),
            ),
            shape=ft.RoundedRectangleBorder(radius=14),
            bgcolor=COLORS["surface"],
            title_padding=ft.Padding(24, 18, 24, 4),
            content_padding=ft.Padding(24, 8, 24, 12),
            actions_padding=ft.Padding(20, 8, 20, 8),
        )
        self._page.show_dialog(inner_dlg)
