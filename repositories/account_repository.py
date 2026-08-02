from decimal import Decimal
from db.connection import get_cursor
from models.account import Account


def _to_account(row: dict) -> Account:
    return Account(
        account_id=row["AccountId"],
        user_id=row["UserId"],
        branch_id=row["BranchId"],
        account_type_id=row["AccountTypeId"],
        account_number=row["AccountNumber"],
        balance=Decimal(str(row["Balance"])),
        status=row["Status"],
        opened_date=row["OpenedDate"],
        closed_date=row["ClosedDate"],
    )


def find_by_id(account_id: int):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Accounts WHERE AccountId = %s", (account_id,))
        row = cursor.fetchone()
        return _to_account(row) if row else None


def find_detail_by_id(account_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT a.*, b.BranchName, b.IFSCCode, b.AddressLine1 AS BranchAddress,
                      b.City AS BranchCity, b.State AS BranchState, b.Pincode AS BranchPincode,
                      at.TypeName AS AccountTypeName,
                      u.FirstName, u.LastName, u.Email
               FROM Accounts a
               JOIN Branches b ON a.BranchId = b.BranchId
               JOIN AccountTypes at ON a.AccountTypeId = at.AccountTypeId
               JOIN Users u ON a.UserId = u.UserId
               WHERE a.AccountId = %s""",
            (account_id,),
        )
        return cursor.fetchone()


def find_by_account_number(account_number: str):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Accounts WHERE AccountNumber = %s",
            (account_number,),
        )
        row = cursor.fetchone()
        return _to_account(row) if row else None


def find_by_user_id_paged(user_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Accounts WHERE UserId = %s ORDER BY AccountId LIMIT %s OFFSET %s",
            (user_id, page_size, offset),
        )
        return [_to_account(r) for r in cursor.fetchall()]


def count_by_user_id(user_id: int) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM Accounts WHERE UserId = %s",
            (user_id,),
        )
        return cursor.fetchone()["cnt"]


def find_first_active_by_user_id(user_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Accounts WHERE UserId = %s AND Status = 'Active' LIMIT 1",
            (user_id,),
        )
        row = cursor.fetchone()
        return _to_account(row) if row else None


def find_all_paged(page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Accounts ORDER BY AccountId LIMIT %s OFFSET %s",
            (page_size, offset),
        )
        return [_to_account(r) for r in cursor.fetchall()]


def count_all() -> int:
    with get_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM Accounts")
        return cursor.fetchone()["cnt"]


def create(account: Account) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO Accounts
               (UserId, BranchId, AccountTypeId, AccountNumber, Balance, Status, OpenedDate)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            (account.user_id, account.branch_id, account.account_type_id,
             account.account_number, account.balance, account.status, account.opened_date),
        )
        return cursor.lastrowid


def update_status(account_id: int, status: str):
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE Accounts SET Status=%s WHERE AccountId=%s",
            (status, account_id),
        )


def close_account(account_id: int, closed_date):
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE Accounts SET Status='Closed', ClosedDate=%s WHERE AccountId=%s",
            (closed_date, account_id),
        )


def update_balance(account_id: int, new_balance: Decimal):
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE Accounts SET Balance=%s WHERE AccountId=%s",
            (new_balance, account_id),
        )


def update_balance_tx(conn, account_id: int, new_balance: Decimal):
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Accounts SET Balance=%s WHERE AccountId=%s",
        (new_balance, account_id),
    )
    cursor.close()
