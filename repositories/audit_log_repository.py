from db.connection import get_cursor
from models.audit_log import AuditLog


def _to_log(row: dict) -> AuditLog:
    return AuditLog(
        audit_log_id=row["AuditLogId"],
        user_id=row["UserId"],
        action=row["Action"],
        entity_name=row["EntityName"],
        entity_id=row["EntityId"],
        old_values=row["OldValues"],
        new_values=row["NewValues"],
        action_date=row["ActionDate"],
    )


def create(log: AuditLog) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO AuditLogs
               (UserId, Action, EntityName, EntityId, OldValues, NewValues, ActionDate)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            (log.user_id, log.action, log.entity_name, log.entity_id,
             log.old_values, log.new_values, log.action_date),
        )
        return cursor.lastrowid


def find_all_paged(page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM AuditLogs
               ORDER BY ActionDate DESC
               LIMIT %s OFFSET %s""",
            (page_size, offset),
        )
        return [_to_log(r) for r in cursor.fetchall()]


def count_all() -> int:
    with get_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM AuditLogs")
        return cursor.fetchone()["cnt"]


def find_by_user_id_paged(user_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM AuditLogs
               WHERE UserId = %s
               ORDER BY ActionDate DESC
               LIMIT %s OFFSET %s""",
            (user_id, page_size, offset),
        )
        return [_to_log(r) for r in cursor.fetchall()]


def count_by_user_id(user_id: int) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM AuditLogs WHERE UserId = %s",
            (user_id,),
        )
        return cursor.fetchone()["cnt"]


def find_by_branch_id_paged(branch_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM AuditLogs
               WHERE (EntityName = 'Branch' AND EntityId = %s)
                  OR (EntityName = 'Account' AND EntityId IN (SELECT AccountId FROM Accounts WHERE BranchId = %s))
                  OR (EntityName = 'Transaction' AND EntityId IN (
                      SELECT TransactionId FROM Transactions 
                      WHERE FromAccountId IN (SELECT AccountId FROM Accounts WHERE BranchId = %s)
                         OR ToAccountId IN (SELECT AccountId FROM Accounts WHERE BranchId = %s)
                  ))
                  OR (EntityName = 'Loan' AND EntityId IN (
                      SELECT LoanId FROM Loans 
                      WHERE AccountId IN (SELECT AccountId FROM Accounts WHERE BranchId = %s)
                  ))
               ORDER BY ActionDate DESC
               LIMIT %s OFFSET %s""",
            (branch_id, branch_id, branch_id, branch_id, branch_id, page_size, offset),
        )
        return [_to_log(r) for r in cursor.fetchall()]


def count_by_branch_id(branch_id: int) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT COUNT(*) AS cnt FROM AuditLogs
               WHERE (EntityName = 'Branch' AND EntityId = %s)
                  OR (EntityName = 'Account' AND EntityId IN (SELECT AccountId FROM Accounts WHERE BranchId = %s))
                  OR (EntityName = 'Transaction' AND EntityId IN (
                      SELECT TransactionId FROM Transactions 
                      WHERE FromAccountId IN (SELECT AccountId FROM Accounts WHERE BranchId = %s)
                         OR ToAccountId IN (SELECT AccountId FROM Accounts WHERE BranchId = %s)
                  ))
                  OR (EntityName = 'Loan' AND EntityId IN (
                      SELECT LoanId FROM Loans 
                      WHERE AccountId IN (SELECT AccountId FROM Accounts WHERE BranchId = %s)
                  ))""",
            (branch_id, branch_id, branch_id, branch_id, branch_id),
        )
        return cursor.fetchone()["cnt"]
