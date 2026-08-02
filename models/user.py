from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class User:
    user_id: int
    role_id: int
    first_name: str
    last_name: Optional[str]
    email: str
    phone_number: str
    password_hash: str
    gender: str
    date_of_birth: date
    aadhaar_number: str
    pan_number: str
    address_line1: str
    address_line2: Optional[str]
    city: str
    state: str
    pincode: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
