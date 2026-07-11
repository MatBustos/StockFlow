from datetime import datetime


def format_currency(amount: float) -> str:
    return f"${amount:,.0f}"


def format_date(date_str: str) -> str:
    if not date_str:
        return ""
    try:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
            for sep in (" ", "T"):
                full = f"{fmt.replace(' ', sep)}"
                try:
                    dt = datetime.strptime(date_str, full)
                    return dt.strftime("%d/%m/%Y %H:%M")
                except ValueError:
                    continue
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return date_str


def format_date_short(date_str: str) -> str:
    if not date_str:
        return ""
    try:
        dt = datetime.strptime(date_str[:10], "%Y-%m-%d")
        return dt.strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return date_str


_order_counter = 0


def generate_order_number() -> str:
    global _order_counter
    import datetime as dt
    _order_counter += 1
    now = dt.datetime.now()
    return f"PED-{now.strftime('%Y%m%d-%H%M%S')}-{_order_counter:04d}"
