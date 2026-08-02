from dataclasses import dataclass
from decimal import Decimal


@dataclass
class LoanType:
    loan_type_id: int
    loan_name: str
    interest_rate: Decimal
    minimum_amount: Decimal
    maximum_amount: Decimal
    minimum_tenure_months: int
    maximum_tenure_months: int
