from db.connection import get_cursor
from models.account_type import AccountType


def _to_account_type(row: dict) -> AccountType:
    return AccountType(
        account_type_id=row["AccountTypeId"],
        type_name=row["TypeName"],
    )


def find_by_id(account_type_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM AccountTypes WHERE AccountTypeId = %s",
            (account_type_id,),
        )
        row = cursor.fetchone()
        return _to_account_type(row) if row else None


def find_by_name(type_name: str):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM AccountTypes WHERE TypeName = %s",
            (type_name,),
        )
        row = cursor.fetchone()
        return _to_account_type(row) if row else None


def find_all():
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM AccountTypes ORDER BY AccountTypeId")
        return [_to_account_type(r) for r in cursor.fetchall()]
