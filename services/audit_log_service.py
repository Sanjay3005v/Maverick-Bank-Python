from datetime import datetime
from models.audit_log import AuditLog
import repositories.audit_log_repository as audit_log_repo
from utils.auth import require_roles


def log(actor_user_id: int, action: str, entity_name: str, entity_id: int,
        old_values=None, new_values=None):
    try:
        entry = AuditLog(
            audit_log_id=0,
            user_id=actor_user_id,
            action=action,
            entity_name=entity_name,
            entity_id=entity_id,
            old_values=old_values,
            new_values=new_values,
            action_date=datetime.now(),
        )
        audit_log_repo.create(entry)
    except Exception:
        pass


def list_all_paged(page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee"])
    logs = audit_log_repo.find_all_paged(page, page_size)
    total = audit_log_repo.count_all()
    return logs, total


def list_by_user_paged(target_user_id: int, page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee"])
    logs = audit_log_repo.find_by_user_id_paged(target_user_id, page, page_size)
    total = audit_log_repo.count_by_user_id(target_user_id)
    return logs, total


def list_by_branch_paged(branch_id: int, page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee"])
    logs = audit_log_repo.find_by_branch_id_paged(branch_id, page, page_size)
    total = audit_log_repo.count_by_branch_id(branch_id)
    return logs, total
