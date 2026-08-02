from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class AccountOpeningRequest:
    request_id: int
    user_id: int
    branch_id: int
    account_type_id: int
    initial_deposit: Decimal
    request_date: datetime
    status: str
    reviewed_by: Optional[int]
    reviewed_date: Optional[datetime]
    remarks: Optional[str]
    created_account_id: Optional[int]
