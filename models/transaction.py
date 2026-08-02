from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class Transaction:
    transaction_id: int
    transaction_type_id: int
    from_account_id: Optional[int]
    to_account_id: Optional[int]
    amount: Decimal
    transaction_reference: str
    description: Optional[str]
    transaction_status: str
    transaction_date: datetime
