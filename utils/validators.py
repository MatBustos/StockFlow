import re


class ValidationError(Exception):
    pass


def validate_non_empty(value: str, field_name: str = "Valor") -> str:
    if not value or not value.strip():
        raise ValidationError(f"{field_name} no puede estar vacio.")
    return value.strip()


def validate_positive_number(value, field_name: str = "Valor") -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name} debe ser un numero valido.")
    if num < 0:
        raise ValidationError(f"{field_name} no puede ser negativo.")
    return num


def validate_positive_integer(value, field_name: str = "Valor") -> int:
    try:
        num = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name} debe ser un numero entero valido.")
    if num < 0:
        raise ValidationError(f"{field_name} no puede ser negativo.")
    return num


def validate_strict_positive_integer(value, field_name: str = "Valor") -> int:
    num = validate_positive_integer(value, field_name)
    if num <= 0:
        raise ValidationError(f"{field_name} debe ser mayor a cero.")
    return num


def validate_sku_format(value: str, field_name: str = "SKU") -> str:
    value = value.strip().upper()
    if not value:
        raise ValidationError(f"{field_name} no puede estar vacio.")
    if not re.match(r'^[A-Z0-9\-]+$', value):
        raise ValidationError(f"{field_name} solo permite mayusculas, numeros y guiones.")
    if len(value) > 50:
        raise ValidationError(f"{field_name} no puede exceder 50 caracteres.")
    return value


def validate_max_length(value: str, max_len: int, field_name: str = "Valor") -> str:
    if len(value) > max_len:
        raise ValidationError(f"{field_name} no puede exceder {max_len} caracteres.")
    return value


def validate_stock_non_negative(value, field_name: str = "Stock") -> int:
    return validate_positive_integer(value, field_name)
