import time
import pytest
import jwt
from utils.auth import hash_password, verify_password, issue_token, decode_token, require_roles
from utils.exceptions import AuthenticationException, AuthorizationException


def test_password_hashing():
    pwd = "MySecretPassword123"
    h = hash_password(pwd)
    assert ":" in h
    assert verify_password(pwd, h) is True
    assert verify_password("WrongPassword", h) is False
    assert verify_password("", h) is False


def test_jwt_flow():
    token = issue_token(42, "test@maverick.com", "Customer")
    payload = decode_token(token)
    assert payload["user_id"] == 42
    assert payload["email"] == "test@maverick.com"
    assert payload["role"] == "Customer"


def test_jwt_invalid_token():
    with pytest.raises(AuthenticationException) as excinfo:
        decode_token("this.is.aninvalidtoken")
    assert "Invalid Token" in str(excinfo.value)


def test_jwt_expired_token(monkeypatch):
    import config
    monkeypatch.setattr(config, "JWT_EXPIRY_MINUTES", -5)
    token = issue_token(42, "test@maverick.com", "Customer")
    with pytest.raises(AuthenticationException) as excinfo:
        decode_token(token)
    assert "Token Expired" in str(excinfo.value)


def test_require_roles_success():
    token = issue_token(42, "test@maverick.com", "Employee")
    payload = require_roles(token, ["Admin", "Employee"])
    assert payload["role"] == "Employee"


def test_require_roles_failure():
    token = issue_token(42, "test@maverick.com", "Customer")
    with pytest.raises(AuthorizationException):
        require_roles(token, ["Admin", "Employee"])
