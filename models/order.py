from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class OrderItem:
    id: Optional[int] = None
    order_id: Optional[int] = None
    product_id: int = 0
    quantity: int = 0
    unit_price: float = 0.0
    line_total: float = 0.0
    product_name: str = ""


@dataclass
class Order:
    id: Optional[int] = None
    order_number: str = ""
    customer_name: str = ""
    order_date: Optional[str] = None
    status: str = "pending"
    total_amount: float = 0.0
    notes: str = ""
    created_at: Optional[str] = None
    items: List[OrderItem] = field(default_factory=list)
