from dataclasses import dataclass
from datetime import datetime


@dataclass
class Branch:
    branch_id: int
    branch_name: str
    ifsc_code: str
    address_line1: str
    city: str
    state: str
    pincode: str
    phone_number: str
    created_at: datetime
