from datetime import datetime


def format_currency(amount: float) -> str:
    return f"${amount:,.2f}"


def format_date(date_str: str) -> str:
    if not date_str:
        return ""
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime("%d/%m/%Y %H:%M")
    except (ValueError, TypeError):
        return date_str


def format_date_short(date_str: str) -> str:
    if not date_str:
        return ""
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return date_str


_order_counter = 0


def generate_order_number() -> str:
    global _order_counter
    _order_counter += 1
    now = datetime.now()
    return f"PED-{now.strftime('%Y%m%d')}-{now.strftime('%H%M%S')}-{_order_counter:04d}"
