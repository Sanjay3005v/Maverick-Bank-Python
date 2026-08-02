from db.connection import get_cursor
from models.password_reset_otp import PasswordResetOtp


def _to_otp(row: dict) -> PasswordResetOtp:
    return PasswordResetOtp(
        id=row["Id"],
        user_id=row["UserId"],
        otp=row["Otp"],
        expiry_date=row["ExpiryDate"],
        is_used=bool(row["IsUsed"]),
        created_at=row["CreatedAt"],
    )


def create(otp: PasswordResetOtp) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """INSERT INTO PasswordResetOtps
               (UserId, Otp, ExpiryDate, IsUsed, CreatedAt)
               VALUES (%s,%s,%s,%s,%s)""",
            (otp.user_id, otp.otp, otp.expiry_date, int(otp.is_used), otp.created_at),
        )
        return cursor.lastrowid


def find_latest_unused(user_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            """SELECT * FROM PasswordResetOtps
               WHERE UserId = %s AND IsUsed = 0
               ORDER BY CreatedAt DESC
               LIMIT 1""",
            (user_id,),
        )
        row = cursor.fetchone()
        return _to_otp(row) if row else None


def mark_used(otp_id: int):
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE PasswordResetOtps SET IsUsed = 1 WHERE Id = %s",
            (otp_id,),
        )
