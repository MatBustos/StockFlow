from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Product:
    id: Optional[int] = None
    name: str = ""
    sku: str = ""
    description: str = ""
    price: float = 0.0
    stock: int = 0
    category_id: Optional[int] = None
    reorder_level: int = 5
    is_active: bool = True
    created_at: str = ""
    updated_at: str = ""
    category_name: str = ""
