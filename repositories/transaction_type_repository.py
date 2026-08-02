from db.connection import get_cursor
from models.transaction_type import TransactionType


def _to_tt(row: dict) -> TransactionType:
    return TransactionType(
        transaction_type_id=row["TransactionTypeId"],
        type_name=row["TypeName"],
    )


def find_by_name(type_name: str):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM TransactionTypes WHERE TypeName = %s",
            (type_name,),
        )
        row = cursor.fetchone()
        return _to_tt(row) if row else None


def find_by_name_tx(conn, type_name: str):
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute(
        "SELECT * FROM TransactionTypes WHERE TypeName = %s",
        (type_name,),
    )
    row = cursor.fetchone()
    cursor.close()
    return _to_tt(row) if row else None


def find_all():
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM TransactionTypes ORDER BY TransactionTypeId")
        return [_to_tt(r) for r in cursor.fetchall()]
