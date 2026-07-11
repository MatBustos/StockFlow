from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import BarChart, PieChart, Reference
from datetime import date
from utils.formatters import format_currency, format_date_short


HEADER_FILL = PatternFill(start_color="0F3460", end_color="0F3460", fill_type="solid")
HEADER_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Segoe UI", size=16, bold=True, color="0F3460")
SUBTITLE_FONT = Font(name="Segoe UI", size=11, color="7F8C8D")
DATA_FONT = Font(name="Segoe UI", size=11)
MONEY_FONT = Font(name="Segoe UI", size=11, color="2ECC71")
NEGATIVE_FONT = Font(name="Segoe UI", size=11, color="E74C3C")
GREEN_FILL = PatternFill(start_color="D5F5E3", end_color="D5F5E3", fill_type="solid")
RED_FILL = PatternFill(start_color="FADBD8", end_color="FADBD8", fill_type="solid")
YELLOW_FILL = PatternFill(start_color="FEF9E7", end_color="FEF9E7", fill_type="solid")
LIGHT_GRAY_FILL = PatternFill(start_color="F2F3F4", end_color="F2F3F4", fill_type="solid")
STATUS_OK_FILL = PatternFill(start_color="D5F5E3", end_color="D5F5E3", fill_type="solid")
STATUS_OK_FONT = Font(name="Segoe UI", size=11, bold=True, color="27AE60")
STATUS_LOW_FILL = PatternFill(start_color="FADBD8", end_color="FADBD8", fill_type="solid")
STATUS_LOW_FONT = Font(name="Segoe UI", size=11, bold=True, color="E74C3C")
STATUS_OUT_FILL = PatternFill(start_color="922B21", end_color="922B21", fill_type="solid")
STATUS_OUT_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")

THIN_BORDER = Border(
    left=Side(style="thin", color="BDC3C7"),
    right=Side(style="thin", color="BDC3C7"),
    top=Side(style="thin", color="BDC3C7"),
    bottom=Side(style="thin", color="BDC3C7"),
)


def _style_header_row(ws, row, num_cols):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER


def _style_data_cell(ws, row, col, is_currency=False):
    cell = ws.cell(row=row, column=col)
    cell.font = DATA_FONT
    cell.border = THIN_BORDER
    if is_currency:
        cell.number_format = '"$"#,##0'
        cell.font = MONEY_FONT
    cell.alignment = Alignment(horizontal="right" if is_currency else "left", vertical="center")


def _auto_fit_columns(ws):
    for col_idx in range(1, ws.max_column + 1):
        max_len = 0
        col_letter = get_column_letter(col_idx)
        for row in range(1, ws.max_row + 1):
            val = str(ws.cell(row=row, column=col_idx).value or "")
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = min(max_len + 4, 45)


def _add_title_block(ws, title, subtitles=None, start_row=1):
    ws.cell(row=start_row, column=1, value=title).font = TITLE_FONT
    ws.cell(row=start_row, column=1).alignment = Alignment(vertical="center")

    row = start_row + 1
    if subtitles:
        for sub in subtitles:
            ws.cell(row=row, column=1, value=sub).font = SUBTITLE_FONT
            row += 1
    return row


def _create_sheet_table(ws, headers, data, start_row, table_name):
    for col_idx, header in enumerate(headers, 1):
        ws.cell(row=start_row, column=col_idx, value=header)
    _style_header_row(ws, start_row, len(headers))

    for row_idx, row_data in enumerate(data, start_row + 1):
        for col_idx, (header, value) in enumerate(zip(headers, row_data), 1):
            is_currency = any(kw in header.lower() for kw in ["total", "monto", "importe", "precio", "ingreso", "resultado"])
            ws.cell(row=row_idx, column=col_idx, value=value)
            _style_data_cell(ws, row_idx, col_idx, is_currency=is_currency)

    last_row = start_row + len(data)
    if data:
        ref = f"A{start_row}:{get_column_letter(len(headers))}{last_row}"
        tab = Table(displayName=table_name, ref=ref)
        style = TableStyleInfo(
            name="TableStyleMedium2", showFirstColumn=False,
            showLastColumn=False, showRowStripes=True, showColumnStripes=False,
        )
        tab.tableStyleInfo = style
        ws.add_table(tab)

    ws.freeze_panes = ws.cell(row=start_row + 1, column=1)
    return last_row


