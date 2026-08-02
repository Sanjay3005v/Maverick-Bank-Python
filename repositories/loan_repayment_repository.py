from decimal import Decimal
from db.connection import get_cursor
from models.loan_repayment import LoanRepayment


def _to_repayment(row: dict) -> LoanRepayment:
    return LoanRepayment(
        repayment_id=row["RepaymentId"],
        loan_id=row["LoanId"],
        amount_paid=Decimal(str(row["AmountPaid"])),
        payment_date=row["PaymentDate"],
        payment_method=row["PaymentMethod"],
        remarks=row["Remarks"],
    )


def find_by_loan_id(loan_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM LoanRepayments WHERE LoanId = %s ORDER BY PaymentDate DESC",
            (loan_id,),
        )
        return [_to_repayment(r) for r in cursor.fetchall()]


def create(repayment: LoanRepayment) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO LoanRepayments
               (LoanId, AmountPaid, PaymentDate, PaymentMethod, Remarks)
               VALUES (%s,%s,%s,%s,%s)""",
            (repayment.loan_id, repayment.amount_paid, repayment.payment_date,
             repayment.payment_method, repayment.remarks),
        )
        return cursor.lastrowid
