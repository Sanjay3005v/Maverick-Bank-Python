from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class Account:
    account_id: int
    user_id: int
    branch_id: int
    account_type_id: int
    account_number: str
    balance: Decimal
    status: str
    opened_date: datetime
    closed_date: Optional[datetime]
