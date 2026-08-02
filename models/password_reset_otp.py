from dataclasses import dataclass
from datetime import datetime


@dataclass
class PasswordResetOtp:
    id: int
    user_id: int
    otp: str
    expiry_date: datetime
    is_used: bool
    created_at: datetime
