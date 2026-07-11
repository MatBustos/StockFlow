from dataclasses import dataclass
from typing import Optional


@dataclass
class Expense:
    id: Optional[int] = None
    description: str = ""
    category: str = ""
    amount: float = 0.0
    expense_date: str = ""
    notes: str = ""
    created_at: str = ""
