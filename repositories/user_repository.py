from db.connection import get_cursor
from models.user import User


def _to_user(row: dict) -> User:
    return User(
        user_id=row["UserId"],
        role_id=row["RoleId"],
        first_name=row["FirstName"],
        last_name=row["LastName"],
        email=row["Email"],
        phone_number=row["PhoneNumber"],
        password_hash=row["PasswordHash"],
        gender=row["Gender"],
        date_of_birth=row["DateOfBirth"],
        aadhaar_number=row["AadhaarNumber"],
        pan_number=row["PANNumber"],
        address_line1=row["AddressLine1"],
        address_line2=row["AddressLine2"],
        city=row["City"],
        state=row["State"],
        pincode=row["Pincode"],
        is_active=bool(row["IsActive"]),
        created_at=row["CreatedAt"],
        updated_at=row["UpdatedAt"],
    )


def find_by_id(user_id: int):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Users WHERE UserId = %s", (user_id,))
        row = cursor.fetchone()
        return _to_user(row) if row else None


def find_by_email(email: str):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Users WHERE Email = %s", (email,))
        row = cursor.fetchone()
        return _to_user(row) if row else None


def find_by_phone(phone: str):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Users WHERE PhoneNumber = %s", (phone,))
        row = cursor.fetchone()
        return _to_user(row) if row else None


def find_by_aadhaar(aadhaar: str):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Users WHERE AadhaarNumber = %s", (aadhaar,))
        row = cursor.fetchone()
        return _to_user(row) if row else None


def find_by_pan(pan: str):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Users WHERE PANNumber = %s", (pan,))
        row = cursor.fetchone()
        return _to_user(row) if row else None


def find_all_paged(page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Users ORDER BY UserId LIMIT %s OFFSET %s",
            (page_size, offset),
        )
        return [_to_user(r) for r in cursor.fetchall()]


def count_all() -> int:
    with get_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM Users")
        return cursor.fetchone()["cnt"]


def create(user: User) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO Users
               (RoleId, FirstName, LastName, Email, PhoneNumber, PasswordHash,
                Gender, DateOfBirth, AadhaarNumber, PANNumber, AddressLine1,
                AddressLine2, City, State, Pincode, IsActive)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (
                user.role_id, user.first_name, user.last_name, user.email,
                user.phone_number, user.password_hash, user.gender, user.date_of_birth,
                user.aadhaar_number, user.pan_number, user.address_line1,
                user.address_line2, user.city, user.state, user.pincode, int(user.is_active),
            ),
        )
        return cursor.lastrowid


def update_profile(user_id: int, first_name: str, last_name, phone_number: str,
                   address_line1: str, address_line2, city: str, state: str, pincode: str):
    with get_cursor() as cursor:
        cursor.execute(
            """UPDATE Users
               SET FirstName=%s, LastName=%s, PhoneNumber=%s,
                   AddressLine1=%s, AddressLine2=%s, City=%s, State=%s, Pincode=%s
               WHERE UserId=%s""",
            (first_name, last_name, phone_number, address_line1, address_line2,
             city, state, pincode, user_id),
        )


def update_password(user_id: int, password_hash: str):
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE Users SET PasswordHash=%s WHERE UserId=%s",
            (password_hash, user_id),
        )


def set_active(user_id: int, is_active: bool):
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE Users SET IsActive=%s WHERE UserId=%s",
            (int(is_active), user_id),
        )


def find_all_by_role_paged(role_id: int, page: int, page_size: int):
    offset = (page - 1) * page_size
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM Users WHERE RoleId = %s ORDER BY UserId LIMIT %s OFFSET %s",
            (role_id, page_size, offset),
        )
        return [_to_user(r) for r in cursor.fetchall()]


def count_all_by_role(role_id: int) -> int:
    with get_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM Users WHERE RoleId = %s", (role_id,))
        return cursor.fetchone()["cnt"]
