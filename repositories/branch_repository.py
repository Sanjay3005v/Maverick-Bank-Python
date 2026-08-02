from db.connection import get_cursor
from models.branch import Branch


def _to_branch(row: dict) -> Branch:
    return Branch(
        branch_id=row["BranchId"],
        branch_name=row["BranchName"],
        ifsc_code=row["IFSCCode"],
        address_line1=row["AddressLine1"],
        city=row["City"],
        state=row["State"],
        pincode=row["Pincode"],
        phone_number=row["PhoneNumber"],
        created_at=row["CreatedAt"],
    )


def find_by_id(branch_id: int):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Branches WHERE BranchId = %s", (branch_id,))
        row = cursor.fetchone()
        return _to_branch(row) if row else None


def find_by_ifsc(ifsc_code: str):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Branches WHERE IFSCCode = %s", (ifsc_code,))
        row = cursor.fetchone()
        return _to_branch(row) if row else None


def find_all_paged(page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Branches ORDER BY BranchId LIMIT %s OFFSET %s",
            (page_size, offset),
        )
        return [_to_branch(r) for r in cursor.fetchall()]


def count_all() -> int:
    with get_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM Branches")
        return cursor.fetchone()["cnt"]


def search_by_name(name: str):
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Branches WHERE BranchName LIKE %s ORDER BY BranchName",
            (f"%{name}%",),
        )
        return [_to_branch(r) for r in cursor.fetchall()]


def create(branch: Branch) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO Branches
               (BranchName, IFSCCode, AddressLine1, City, State, Pincode, PhoneNumber)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            (branch.branch_name, branch.ifsc_code, branch.address_line1,
             branch.city, branch.state, branch.pincode, branch.phone_number),
        )
        return cursor.lastrowid


def update(branch: Branch):
    with get_cursor() as cursor:
        cursor.execute(
            """UPDATE Branches
               SET BranchName=%s, IFSCCode=%s, AddressLine1=%s, City=%s,
                   State=%s, Pincode=%s, PhoneNumber=%s
               WHERE BranchId=%s""",
            (branch.branch_name, branch.ifsc_code, branch.address_line1,
             branch.city, branch.state, branch.pincode, branch.phone_number,
             branch.branch_id),
        )


def delete(branch_id: int):
    with get_cursor() as cursor:
        cursor.execute("DELETE FROM Branches WHERE BranchId = %s", (branch_id,))
