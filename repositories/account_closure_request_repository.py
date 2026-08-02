from db.connection import get_cursor
from models.account_closure_request import AccountClosureRequest


def _to_acr(row: dict) -> AccountClosureRequest:
    return AccountClosureRequest(
        request_id=row["RequestId"],
        account_id=row["AccountId"],
        requested_by=row["RequestedBy"],
        request_date=row["RequestDate"],
        status=row["Status"],
        reviewed_by=row["ReviewedBy"],
        reviewed_date=row["ReviewedDate"],
        remarks=row["Remarks"],
    )


def find_by_id(request_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM AccountClosureRequests WHERE RequestId = %s",
            (request_id,),
        )
        row = cursor.fetchone()
        return _to_acr(row) if row else None


def find_pending_by_account(account_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM AccountClosureRequests
               WHERE AccountId = %s AND Status = 'Pending'""",
            (account_id,),
        )
        row = cursor.fetchone()
        return _to_acr(row) if row else None


def find_pending_paged(page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM AccountClosureRequests
               WHERE Status = 'Pending'
               ORDER BY RequestDate ASC
               LIMIT %s OFFSET %s""",
            (page_size, offset),
        )
        return [_to_acr(r) for r in cursor.fetchall()]


def count_pending() -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM AccountClosureRequests WHERE Status = 'Pending'"
        )
        return cursor.fetchone()["cnt"]


def create(req: AccountClosureRequest) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO AccountClosureRequests
               (AccountId, RequestedBy, RequestDate, Status)
               VALUES (%s,%s,%s,%s)""",
            (req.account_id, req.requested_by, req.request_date, req.status),
        )
        return cursor.lastrowid


def update_status(request_id: int, status: str, reviewed_by: int, reviewed_date, remarks):
    with get_cursor() as cursor:
        cursor.execute(
            """UPDATE AccountClosureRequests
               SET Status=%s, ReviewedBy=%s, ReviewedDate=%s, Remarks=%s
               WHERE RequestId=%s""",
            (status, reviewed_by, reviewed_date, remarks, request_id),
        )
