import repositories.user_repository as user_repo
import services.audit_log_service as audit_log_service

from utils.auth import require_roles
from utils.validators import validate_phone, compute_age
from utils.exceptions import NotFoundException, ConflictException, ValidationException


def get_user(target_user_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if payload["role"] == "Customer" and payload["user_id"] != target_user_id:
        from utils.exceptions import AuthorizationException
        raise AuthorizationException("Access denied.")
    user = user_repo.find_by_id(target_user_id)
    if not user:
        raise NotFoundException(f"User {target_user_id} not found.")
    return user, compute_age(user.date_of_birth)


def list_all_paged(page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee"])
    users = user_repo.find_all_paged(page, page_size)
    total = user_repo.count_all()
    return users, total


def update_profile(first_name: str, last_name, phone: str, address1: str,
                   address2, city: str, state: str, pincode: str, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    user_id = payload["user_id"]
    if not validate_phone(phone):
        raise ValidationException("Phone number must be exactly 10 digits.")
    existing = user_repo.find_by_phone(phone)
    if existing and existing.user_id != user_id:
        raise ConflictException("Phone number is already used by another account.")
    old_user = user_repo.find_by_id(user_id)
    user_repo.update_profile(user_id, first_name, last_name, phone,
                             address1, address2, city, state, pincode)
    audit_log_service.log(
        user_id, "ProfileUpdated", "User", user_id,
        f'{{"phone":"{old_user.phone_number}"}}',
        f'{{"phone":"{phone}"}}',
    )


def set_active(target_user_id: int, is_active: bool, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    user = user_repo.find_by_id(target_user_id)
    if not user:
        raise NotFoundException(f"User {target_user_id} not found.")
    user_repo.set_active(target_user_id, is_active)
    action = "UserActivated" if is_active else "UserDeactivated"
    audit_log_service.log(payload["user_id"], action, "User", target_user_id,
                          f'{{"is_active":{not is_active}}}', f'{{"is_active":{is_active}}}')


def list_employees_paged(page: int, page_size: int, token: str):
    require_roles(token, ["Admin"])
    import repositories.role_repository as role_repo
    role = role_repo.find_by_name("Employee")
    employees = user_repo.find_all_by_role_paged(role.role_id, page, page_size)
    total = user_repo.count_all_by_role(role.role_id)
    return employees, total


def update_employee_profile(target_employee_id: int, first_name: str, last_name, phone: str,
                            address1: str, address2, city: str, state: str, pincode: str, token: str):
    payload = require_roles(token, ["Admin"])
    if not validate_phone(phone):
        raise ValidationException("Phone number must be exactly 10 digits.")
    existing = user_repo.find_by_phone(phone)
    if existing and existing.user_id != target_employee_id:
        raise ConflictException("Phone number is already used by another account.")
    
    import repositories.role_repository as role_repo
    role = role_repo.find_by_name("Employee")
    target_user = user_repo.find_by_id(target_employee_id)
    if not target_user or target_user.role_id != role.role_id:
        raise NotFoundException(f"Employee {target_employee_id} not found.")

    user_repo.update_profile(target_employee_id, first_name, last_name, phone,
                             address1, address2, city, state, pincode)
    audit_log_service.log(
        payload["user_id"], "EmployeeProfileUpdated", "User", target_employee_id,
        f'{{"phone":"{target_user.phone_number}"}}',
        f'{{"phone":"{phone}"}}',
    )


def get_user_by_email(email: str, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    user = user_repo.find_by_email(email)
    if not user:
        raise NotFoundException(f"User with email '{email}' not found.")
    if payload["role"] == "Customer" and payload["user_id"] != user.user_id:
        from utils.exceptions import AuthorizationException
        raise AuthorizationException("Access denied.")
    return user, compute_age(user.date_of_birth)


def set_active_by_email(email: str, is_active: bool, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    user = user_repo.find_by_email(email)
    if not user:
        raise NotFoundException(f"User with email '{email}' not found.")
    user_repo.set_active(user.user_id, is_active)
    action = "UserActivated" if is_active else "UserDeactivated"
    audit_log_service.log(payload["user_id"], action, "User", user.user_id,
                           f'{{"is_active":{not is_active}}}', f'{{"is_active":{is_active}}}')


def update_employee_profile_by_email(email: str, first_name: str, last_name, phone: str,
                                    address1: str, address2, city: str, state: str, pincode: str, token: str):
    payload = require_roles(token, ["Admin"])
    if not validate_phone(phone):
        raise ValidationException("Phone number must be exactly 10 digits.")
    
    target_user = user_repo.find_by_email(email)
    if not target_user:
        raise NotFoundException(f"Employee with email '{email}' not found.")
        
    existing = user_repo.find_by_phone(phone)
    if existing and existing.user_id != target_user.user_id:
        raise ConflictException("Phone number is already used by another account.")
    
    import repositories.role_repository as role_repo
    role = role_repo.find_by_name("Employee")
    if target_user.role_id != role.role_id:
        raise NotFoundException(f"Employee with email '{email}' not found.")

    user_repo.update_profile(target_user.user_id, first_name, last_name, phone,
                             address1, address2, city, state, pincode)
    audit_log_service.log(
        payload["user_id"], "EmployeeProfileUpdated", "User", target_user.user_id,
        f'{{"phone":"{target_user.phone_number}"}}',
        f'{{"phone":"{phone}"}}',
    )