class ExcelExporter:

    @staticmethod
    def export_inventory(filename: str, headers: list, data: list):
        wb = Workbook()
        ws = wb.active
        ws.title = "Inventario"

        today = date.today().strftime("%d/%m/%Y")
        row = _add_title_block(ws, "StockFlow - Inventario", [
            f"Reporte generado: {today}",
            f"Total productos: {len(data)}",
            "",
        ], start_row=1)

        hdr_row = row + 1
        for col_idx, header in enumerate(headers, 1):
            ws.cell(row=hdr_row, column=col_idx, value=header)
        _style_header_row(ws, hdr_row, len(headers))

        col_map = {h.lower(): i for i, h in enumerate(headers)}

        for row_idx, row_data in enumerate(data, hdr_row + 1):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.font = DATA_FONT
                cell.border = THIN_BORDER

            status_i = col_map.get("estado")
            if status_i is not None:
                cell = ws.cell(row=row_idx, column=status_i + 1)
                val = str(cell.value or "").upper()
                if val == "OK":
                    cell.fill = STATUS_OK_FILL
                    cell.font = STATUS_OK_FONT
                elif val == "BAJO":
                    cell.fill = STATUS_LOW_FILL
                    cell.font = STATUS_LOW_FONT
                elif val == "SIN STOCK":
                    cell.fill = STATUS_OUT_FILL
                    cell.font = STATUS_OUT_FONT

            price_i = col_map.get("precio")
            if price_i is not None:
                c = ws.cell(row=row_idx, column=price_i + 1)
                if isinstance(c.value, (int, float)):
                    c.number_format = '"$"#,##0.00'
                c.alignment = Alignment(horizontal="right", vertical="center")

            stock_i = col_map.get("stock")
            if stock_i is not None:
                c = ws.cell(row=row_idx, column=stock_i + 1)
                if isinstance(c.value, (int, float)):
                    c.number_format = '#,##0'
                c.alignment = Alignment(horizontal="right", vertical="center")

            value_i = col_map.get("valor total")
            if value_i is not None:
                c = ws.cell(row=row_idx, column=value_i + 1)
                if isinstance(c.value, (int, float)):
                    c.number_format = '"$"#,##0.00'
                    c.font = MONEY_FONT
                c.alignment = Alignment(horizontal="right", vertical="center")

        _auto_fit_columns(ws)
        wb.save(filename)

    @staticmethod
    def export_balance(filename: str, result: dict):
        wb = Workbook()

        ws_resumen = wb.active
        ws_resumen.title = "Resumen"
        today = date.today().strftime("%d/%m/%Y")
        row = _add_title_block(ws_resumen, "StockFlow - Balance", [
            f"Reporte generado: {today}",
            f"Periodo: {result['start_date']} al {result['end_date']}",
            "",
        ], start_row=1)

        summary_headers = ["Concepto", "Importe"]
        summary_data = [
            ["Ingresos", result["total_income"]],
            ["Egresos", result["total_expenses"]],
            ["Balance", result["result"]],
        ]
        _create_sheet_table(ws_resumen, summary_headers, summary_data, row + 1, "Resumen")

        for data_row_idx, (label, amount) in enumerate(summary_data, row + 2):
            amount_cell = ws_resumen.cell(row=data_row_idx, column=2)
            amount_cell.number_format = '"$"#,##0.00'
            if label == "Balance":
                amount_cell.font = Font(name="Segoe UI", size=12, bold=True,
                                        color="2ECC71" if amount >= 0 else "E74C3C")
                amount_cell.fill = GREEN_FILL if amount >= 0 else RED_FILL
            elif label == "Ingresos":
                amount_cell.font = Font(name="Segoe UI", size=11, color="2ECC71")
            elif label == "Egresos":
                amount_cell.font = Font(name="Segoe UI", size=11, color="E74C3C")

        _auto_fit_columns(ws_resumen)
        ws_resumen.column_dimensions["A"].width = 22
        ws_resumen.column_dimensions["B"].width = 20

        pie = PieChart()
        pie.title = "Ingresos vs Egresos"
        pie.style = 10
        labels = Reference(ws_resumen, min_col=1, min_row=row + 2, max_row=row + 3)
        values = Reference(ws_resumen, min_col=2, min_row=row + 1, max_row=row + 3)
        pie.add_data(values, titles_from_data=True)
        pie.set_categories(labels)
        pie.width = 16
        pie.height = 12
        ws_resumen.add_chart(pie, "D1")

        ws_ingresos = wb.create_sheet("Ingresos")
        income_headers = ["Nro Pedido", "Fecha", "Total"]
        income_data = []
        for o in result["orders"]:
            income_data.append([
                o.order_number,
                format_date_short(o.order_date),
                o.total_amount,
            ])
        _create_sheet_table(ws_ingresos, income_headers, income_data, 1, "Ingresos")
        for r in range(2, 2 + len(income_data)):
            c = ws_ingresos.cell(row=r, column=3)
            c.number_format = '"$"#,##0.00'
            c.font = MONEY_FONT
            c.alignment = Alignment(horizontal="right", vertical="center")
        _auto_fit_columns(ws_ingresos)

        ws_egresos = wb.create_sheet("Egresos")
        expense_headers = ["Descripcion", "Categoria", "Monto", "Fecha"]
        expense_data = []
        for e in result["expenses"]:
            expense_data.append([
                e.description,
                e.category or "Sin categoria",
                e.amount,
                format_date_short(e.expense_date),
            ])
        _create_sheet_table(ws_egresos, expense_headers, expense_data, 1, "Egresos")
        for r in range(2, 2 + len(expense_data)):
            c = ws_egresos.cell(row=r, column=3)
            c.number_format = '"$"#,##0.00'
            c.font = NEGATIVE_FONT
            c.alignment = Alignment(horizontal="right", vertical="center")
        _auto_fit_columns(ws_egresos)

        if result.get("expenses_by_category"):
            ws_chart = wb.create_sheet("Graficos")

            ws_chart.cell(row=1, column=1, value="Categoria").font = HEADER_FONT
            ws_chart.cell(row=1, column=1).fill = HEADER_FILL
            ws_chart.cell(row=1, column=1).border = THIN_BORDER
            ws_chart.cell(row=1, column=2, value="Monto").font = HEADER_FONT
            ws_chart.cell(row=1, column=2).fill = HEADER_FILL
            ws_chart.cell(row=1, column=2).border = THIN_BORDER

            for i, (cat, amt) in enumerate(result["expenses_by_category"].items(), 2):
                ws_chart.cell(row=i, column=1, value=cat).font = DATA_FONT
                ws_chart.cell(row=i, column=1).border = THIN_BORDER
                ws_chart.cell(row=i, column=2, value=amt).font = MONEY_FONT
                ws_chart.cell(row=i, column=2).number_format = '"$"#,##0.00'
                ws_chart.cell(row=i, column=2).border = THIN_BORDER

            num_cats = len(result["expenses_by_category"])

            pie = PieChart()
            pie.title = "Gastos por Categoria"
            pie.style = 10
            cats = Reference(ws_chart, min_col=1, min_row=2, max_row=1 + num_cats)
            vals = Reference(ws_chart, min_col=2, min_row=1, max_row=1 + num_cats)
            pie.add_data(vals, titles_from_data=True)
            pie.set_categories(cats)
            pie.width = 18
            pie.height = 14
            ws_chart.add_chart(pie, "D1")

            bar = BarChart()
            bar.type = "col"
            bar.title = "Gastos por Categoria"
            bar.style = 10
            bar.y_axis.title = "Monto ($)"
            bar.x_axis.title = "Categoria"
            bar.add_data(vals, titles_from_data=True)
            bar.set_categories(cats)
            bar.width = 18
            bar.height = 14
            bar.shape = 4
            ws_chart.add_chart(bar, "D18")

            _auto_fit_columns(ws_chart)

        if income_data:
            ws_inc_chart = wb.get_sheet_by_name("Ingresos")
            inc_chart = BarChart()
            inc_chart.type = "col"
            inc_chart.title = "Ingresos por Pedido"
            inc_chart.style = 10
            inc_chart.y_axis.title = "Monto ($)"
            inc_chart.x_axis.title = "Pedido"
            inc_vals = Reference(ws_inc_chart, min_col=3, min_row=1, max_row=1 + len(income_data))
            inc_cats = Reference(ws_inc_chart, min_col=1, min_row=2, max_row=1 + len(income_data))
            inc_chart.add_data(inc_vals, titles_from_data=True)
            inc_chart.set_categories(inc_cats)
            inc_chart.width = 22
            inc_chart.height = 14
            last_col = get_column_letter(ws_inc_chart.max_column + 2)
            ws_inc_chart.add_chart(inc_chart, f"{last_col}1")

        wb.save(filename)

    @staticmethod
    def export_report(filename: str, report_title: str, headers: list, data: list,
                      summary_lines: list = None):
        wb = Workbook()
        ws = wb.active
        ws.title = "Informe"

        today = date.today().strftime("%d/%m/%Y")
        row = _add_title_block(ws, f"StockFlow - {report_title}", [
            f"Reporte generado: {today}",
            "",
        ], start_row=1)

        if summary_lines:
            for line in summary_lines:
                ws.cell(row=row, column=1, value=line).font = Font(
                    name="Segoe UI", size=11, bold=True, color="0F3460")
                row += 1
            row += 1

        rows = [[row.get(h, "") if isinstance(row, dict) else row[i]
                 for i, h in enumerate(headers)]
                for row in data]
        _create_sheet_table(ws, headers, rows, row, "Datos")

        for col_idx, header in enumerate(headers, 1):
            hl = header.lower()
            is_currency = any(kw in hl for kw in ["total", "monto", "importe", "precio", "ingreso", "resultado", "valor"])
            is_number = any(kw in hl for kw in ["stock", "cantidad", "qty"])
            if is_currency or is_number:
                for r in range(row + 1, row + 1 + len(rows)):
                    c = ws.cell(row=r, column=col_idx)
                    if is_currency:
                        c.number_format = '"$"#,##0.00'
                        c.font = MONEY_FONT
                    elif is_number:
                        c.number_format = '#,##0'
                    c.alignment = Alignment(horizontal="right", vertical="center")

        _auto_fit_columns(ws)
        wb.save(filename)

    @staticmethod
    def export_executive_summary(filename: str, dashboard_data: dict):
        wb = Workbook()
        ws = wb.active
        ws.title = "Resumen Ejecutivo"

        today = date.today().strftime("%d/%m/%Y")
        row = _add_title_block(ws, "StockFlow - Resumen Ejecutivo", [
            f"Reporte generado: {today}",
            "",
        ], start_row=1)

        kpi_headers = ["Indicador", "Valor", "Detalle"]
        kpi_data = []

        total_products = dashboard_data.get("total_products", 0)
        kpi_data.append(["Total Productos", total_products, f"{total_products} en catalogo"])

        total_orders = dashboard_data.get("total_orders", 0)
        pending = dashboard_data.get("pending_orders", 0)
        kpi_data.append(["Total Pedidos", total_orders, f"{pending} pendientes"])

        total_income = dashboard_data.get("total_income", 0)
        kpi_data.append(["Ingresos Totales", total_income, "Ventas acumuladas"])

        low_stock = dashboard_data.get("low_stock_count", 0)
        low_detail = "Requieren reposicion" if low_stock > 0 else "Todo en orden"
        kpi_data.append(["Stock Bajo", low_stock, low_detail])

        _create_sheet_table(ws, kpi_headers, kpi_data, row, "KPIs")

        for r in range(row + 1, row + 1 + len(kpi_data)):
            val_cell = ws.cell(row=r, column=2)
            label = ws.cell(row=r, column=1).value
            if label and "Ingresos" in str(label):
                val_cell.number_format = '"$"#,##0.00'
                val_cell.font = Font(name="Segoe UI", size=12, bold=True, color="2ECC71")
            elif label and "Stock Bajo" in str(label):
                if val_cell.value and int(val_cell.value) > 0:
                    val_cell.font = Font(name="Segoe UI", size=12, bold=True, color="E74C3C")
                else:
                    val_cell.font = Font(name="Segoe UI", size=12, bold=True, color="27AE60")

        _auto_fit_columns(ws)
        ws.column_dimensions["A"].width = 22
        ws.column_dimensions["B"].width = 18
        ws.column_dimensions["C"].width = 25

        wb.save(filename)
