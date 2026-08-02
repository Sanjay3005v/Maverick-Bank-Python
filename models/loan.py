from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class Loan:
    loan_id: int
    loan_application_id: int
    account_id: int
    approved_amount: Decimal
    interest_rate: Decimal
    tenure_months: int
    emi_amount: Decimal
    outstanding_amount: Decimal
    start_date: date
    end_date: date
    loan_status: str
