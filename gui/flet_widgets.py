import flet as ft

COLORS = {
    "primary": "#6366F1",
    "secondary": "#8B5CF6",
    "success": "#06B6D4",
    "danger": "#EF4444",
    "warning": "#F59E0B",
    "bg": "#0B1320",
    "surface": "#161F32",
    "card": "#1F2A41",
    "text": "#F1F5F9",
    "text_secondary": "#94A3B8",
    "border": "#2E3B52",
    "hover": "rgba(99,102,241,0.12)",
    "sidebar": "rgba(99,102,241,0.15)",
    "selected": "rgba(99,102,241,0.25)",
}

CARD_SHADOW = ft.BoxShadow(
    spread_radius=1,
    blur_radius=10,
    color="#00000050",
    offset=ft.Offset(0, 4),
)

SUBTLE_SHADOW = ft.BoxShadow(
    spread_radius=0,
    blur_radius=6,
    color="#00000040",
    offset=ft.Offset(0, 2),
)

_BUTTON_BASE = dict(
    shape=ft.RoundedRectangleBorder(radius=10),
    padding=ft.Padding(18, 10, 18, 10),
    elevation={"": 2},
    overlay_color={"": "rgba(255,255,255,0.08)"},
    text_style=ft.TextStyle(size=13),
)

BUTTON_PRIMARY = ft.ButtonStyle(
    bgcolor={"": COLORS["primary"]},
    color={"": "white"},
    **_BUTTON_BASE,
)
BUTTON_SUCCESS = ft.ButtonStyle(
    bgcolor={"": COLORS["success"]},
    color={"": "white"},
    **_BUTTON_BASE,
)
BUTTON_DANGER = ft.ButtonStyle(
    bgcolor={"": COLORS["danger"]},
    color={"": "white"},
    **_BUTTON_BASE,
)
BUTTON_SECONDARY = ft.ButtonStyle(
    bgcolor={"": COLORS["secondary"]},
    color={"": "white"},
    **_BUTTON_BASE,
)
BUTTON_WARNING = ft.ButtonStyle(
    bgcolor={"": COLORS["warning"]},
    color={"": "white"},
    **_BUTTON_BASE,
)
BUTTON_OUTLINED = ft.ButtonStyle(
    color={"": COLORS["text_secondary"]},
    shape=ft.RoundedRectangleBorder(radius=10),
    side={"": ft.BorderSide(1, COLORS["border"])},
    padding=ft.Padding(18, 10, 18, 10),
    overlay_color={"": "rgba(255,255,255,0.05)"},
    text_style=ft.TextStyle(size=13),
)
BUTTON_GHOST = ft.ButtonStyle(
    color={"": COLORS["text_secondary"]},
    shape=ft.RoundedRectangleBorder(radius=10),
    padding=ft.Padding(18, 10, 18, 10),
    overlay_color={"": "rgba(255,255,255,0.05)"},
    text_style=ft.TextStyle(size=13),
)

BUTTON_EXCEL = ft.ButtonStyle(
    bgcolor={"": "#217346"},
    color={"": "white"},
    shape=ft.RoundedRectangleBorder(radius=10),
    padding=ft.Padding(18, 10, 18, 10),
    elevation={"": 2},
    overlay_color={"": "rgba(255,255,255,0.08)"},
    text_style=ft.TextStyle(size=13),
)



