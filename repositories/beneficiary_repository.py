from db.connection import get_cursor
from models.beneficiary import Beneficiary


def _to_beneficiary(row: dict) -> Beneficiary:
    return Beneficiary(
        beneficiary_id=row["BeneficiaryId"],
        user_id=row["UserId"],
        beneficiary_name=row["BeneficiaryName"],
        account_number=row["AccountNumber"],
        bank_name=row["BankName"],
        branch_name=row["BranchName"],
        ifsc_code=row["IFSCCode"],
        account_id=row["AccountId"],
        created_at=row["CreatedAt"],
    )


def find_by_id(beneficiary_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Beneficiaries WHERE BeneficiaryId = %s",
            (beneficiary_id,),
        )
        row = cursor.fetchone()
        return _to_beneficiary(row) if row else None


def find_by_user_id_paged(user_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM Beneficiaries
               WHERE UserId = %s
               ORDER BY BeneficiaryId
               LIMIT %s OFFSET %s""",
            (user_id, page_size, offset),
        )
        return [_to_beneficiary(r) for r in cursor.fetchall()]


def count_by_user_id(user_id: int) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM Beneficiaries WHERE UserId = %s",
            (user_id,),
        )
        return cursor.fetchone()["cnt"]


def create(beneficiary: Beneficiary) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO Beneficiaries
               (UserId, BeneficiaryName, AccountNumber, BankName, BranchName, IFSCCode, AccountId)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            (beneficiary.user_id, beneficiary.beneficiary_name, beneficiary.account_number,
             beneficiary.bank_name, beneficiary.branch_name, beneficiary.ifsc_code,
             beneficiary.account_id),
        )
        return cursor.lastrowid


def delete(beneficiary_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "DELETE FROM Beneficiaries WHERE BeneficiaryId = %s",
            (beneficiary_id,),
        )


def find_by_user_and_account(user_id: int, account_number: str):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Beneficiaries WHERE UserId = %s AND AccountNumber = %s",
            (user_id, account_number),
        )
        row = cursor.fetchone()
        return _to_beneficiary(row) if row else None

