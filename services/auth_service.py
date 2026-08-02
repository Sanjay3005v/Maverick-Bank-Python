import random
import string
from datetime import datetime, timedelta

import repositories.user_repository as user_repo
import repositories.role_repository as role_repo
import repositories.password_reset_otp_repository as otp_repo
import services.audit_log_service as audit_log_service

from models.user import User
from models.password_reset_otp import PasswordResetOtp
from utils.auth import hash_password, verify_password, issue_token, require_roles
from utils.validators import (
    validate_email, validate_phone, validate_aadhaar, validate_pan, validate_age
)
from utils.exceptions import (
    AuthenticationException, ValidationException, ConflictException, NotFoundException
)


def _validate_registration_fields(email, phone, aadhaar, pan, dob):
    if not validate_email(email):
        raise ValidationException("Invalid email format.")
    if not validate_phone(phone):
        raise ValidationException("Phone number must be exactly 10 digits.")
    if not validate_aadhaar(aadhaar):
        raise ValidationException("Aadhaar number must be exactly 12 digits.")
    if not validate_pan(pan):
        raise ValidationException("PAN must match format: AAAAA9999A.")
    if not validate_age(dob):
        raise ValidationException("User must be at least 18 years old.")
    if user_repo.find_by_email(email):
        raise ConflictException("Email is already registered.")
    if user_repo.find_by_phone(phone):
        raise ConflictException("Phone number is already registered.")
    if user_repo.find_by_aadhaar(aadhaar):
        raise ConflictException("Aadhaar number is already registered.")
    if user_repo.find_by_pan(pan):
        raise ConflictException("PAN number is already registered.")


def register_customer(first_name, last_name, email, phone, password, gender,
                      dob, aadhaar, pan, address1, address2, city, state, pincode):
    _validate_registration_fields(email, phone, aadhaar, pan, dob)
    role = role_repo.find_by_name("Customer")
    user = User(
        user_id=0,
        role_id=role.role_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone_number=phone,
        password_hash=hash_password(password),
        gender=gender,
        date_of_birth=dob,
        aadhaar_number=aadhaar,
        pan_number=pan,
        address_line1=address1,
        address_line2=address2,
        city=city,
        state=state,
        pincode=pincode,
        is_active=False,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    new_id = user_repo.create(user)
    audit_log_service.log(new_id, "CustomerRegistered", "User", new_id,
                          None, f'{{"email":"{email}"}}')
    return new_id


def register_employee(first_name, last_name, email, phone, password, gender,
                      dob, aadhaar, pan, address1, address2, city, state, pincode, token):
    payload = require_roles(token, ["Admin"])
    _validate_registration_fields(email, phone, aadhaar, pan, dob)
    role = role_repo.find_by_name("Employee")
    user = User(
        user_id=0,
        role_id=role.role_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone_number=phone,
        password_hash=hash_password(password),
        gender=gender,
        date_of_birth=dob,
        aadhaar_number=aadhaar,
        pan_number=pan,
        address_line1=address1,
        address_line2=address2,
        city=city,
        state=state,
        pincode=pincode,
        is_active=True,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    new_id = user_repo.create(user)
    audit_log_service.log(payload["user_id"], "EmployeeRegistered", "User", new_id,
                          None, f'{{"email":"{email}","created_by":{payload["user_id"]}}}')
    return new_id


def login(email: str, password: str) -> str:
    user = user_repo.find_by_email(email)
    if not user or not verify_password(password, user.password_hash):
        raise AuthenticationException("Invalid email or password.")
    if not user.is_active:
        raise AuthenticationException("Invalid email or password.")
    role = role_repo.find_by_id(user.role_id)
    token = issue_token(user.user_id, user.email, role.role_name)
    audit_log_service.log(user.user_id, "Login", "User", user.user_id)
    return token


def forgot_password(email: str):
    user = user_repo.find_by_email(email)
    if not user:
        return
    otp_value = "".join(random.choices(string.digits, k=6))
    expiry = datetime.now() + timedelta(minutes=10)
    otp = PasswordResetOtp(
        id=0,
        user_id=user.user_id,
        otp=otp_value,
        expiry_date=expiry,
        is_used=False,
        created_at=datetime.now(),
    )
    otp_repo.create(otp)
    print(f"\n  [SIMULATED EMAIL] OTP for {email}: {otp_value}  (valid 10 minutes)\n")


def reset_password(email: str, otp_value: str, new_password: str):
    user = user_repo.find_by_email(email)
    if not user:
        raise ValidationException("Invalid request.")
    otp = otp_repo.find_latest_unused(user.user_id)
    if not otp:
        raise ValidationException("No valid OTP found. Please request a new one.")
    if otp.otp != otp_value:
        raise ValidationException("Invalid OTP.")
    if datetime.now() > otp.expiry_date:
        raise ValidationException("OTP has expired. Please request a new one.")
    user_repo.update_password(user.user_id, hash_password(new_password))
    otp_repo.mark_used(otp.id)
    audit_log_service.log(user.user_id, "PasswordReset", "User", user.user_id)
