from decimal import Decimal
from db.connection import get_cursor
from models.loan_type import LoanType


def _to_lt(row: dict) -> LoanType:
    return LoanType(
        loan_type_id=row["LoanTypeId"],
        loan_name=row["LoanName"],
        interest_rate=Decimal(str(row["InterestRate"])),
        minimum_amount=Decimal(str(row["MinimumAmount"])),
        maximum_amount=Decimal(str(row["MaximumAmount"])),
        minimum_tenure_months=row["MinimumTenureMonths"],
        maximum_tenure_months=row["MaximumTenureMonths"],
    )


def find_by_id(loan_type_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM LoanTypes WHERE LoanTypeId = %s",
            (loan_type_id,),
        )
        row = cursor.fetchone()
        return _to_lt(row) if row else None


def find_by_name(loan_name: str):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM LoanTypes WHERE LoanName = %s",
            (loan_name,),
        )
        row = cursor.fetchone()
        return _to_lt(row) if row else None


def find_all_paged(page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM LoanTypes ORDER BY LoanTypeId LIMIT %s OFFSET %s",
            (page_size, offset),
        )
        return [_to_lt(r) for r in cursor.fetchall()]


def count_all() -> int:
    with get_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM LoanTypes")
        return cursor.fetchone()["cnt"]


def create(lt: LoanType) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO LoanTypes
               (LoanName, InterestRate, MinimumAmount, MaximumAmount,
                MinimumTenureMonths, MaximumTenureMonths)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (lt.loan_name, lt.interest_rate, lt.minimum_amount, lt.maximum_amount,
             lt.minimum_tenure_months, lt.maximum_tenure_months),
        )
        return cursor.lastrowid


def update(lt: LoanType):
    with get_cursor() as cursor:
        cursor.execute(
            """UPDATE LoanTypes
               SET LoanName=%s, InterestRate=%s, MinimumAmount=%s, MaximumAmount=%s,
                   MinimumTenureMonths=%s, MaximumTenureMonths=%s
               WHERE LoanTypeId=%s""",
            (lt.loan_name, lt.interest_rate, lt.minimum_amount, lt.maximum_amount,
             lt.minimum_tenure_months, lt.maximum_tenure_months, lt.loan_type_id),
        )


def delete(loan_type_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "DELETE FROM LoanTypes WHERE LoanTypeId = %s",
            (loan_type_id,),
        )
