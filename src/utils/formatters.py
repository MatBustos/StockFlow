def money(value):
    """12500 -> '$12.500' | 999.5 -> '$999,50' | -500 -> '-$500'."""
    try:
        number = float(value or 0)
    except (TypeError, ValueError):
        return "$0"
    sign = "-" if number < 0 else ""
    number = abs(number)
    if number.is_integer():
        return f"{sign}${int(number):,}".replace(",", ".")
    return (
        f"{sign}${number:,.2f}"
        .replace(",", "\x00")
        .replace(".", ",")
        .replace("\x00", ".")
    )


def qty(value):
    """300.0 -> '300' | 250.5 -> '250,5' | texto -> texto."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value or "")
    if number.is_integer():
        return str(int(number))
    return f"{number:g}".replace(".", ",")
