import re


def validate_non_empty(value: str, field_name: str) -> str:
    if not value or not value.strip():
        raise ValueError(f"{field_name} no puede estar vacío.")
    return value.strip()


def validate_positive_number(value, field_name: str) -> float:
    try:
        num = float(value)
    except (ValueError, TypeError):
        raise ValueError(f"{field_name} debe ser un número válido.")
    if num < 0:
        raise ValueError(f"{field_name} no puede ser negativo.")
    return num


def validate_positive_integer(value, field_name: str) -> int:
    try:
        num = int(value)
    except (ValueError, TypeError):
        raise ValueError(f"{field_name} debe ser un número entero válido.")
    if num < 0:
        raise ValueError(f"{field_name} no puede ser negativo.")
    return num


def validate_strict_positive_integer(value, field_name: str) -> int:
    try:
        num = int(value)
    except (ValueError, TypeError):
        raise ValueError(f"{field_name} debe ser un número entero válido.")
    if num <= 0:
        raise ValueError(f"{field_name} debe ser mayor a cero.")
    return num


def validate_sku_format(sku: str) -> str:
    cleaned = sku.strip().upper()
    if not cleaned:
        raise ValueError("El SKU no puede estar vacío.")
    if len(cleaned) > 50:
        raise ValueError("El SKU no puede superar los 50 caracteres.")
    if not re.match(r'^[A-Z0-9\-]+$', cleaned):
        raise ValueError("El SKU solo puede contener letras, números y guiones.")
    return cleaned


def validate_max_length(value: str, field_name: str, max_length: int) -> str:
    if len(value) > max_length:
        raise ValueError(f"{field_name} no puede superar los {max_length} caracteres.")
    return value
