from datetime import datetime, timedelta
from decimal import Decimal
from db.connection import get_cursor
from models.transaction import Transaction


def _to_txn(row: dict) -> Transaction:
    return Transaction(
        transaction_id=row["TransactionId"],
        transaction_type_id=row["TransactionTypeId"],
        from_account_id=row["FromAccountId"],
        to_account_id=row["ToAccountId"],
        amount=Decimal(str(row["Amount"])),
        transaction_reference=row["TransactionReference"],
        description=row["Description"],
        transaction_status=row["TransactionStatus"],
        transaction_date=row["TransactionDate"],
    )


def find_by_id(transaction_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Transactions WHERE TransactionId = %s",
            (transaction_id,),
        )
        row = cursor.fetchone()
        return _to_txn(row) if row else None


def find_by_account_paged(account_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM Transactions
               WHERE FromAccountId = %s OR ToAccountId = %s
               ORDER BY TransactionDate DESC
               LIMIT %s OFFSET %s""",
            (account_id, account_id, page_size, offset),
        )
        return [_to_txn(r) for r in cursor.fetchall()]


def find_last10_by_account(account_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM Transactions
               WHERE FromAccountId = %s OR ToAccountId = %s
               ORDER BY TransactionDate DESC
               LIMIT 10""",
            (account_id, account_id),
        )
        return [_to_txn(r) for r in cursor.fetchall()]


def find_by_account_date_range(account_id: int, from_date: datetime, to_date: datetime):
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM Transactions
               WHERE (FromAccountId = %s OR ToAccountId = %s)
                 AND TransactionDate BETWEEN %s AND %s
               ORDER BY TransactionDate DESC""",
            (account_id, account_id, from_date, to_date),
        )
        return [_to_txn(r) for r in cursor.fetchall()]


def find_last_month_by_account(account_id: int):
    cutoff = datetime.now() - timedelta(days=30)
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM Transactions
               WHERE (FromAccountId = %s OR ToAccountId = %s)
                 AND TransactionDate >= %s
               ORDER BY TransactionDate DESC""",
            (account_id, account_id, cutoff),
        )
        return [_to_txn(r) for r in cursor.fetchall()]


def get_summary(account_id: int) -> dict:
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT
                 COALESCE(SUM(CASE WHEN ToAccountId = %s THEN Amount ELSE 0 END), 0) AS total_inbound,
                 COALESCE(SUM(CASE WHEN FromAccountId = %s THEN Amount ELSE 0 END), 0) AS total_outbound,
                 COUNT(CASE WHEN ToAccountId = %s THEN 1 END) AS inbound_count,
                 COUNT(CASE WHEN FromAccountId = %s THEN 1 END) AS outbound_count
               FROM Transactions
               WHERE FromAccountId = %s OR ToAccountId = %s""",
            (account_id, account_id, account_id, account_id, account_id, account_id),
        )
        return cursor.fetchone()


def create_tx(conn, txn: Transaction) -> int:
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO Transactions
           (TransactionTypeId, FromAccountId, ToAccountId, Amount,
            TransactionReference, Description, TransactionStatus, TransactionDate)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
        (txn.transaction_type_id, txn.from_account_id, txn.to_account_id,
         txn.amount, txn.transaction_reference, txn.description,
         txn.transaction_status, txn.transaction_date),
    )
    new_id = cursor.lastrowid
    cursor.close()
    return new_id


def count_by_account(account_id: int) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM Transactions WHERE FromAccountId = %s OR ToAccountId = %s",
            (account_id, account_id),
        )
        return cursor.fetchone()["cnt"]
