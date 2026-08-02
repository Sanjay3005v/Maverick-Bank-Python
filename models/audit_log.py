from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class AuditLog:
    audit_log_id: int
    user_id: int
    action: str
    entity_name: str
    entity_id: int
    old_values: Optional[str]
    new_values: Optional[str]
    action_date: datetime
