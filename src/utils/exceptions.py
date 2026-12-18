class BusinessError(Exception):
    """Los datos son válidos pero no cumplen con las reglas de negocio."""


class InsufficientStockError(BusinessError):
    """No hay suficiente stock para completar la operación."""
