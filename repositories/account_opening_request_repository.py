from decimal import Decimal
from db.connection import get_cursor
from models.account_opening_request import AccountOpeningRequest


def _to_aor(row: dict) -> AccountOpeningRequest:
    return AccountOpeningRequest(
        request_id=row["RequestId"],
        user_id=row["UserId"],
        branch_id=row["BranchId"],
        account_type_id=row["AccountTypeId"],
        initial_deposit=Decimal(str(row["InitialDeposit"])),
        request_date=row["RequestDate"],
        status=row["Status"],
        reviewed_by=row["ReviewedBy"],
        reviewed_date=row["ReviewedDate"],
        remarks=row["Remarks"],
        created_account_id=row["CreatedAccountId"],
    )


def find_by_id(request_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM AccountOpeningRequests WHERE RequestId = %s",
            (request_id,),
        )
        row = cursor.fetchone()
        return _to_aor(row) if row else None


def find_duplicate_pending(user_id: int, branch_id: int, account_type_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM AccountOpeningRequests
               WHERE UserId=%s AND BranchId=%s AND AccountTypeId=%s AND Status='Pending'""",
            (user_id, branch_id, account_type_id),
        )
        row = cursor.fetchone()
        return _to_aor(row) if row else None


def find_by_user_id_paged(user_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM AccountOpeningRequests
               WHERE UserId = %s
               ORDER BY RequestDate DESC
               LIMIT %s OFFSET %s""",
            (user_id, page_size, offset),
        )
        return [_to_aor(r) for r in cursor.fetchall()]


def find_pending_paged(page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM AccountOpeningRequests
               WHERE Status = 'Pending'
               ORDER BY RequestDate ASC
               LIMIT %s OFFSET %s""",
            (page_size, offset),
        )
        return [_to_aor(r) for r in cursor.fetchall()]


def count_pending() -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM AccountOpeningRequests WHERE Status = 'Pending'"
        )
        return cursor.fetchone()["cnt"]


def create(req: AccountOpeningRequest) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO AccountOpeningRequests
               (UserId, BranchId, AccountTypeId, InitialDeposit, RequestDate, Status)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (req.user_id, req.branch_id, req.account_type_id,
             req.initial_deposit, req.request_date, req.status),
        )
        return cursor.lastrowid


def update_status(request_id: int, status: str, reviewed_by: int,
                  reviewed_date, remarks, created_account_id):
    with get_cursor() as cursor:
        cursor.execute(
            """UPDATE AccountOpeningRequests
               SET Status=%s, ReviewedBy=%s, ReviewedDate=%s, Remarks=%s, CreatedAccountId=%s
               WHERE RequestId=%s""",
            (status, reviewed_by, reviewed_date, remarks, created_account_id, request_id),
        )


def count_by_user_id(user_id: int) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM AccountOpeningRequests WHERE UserId = %s",
            (user_id,),
        )
        return cursor.fetchone()["cnt"]


def find_pending_by_user_id(user_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM AccountOpeningRequests WHERE UserId = %s AND Status = 'Pending' LIMIT 1",
            (user_id,),
        )
        row = cursor.fetchone()
        return _to_aor(row) if row else None

