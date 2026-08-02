from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass
class LoanRepayment:
    repayment_id: int
    loan_id: int
    amount_paid: Decimal
    payment_date: date
    payment_method: str
    remarks: Optional[str]
