from dataclasses import dataclass
from typing import Optional


@dataclass
class Product:
    id: Optional[int] = None
    name: str = ""
    sku: str = ""
    description: str = ""
    unit_price: float = 0.0
    stock_quantity: int = 0
    reorder_level: int = 10
    category_id: Optional[int] = None
    is_active: bool = True
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
