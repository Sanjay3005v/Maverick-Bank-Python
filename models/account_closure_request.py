from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class AccountClosureRequest:
    request_id: int
    account_id: int
    requested_by: int
    request_date: datetime
    status: str
    reviewed_by: Optional[int]
    reviewed_date: Optional[datetime]
    remarks: Optional[str]
