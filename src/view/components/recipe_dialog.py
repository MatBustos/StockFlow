import flet as ft

from src.config.theme import COLORS
from src.utils.exceptions import BusinessError
from src.utils.formatters import qty
from src.utils.text import normalize_text
from src.view.components.error_dialog import show_error
from src.view.components.save_button import refresh_save_button, save_button


class RecipeDialog(ft.AlertDialog):
    """Edita la receta de una opción final: qué insumos la componen y cuánto.

    Ej: 'Grand / Doble' = 300 g de carne + 1 pan + 60 g de cheddar + 20 g de lechuga.

    Mismo estilo que ExtrasDialog: buscador, insumos agrupados por categoría,
    un tick para elegir, y a la derecha la cantidad con su unidad.
    """

    def __init__(self, supplies, node, on_save):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._supplies = supplies
        self._on_save = on_save
        known = {s.id for s in supplies}
        # {supply_id: texto de la cantidad} de los insumos tildados
        self._selected = {
            item["supply_id"]: qty(item.get("quantity"))
            for item in node.get("recipe") or []
            if item.get("supply_id") in known
        }
        # Ingredientes de insumos que ya no están en la lista (ej: inhabilitados):
        # no se muestran, pero se conservan para no perder la receta al guardar.
        self._kept = [
            dict(item)
            for item in node.get("recipe") or []
            if item.get("supply_id") not in known
        ]
        self._quantity_fields = {}  # {supply_id: TextField} de las filas visibles

        self._search = ft.TextField(
            label="Buscar insumo...",
            color=COLORS["text"],
            prefix_icon=ft.Icons.SEARCH,
            on_change=lambda e: self._on_search(),
        )
        self._count = ft.Text("", color=COLORS["accent"])
        self._rows = ft.Column(expand=True, spacing=2, scroll=ft.ScrollMode.AUTO)
        self._button = save_button(lambda e: self._save())
        self._refresh()

        self.title = ft.Text("Receta", color=COLORS["text"])
        self.content = ft.Container(
            width=540,
            height=520,
            content=ft.Column(
                [self._search, self._count, self._rows],
                spacing=8,
            ),
        )
        self.actions = [
            ft.TextButton("Ninguno", on_click=lambda e: self._clear()),
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            self._button,
        ]

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    @staticmethod
    def _qty_text(value):
        try:
            return f"{float(value):.10g}"
        except (TypeError, ValueError):
            return str(value or "")

    def _filtered(self):
        search = normalize_text(self._search.value or "")
        return [
            s
            for s in self._supplies
            if search in normalize_text(s.name)
            or search in normalize_text(getattr(s, "category", "") or "")
        ]

    def _valid(self):
        """Al menos un ingrediente con cantidad numérica mayor a cero."""
        if self._kept:
            return True
        for text in self._selected.values():
            try:
                if float(str(text).replace(",", ".")) > 0:
                    return True
            except (TypeError, ValueError):
                continue
        return False

    def _update_button(self):
        refresh_save_button(self._button, self._valid())

    def _refresh(self):
        self._update_button()
        self._quantity_fields = {}
        controls = []
        by_category = {}
        for supply in self._filtered():
            by_category.setdefault(supply.category or "Otros", []).append(supply)
        for category, items in by_category.items():
            controls.append(
                ft.Text(
                    category.upper(),
                    size=11,
                    weight=ft.FontWeight.BOLD,
                    color=COLORS["accent"],
                )
            )
            controls.extend(self._row(supply) for supply in items)
        if not controls:
            controls.append(ft.Text("Sin resultados", color=COLORS["accent"]))
        self._rows.controls = controls
        self._update_count()

    def _row(self, supply):
        checked = supply.id in self._selected
        field = ft.TextField(
            value=self._selected.get(supply.id, ""),
            hint_text="Cantidad",
            width=110,
            dense=True,
            color=COLORS["text"],
            disabled=not checked,
            on_change=lambda e, supply=supply: self._change_quantity(
                supply, e.control.value
            ),
        )
        self._quantity_fields[supply.id] = field
        return ft.Row(
            [
                ft.Container(
                    ft.Checkbox(
                        label=supply.name,
                        value=checked,
                        on_change=lambda e, supply=supply: self._toggle(
                            supply, e.control.value
                        ),
                    ),
                    expand=True,
                ),
                field,
                ft.Text(supply.unit, width=60, color=COLORS["accent"]),
            ],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _update_count(self):
        total = len(self._selected) + len(self._kept)
        self._count.value = (
            "Ningún ingrediente" if total == 0 else f"{total} ingredientes"
        )

    # ------------------------------------------------------------------
    # Edición
    # ------------------------------------------------------------------
    def _on_search(self):
        self._refresh()
        self.update()

    def _toggle(self, supply, checked):
        if checked:
            self._selected.setdefault(supply.id, "")
        else:
            self._selected.pop(supply.id, None)
        field = self._quantity_fields.get(supply.id)
        if field is not None:
            field.disabled = not checked
            if not checked:
                field.value = ""
        self._update_count()
        self._update_button()
        self.update()

    def _change_quantity(self, supply, value):
        self._selected[supply.id] = value
        self._update_button()

    def _clear(self):
        self._selected.clear()
        self._kept.clear()
        self._refresh()
        self.update()

    # ------------------------------------------------------------------
    # Guardado
    # ------------------------------------------------------------------
    def _save(self):
        try:
            recipe = []
            names = {s.id: s.name for s in self._supplies}
            for supply_id, text in self._selected.items():
                try:
                    quantity = float(str(text).replace(",", "."))
                except ValueError:
                    raise BusinessError(
                        f"Escribí la cantidad de '{names[supply_id]}' (un número)."
                    )
                if quantity <= 0:
                    raise BusinessError(
                        f"La cantidad de '{names[supply_id]}' debe ser mayor a cero."
                    )
                recipe.append({"supply_id": supply_id, "quantity": quantity})
            recipe.extend(dict(item) for item in self._kept)
            self._on_save(recipe)
        except BusinessError as err:
            show_error(self.page, str(err))
            return
        self.page.pop_dialog()