class DataTable(ft.Container):
    def __init__(self, columns: list, height: int = None, on_select=None):
        self._columns = columns
        self._on_select = on_select
        self._rows_data = []
        self._original_data = []
        self._tag_map = None
        self._sort_col = None
        self._sort_asc = True
        self._selected_index = None
        self._selected_key = None

        dt_columns = []
        for i, c in enumerate(columns):
            col_label = c.get("label", c["key"])
            dt_columns.append(ft.DataColumn(
                ft.Text(col_label, size=13, weight=ft.FontWeight.BOLD,
                        color=COLORS["text_secondary"]),
                on_sort=lambda e, idx=i: self._on_sort(idx),
            ))

        self._dt = ft.DataTable(
            columns=dt_columns,
            border=ft.Border(
                left=ft.BorderSide(1, COLORS["border"]),
                top=ft.BorderSide(1, COLORS["border"]),
                right=ft.BorderSide(1, COLORS["border"]),
                bottom=ft.BorderSide(1, COLORS["border"]),
            ),
            border_radius=12,
            heading_row_color=COLORS["card"],
            heading_row_height=44,
            data_row_min_height=42,
            data_row_max_height=54,
            data_row_color={
                "hovered": COLORS["hover"],
                "selected": COLORS["selected"],
            },            
            column_spacing=20,
            sort_column_index=None,
            sort_ascending=True,
        )
        super().__init__(
            content=ft.ListView([self._dt], expand=True),
            height=height,
            expand=height is None,
        )

    def _on_sort(self, col_idx):
        if self._sort_col == col_idx:
            if self._sort_asc is True:
                self._sort_asc = False
            else:
                self._sort_col = None
                self._sort_asc = None
                self._dt.sort_column_index = None
                self._dt.sort_ascending = True
                self._render_rows(self._original_data[:], self._tag_map)
                if self.page:
                    self.page.update()
                return
        else:
            self._sort_col = col_idx
            self._sort_asc = True

        key = self._columns[col_idx]["key"]
        sorted_data = sorted(
            self._original_data,
            key=lambda r: str(r.get(key, "")).lower(),
            reverse=not self._sort_asc,
        )
        self._dt.sort_column_index = col_idx
        self._dt.sort_ascending = self._sort_asc
        self._render_rows(sorted_data, self._tag_map)
        if self.page:
            self.page.update()

    def _render_rows(self, data, tag_map):
        self._rows_data = data
        colors = tag_map or {}
        rows = []
        for i, row in enumerate(data):
            cells = []
            for col in self._columns:
                key = col["key"]
                val = str(row.get(key, ""))
                color = colors.get(val, None)
                cells.append(ft.DataCell(ft.Text(val, color=color, size=13)))
            is_selected = (self._selected_key is not None and
                           row.get("id") == self._selected_key)
            rows.append(ft.DataRow(
                cells=cells,
                selected=is_selected,
                on_select_change=lambda e, idx=i: self._on_row_select(e, idx),
            ))
        self._dt.rows = rows

        if self._selected_key is not None:
            self._selected_index = None
            for i, row in enumerate(data):
                if row.get("id") == self._selected_key:
                    self._selected_index = i
                    break
            else:
                self._selected_key = None
        else:
            self._selected_index = None

        
    def set_data(self, data: list, tag_map: dict = None):
        self._original_data = data[:]
        self._tag_map = tag_map
        self._sort_col = None
        self._sort_asc = True
        self._dt.sort_column_index = None
        self._render_rows(data, tag_map)

    def clear(self):
        self._rows_data = []
        self._original_data = []
        self._cell_containers = []
        self._dt.rows = []
        self._sort_col = None
        self._dt.sort_column_index = None
        self._selected_index = None
        self._selected_key = None

    def _on_row_select(self, e, idx):
        if self._selected_index == idx and idx < len(self._dt.rows):
            self._dt.rows[idx].selected = False
            self._selected_index = None
            self._selected_key = None
            if self.page:
                self.page.update()
            return

        if self._selected_index is not None and self._selected_index < len(self._dt.rows):
            self._dt.rows[self._selected_index].selected = False
        if idx < len(self._dt.rows):
            self._dt.rows[idx].selected = True
            self._selected_index = idx
            if idx < len(self._rows_data):
                self._selected_key = self._rows_data[idx].get("id")
        if self.page:
            self.page.update()
        if self._on_select and idx < len(self._rows_data):
            self._on_select(self._rows_data[idx])
            
    def get_selected(self):
        if self._selected_index is not None and self._selected_index < len(self._rows_data):
            return self._rows_data[self._selected_index]
        return None


def show_snack(page, message, color="#10B981"):
    page.snack_bar = ft.SnackBar(
        ft.Text(message, color=COLORS["text"], size=13),
        bgcolor=color,
        behavior=ft.SnackBarBehavior.FLOATING,
        shape=ft.RoundedRectangleBorder(radius=10),
        margin=ft.Padding(20, 0, 20, 20),
        duration=3000,
    )
    page.snack_bar.open = True
    page.update()


def error_dialog(page, title, message):
    def close(e):
        page.pop_dialog()

    dlg = ft.AlertDialog(
        title=ft.Text(title, color=COLORS["text"], size=18, weight=ft.FontWeight.BOLD),
        content=ft.Text(message, color=COLORS["text_secondary"], size=13),
        actions=[ft.TextButton(content=ft.Text("OK", size=13), on_click=close)],
        shape=ft.RoundedRectangleBorder(radius=14),
        bgcolor=COLORS["surface"],
        title_padding=ft.Padding(24, 20, 24, 8),
        content_padding=ft.Padding(24, 8, 24, 16),
        actions_padding=ft.Padding(16, 8, 16, 16),
    )
    page.show_dialog(dlg)


def confirm_dialog(page, title, message, on_yes):
    def close():
        page.pop_dialog()

    def yes(e):
        page.pop_dialog()
        on_yes()

    dlg = ft.AlertDialog(
        title=ft.Text(title, color=COLORS["text"], size=18, weight=ft.FontWeight.BOLD),
        content=ft.Text(message, color=COLORS["text_secondary"], size=13),
        actions=[
            ft.TextButton(content=ft.Text("Cancelar", size=13), on_click=lambda e: close()),
            ft.TextButton(content=ft.Text("Confirmar", size=13),
                          on_click=yes,
                          style=ft.ButtonStyle(color={"": COLORS["danger"]})),
        ],
        shape=ft.RoundedRectangleBorder(radius=14),
        bgcolor=COLORS["surface"],
        title_padding=ft.Padding(24, 20, 24, 8),
        content_padding=ft.Padding(24, 8, 24, 16),
        actions_padding=ft.Padding(16, 8, 16, 16),
    )
    page.show_dialog(dlg)
