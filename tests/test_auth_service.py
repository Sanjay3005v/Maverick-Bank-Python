import pytest
from datetime import datetime, date, timedelta
from unittest.mock import patch, MagicMock
from services import auth_service
from utils.exceptions import ValidationException, ConflictException, AuthenticationException
from models.user import User
from models.role import Role
from models.password_reset_otp import PasswordResetOtp


@patch("repositories.user_repository.find_by_email")
@patch("repositories.role_repository.find_by_name")
@patch("repositories.user_repository.create")
@patch("services.audit_log_service.log")
def test_register_customer_success(mock_audit, mock_create, mock_find_role, mock_find_email):
    mock_find_email.return_value = None
    mock_find_role.return_value = Role(role_id=3, role_name="Customer")
    mock_create.return_value = 101

    dob = date.today() - timedelta(days=20 * 365)
    user_id = auth_service.register_customer(
        first_name="Alice",
        last_name="Smith",
        email="alice@example.com",
        phone="9876543210",
        password="Password@123",
        gender="Female",
        dob=dob,
        aadhaar="123456789012",
        pan="ABCDE1234F",
        address1="123 Main St",
        address2=None,
        city="Mumbai",
        state="Maharashtra",
        pincode="400001"
    )

    assert user_id == 101
    mock_create.assert_called_once()
    mock_audit.assert_called_once()


@patch("repositories.user_repository.find_by_email")
def test_register_customer_underage(mock_find_email):
    dob = date.today() - timedelta(days=16 * 365)
    with pytest.raises(ValidationException) as excinfo:
        auth_service.register_customer(
            first_name="Alice",
            last_name="Smith",
            email="alice@example.com",
            phone="9876543210",
            password="Password@123",
            gender="Female",
            dob=dob,
            aadhaar="123456789012",
            pan="ABCDE1234F",
            address1="123 Main St",
            address2=None,
            city="Mumbai",
            state="Maharashtra",
            pincode="400001"
        )
    assert "at least 18 years old" in str(excinfo.value)


@patch("repositories.user_repository.find_by_email")
def test_register_customer_duplicate_email(mock_find_email):
    mock_find_email.return_value = MagicMock()
    dob = date.today() - timedelta(days=20 * 365)
    with pytest.raises(ConflictException) as excinfo:
        auth_service.register_customer(
            first_name="Alice",
            last_name="Smith",
            email="alice@example.com",
            phone="9876543210",
            password="Password@123",
            gender="Female",
            dob=dob,
            aadhaar="123456789012",
            pan="ABCDE1234F",
            address1="123 Main St",
            address2=None,
            city="Mumbai",
            state="Maharashtra",
            pincode="400001"
        )
    assert "Email is already registered" in str(excinfo.value)


@patch("repositories.user_repository.find_by_email")
@patch("repositories.role_repository.find_by_id")
@patch("services.auth_service.verify_password")
@patch("services.auth_service.issue_token")
@patch("services.audit_log_service.log")
def test_login_success(mock_audit, mock_token, mock_verify, mock_role, mock_find_user):
    mock_user = MagicMock()
    mock_user.user_id = 42
    mock_user.email = "alice@example.com"
    mock_user.is_active = True
    mock_user.role_id = 3
    mock_find_user.return_value = mock_user

    mock_verify.return_value = True
    mock_role.return_value = Role(role_id=3, role_name="Customer")
    mock_token.return_value = "fake.jwt.token"

    token = auth_service.login("alice@example.com", "Password@123")
    assert token == "fake.jwt.token"
    mock_audit.assert_called_once()


@patch("repositories.user_repository.find_by_email")
def test_login_invalid_credentials(mock_find_user):
    mock_find_user.return_value = None
    with pytest.raises(AuthenticationException) as excinfo:
        auth_service.login("unknown@example.com", "anypwd")
    assert "Invalid email or password" in str(excinfo.value)


@patch("repositories.user_repository.find_by_email")
@patch("services.auth_service.verify_password")
def test_login_inactive_user(mock_verify, mock_find_user):
    mock_user = MagicMock()
    mock_user.is_active = False
    mock_find_user.return_value = mock_user
    mock_verify.return_value = True
    with pytest.raises(AuthenticationException) as excinfo:
        auth_service.login("inactive@example.com", "anypwd")
    assert "Invalid email or password" in str(excinfo.value)

