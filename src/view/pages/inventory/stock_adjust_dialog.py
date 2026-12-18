import flet as ft

from src.config.theme import COLORS
from src.utils.formatters import qty
from src.utils.exceptions import BusinessError
from src.view.components.save_button import refresh_save_button, save_button


class StockAdjustDialog(ft.AlertDialog):
    """Ajuste manual del stock de un insumo.

    Tres modos, que son las tres cosas que pasan en un local:
    entra mercadería (entrada), se tira o se pierde (merma),
    o se contó y hay otra cantidad (ajuste exacto).

    El botón Guardar está en gris hasta que la cantidad sea válida.
    """

    def __init__(self, supply, on_save):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._supply = supply
        self._on_save = on_save

        self._mode = ft.RadioGroup(
            value="entrada",
            content=ft.Column(
                [
                    ft.Radio(value="entrada", label="Entrada  (+)"),
                    ft.Radio(value="merma", label="Merma  (−)"),
                    ft.Radio(value="ajuste", label="Ajuste exacto  (=)"),
                ],
                tight=True,
            ),
            on_change=lambda e: self._refresh(),
        )
        self._amount = ft.TextField(
            label="Cantidad",
            color=COLORS["text"],
            hint_text=f"En {supply.unit}",
            on_change=lambda e: self._refresh(),
        )
        self._preview = ft.Text("", color=COLORS["accent"])
        self._error = ft.Text(color=COLORS["error"], visible=False)
        self._button = save_button(lambda e: self._save())

        self.title = ft.Text(f"Ajustar stock de {supply.name}", color=COLORS["text"])
        self.content = ft.Container(
            width=360,
            content=ft.Column(
                [
                    ft.Text(
                        f"Ahora: {qty(supply.stock)} {supply.unit}",
                        color=COLORS["accent"],
                    ),
                    self._mode,
                    self._amount,
                    self._preview,
                    self._error,
                ],
                tight=True,
            ),
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            self._button,
        ]
        self._refresh()

    # ------------------------------------------------------------------
    # Validación en vivo
    # ------------------------------------------------------------------
    def _read_amount(self):
        raw = (self._amount.value or "").strip()
        if not raw:
            return None
        try:
            amount = float(raw.replace(",", "."))
        except ValueError:
            return None
        return amount if amount >= 0 else None

    def _result(self):
        """Stock resultante, o None si la operación no es válida."""
        amount = self._read_amount()
        if amount is None:
            return None
        mode = self._mode.value
        if mode == "entrada":
            return self._supply.stock + amount
        if mode == "merma":
            return self._supply.stock - amount if amount <= self._supply.stock else None
        return amount  # ajuste exacto

    def _refresh(self):
        result = self._result()
        refresh_save_button(self._button, result is not None)
        if result is None:
            amount = self._read_amount()
            if self._mode.value == "merma" and amount is not None:
                self._preview.value = (
                    f"La merma supera el stock ({qty(self._supply.stock)} "
                    f"{self._supply.unit})"
                )
                self._preview.color = COLORS["error"]
            else:
                self._preview.value = ""
        else:
            self._preview.value = f"Quedará: {qty(result)} {self._supply.unit}"
            self._preview.color = COLORS["accent"]

    def _save(self):
        try:
            self._on_save(self._supply.id, self._mode.value, self._amount.value)
        except BusinessError as err:
            self._error.value = str(err)
            self._error.visible = True
            self.update()
            return
        self.page.pop_dialog()


class SupplySettingsDialog(ft.AlertDialog):
    """Unidad de medida y stock mínimo de un insumo (lo cuantitativo)."""

    def __init__(self, supply, on_save):
        super().__init__(modal=True, bgcolor=COLORS["surface"])
        self._supply = supply
        self._on_save = on_save

        self._unit = ft.TextField(
            label="Unidad de medida",
            value=supply.unit,
            color=COLORS["text"],
            hint_text="Ej: g, kg, ml, unidad...",
            on_change=lambda e: self._refresh(),
        )
        self._minimum = ft.TextField(
            label="Stock mínimo",
            value=qty(supply.minimum),
            color=COLORS["text"],
            hint_text=f"En {supply.unit or 'su unidad'}",
            on_change=lambda e: self._refresh(),
        )
        self._error = ft.Text(color=COLORS["error"], visible=False)
        self._button = save_button(lambda e: self._save())

        self.title = ft.Text(f"{supply.name}", color=COLORS["text"])
        self.content = ft.Container(
            width=360,
            content=ft.Column(
                [
                    ft.Text(
                        f"Stock actual: {qty(supply.stock)} {supply.unit}",
                        color=COLORS["accent"],
                    ),
                    self._unit,
                    self._minimum,
                    self._error,
                ],
                tight=True,
            ),
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            self._button,
        ]
        self._refresh()

    def _valid(self):
        if not (self._unit.value or "").strip():
            return False
        try:
            return float(str(self._minimum.value).replace(",", ".")) >= 0
        except (TypeError, ValueError):
            return False

    def _refresh(self):
        refresh_save_button(self._button, self._valid())

    def _save(self):
        try:
            self._on_save(self._supply.id, self._unit.value, self._minimum.value)
        except BusinessError as err:
            self._error.value = str(err)
            self._error.visible = True
            self.update()
            return
        self.page.pop_dialog()
