from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class LoanApplication:
    loan_application_id: int
    user_id: int
    loan_type_id: int
    requested_amount: Decimal
    tenure_months: int
    purpose: str
    monthly_income: Decimal
    application_status: str
    applied_date: datetime
    reviewed_by: Optional[int]
    reviewed_date: Optional[datetime]
    remarks: Optional[str]
