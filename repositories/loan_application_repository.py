from decimal import Decimal
from db.connection import get_cursor
from models.loan_application import LoanApplication


def _to_la(row: dict) -> LoanApplication:
    return LoanApplication(
        loan_application_id=row["LoanApplicationId"],
        user_id=row["UserId"],
        loan_type_id=row["LoanTypeId"],
        requested_amount=Decimal(str(row["RequestedAmount"])),
        tenure_months=row["TenureMonths"],
        purpose=row["Purpose"],
        monthly_income=Decimal(str(row["MonthlyIncome"])),
        application_status=row["ApplicationStatus"],
        applied_date=row["AppliedDate"],
        reviewed_by=row["ReviewedBy"],
        reviewed_date=row["ReviewedDate"],
        remarks=row["Remarks"],
    )


def find_by_id(application_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM LoanApplications WHERE LoanApplicationId = %s",
            (application_id,),
        )
        row = cursor.fetchone()
        return _to_la(row) if row else None


def find_by_user_id_paged(user_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM LoanApplications
               WHERE UserId = %s
               ORDER BY AppliedDate DESC
               LIMIT %s OFFSET %s""",
            (user_id, page_size, offset),
        )
        return [_to_la(r) for r in cursor.fetchall()]


def find_pending_paged(page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM LoanApplications
               WHERE ApplicationStatus = 'Pending'
               ORDER BY AppliedDate ASC
               LIMIT %s OFFSET %s""",
            (page_size, offset),
        )
        return [_to_la(r) for r in cursor.fetchall()]


def count_pending() -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM LoanApplications WHERE ApplicationStatus = 'Pending'"
        )
        return cursor.fetchone()["cnt"]


def create(la: LoanApplication) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO LoanApplications
               (UserId, LoanTypeId, RequestedAmount, TenureMonths, Purpose,
                MonthlyIncome, ApplicationStatus, AppliedDate)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
            (la.user_id, la.loan_type_id, la.requested_amount, la.tenure_months,
             la.purpose, la.monthly_income, la.application_status, la.applied_date),
        )
        return cursor.lastrowid


def update_status(application_id: int, status: str, reviewed_by: int, reviewed_date, remarks):
    with get_cursor() as cursor:
        cursor.execute(
            """UPDATE LoanApplications
               SET ApplicationStatus=%s, ReviewedBy=%s, ReviewedDate=%s, Remarks=%s
               WHERE LoanApplicationId=%s""",
            (status, reviewed_by, reviewed_date, remarks, application_id),
        )


def find_pending_by_user_id(user_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM LoanApplications
               WHERE UserId = %s AND ApplicationStatus = 'Pending'
               LIMIT 1""",
            (user_id,),
        )
        row = cursor.fetchone()
        return _to_la(row) if row else None

