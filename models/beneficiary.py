from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Beneficiary:
    beneficiary_id: int
    user_id: int
    beneficiary_name: str
    account_number: str
    bank_name: str
    branch_name: str
    ifsc_code: str
    account_id: Optional[int]
    created_at: datetime
