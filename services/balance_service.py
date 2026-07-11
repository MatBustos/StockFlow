from typing import List, Optional, Dict
from datetime import date

from models.expense import Expense
from repositories.expense_repo import ExpenseRepository
from repositories.order_repo import OrderRepository
from utils.validators import ValidationError
from utils.constants import EXPENSE_CATEGORIES
from utils.validators import validate_non_empty, validate_positive_number


class BalanceService:
    def __init__(self, expense_repo: ExpenseRepository, order_repo: OrderRepository):
        self._expense_repo = expense_repo
        self._order_repo = order_repo

    def add_expense(self, expense: Expense) -> int:
        expense.description = validate_non_empty(expense.description, "Descripcion")
        expense.amount = validate_positive_number(expense.amount, "Monto")
        if expense.amount <= 0:
            raise ValidationError("El monto debe ser mayor a cero.")
        if not expense.expense_date:
            expense.expense_date = date.today().isoformat()
        return self._expense_repo.insert(expense)

    def delete_expense(self, expense_id: int):
        self._expense_repo.delete(expense_id)

    def get_expenses(self, start_date: str = None, end_date: str = None) -> List[Expense]:
        if start_date and end_date:
            return self._expense_repo.get_by_date_range(start_date, end_date)
        return self._expense_repo.get_all()

    def get_expense_categories(self) -> List[str]:
        return EXPENSE_CATEGORIES

    def calculate_balance(self, start_date: str, end_date: str) -> Dict:
        expenses = self._expense_repo.get_by_date_range(start_date, end_date)
        total_expenses = sum(e.amount for e in expenses)

        orders = self._order_repo.get_by_date_range(start_date, end_date)
        total_income = sum(o.total_amount for o in orders)

        expenses_by_category: Dict[str, float] = {}
        for e in expenses:
            cat = e.category if e.category else "Otro"
            expenses_by_category[cat] = expenses_by_category.get(cat, 0) + e.amount

        return {
            "start_date": start_date,
            "end_date": end_date,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "result": total_income - total_expenses,
            "expenses_by_category": expenses_by_category,
            "orders": orders,
            "expenses": expenses,
        }
