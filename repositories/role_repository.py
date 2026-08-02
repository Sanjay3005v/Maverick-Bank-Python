from db.connection import get_cursor
from models.role import Role


def _to_role(row: dict) -> Role:
    return Role(role_id=row["RoleId"], role_name=row["RoleName"])


def find_by_name(role_name: str):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Roles WHERE RoleName = %s", (role_name,))
        row = cursor.fetchone()
        return _to_role(row) if row else None


def find_by_id(role_id: int):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Roles WHERE RoleId = %s", (role_id,))
        row = cursor.fetchone()
        return _to_role(row) if row else None


def find_all():
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM Roles ORDER BY RoleId")
        return [_to_role(r) for r in cursor.fetchall()]
