from decimal import Decimal
from db.connection import get_cursor
from models.loan import Loan


def _to_loan(row: dict) -> Loan:
    return Loan(
        loan_id=row["LoanId"],
        loan_application_id=row["LoanApplicationId"],
        account_id=row["AccountId"],
        approved_amount=Decimal(str(row["ApprovedAmount"])),
        interest_rate=Decimal(str(row["InterestRate"])),
        tenure_months=row["TenureMonths"],
        emi_amount=Decimal(str(row["EMIAmount"])),
        outstanding_amount=Decimal(str(row["OutstandingAmount"])),
        start_date=row["StartDate"],
        end_date=row["EndDate"],
        loan_status=row["LoanStatus"],
    )


def find_by_id(loan_id: int):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Loans WHERE LoanId = %s", (loan_id,))
        row = cursor.fetchone()
        return _to_loan(row) if row else None


def find_by_application_id(application_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Loans WHERE LoanApplicationId = %s",
            (application_id,),
        )
        row = cursor.fetchone()
        return _to_loan(row) if row else None


def find_by_user_id_paged(user_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT l.*
               FROM Loans l
               JOIN LoanApplications la ON l.LoanApplicationId = la.LoanApplicationId
               WHERE la.UserId = %s
               ORDER BY l.LoanId DESC
               LIMIT %s OFFSET %s""",
            (user_id, page_size, offset),
        )
        return [_to_loan(r) for r in cursor.fetchall()]


def create(loan: Loan) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO Loans
               (LoanApplicationId, AccountId, ApprovedAmount, InterestRate, TenureMonths,
                EMIAmount, OutstandingAmount, StartDate, EndDate, LoanStatus)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (loan.loan_application_id, loan.account_id, loan.approved_amount, loan.interest_rate,
             loan.tenure_months, loan.emi_amount, loan.outstanding_amount,
             loan.start_date, loan.end_date, loan.loan_status),
        )
        return cursor.lastrowid


def update_outstanding(loan_id: int, outstanding_amount: Decimal, loan_status: str):
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE Loans SET OutstandingAmount=%s, LoanStatus=%s WHERE LoanId=%s",
            (outstanding_amount, loan_status, loan_id),
        )


def count_by_user_id(user_id: int) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT COUNT(*) AS cnt
               FROM Loans l
               JOIN LoanApplications la ON l.LoanApplicationId = la.LoanApplicationId
               WHERE la.UserId = %s""",
            (user_id,),
        )
        return cursor.fetchone()["cnt"]


def find_active_loan_by_account_id(account_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Loans WHERE AccountId = %s AND LoanStatus = 'Active' LIMIT 1",
            (account_id,),
        )
        row = cursor.fetchone()
        return _to_loan(row) if row else None

