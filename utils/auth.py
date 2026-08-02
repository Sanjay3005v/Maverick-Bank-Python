import os
import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt

import config
from utils.exceptions import AuthenticationException, AuthorizationException

class BaseAuthenticator:
    """Base class demonstrating encapsulation and potential abstraction."""
    pass

class PasswordHasher(BaseAuthenticator):
    """Handles password hashing and verification."""
    @staticmethod
    def hash_password(password: str) -> str:
        salt = os.urandom(16)
        key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000)
        return salt.hex() + ":" + key.hex()

    @staticmethod
    def verify_password(password: str, stored_hash: str) -> bool:
        try:
            salt_hex, key_hex = stored_hash.split(":")
            salt = bytes.fromhex(salt_hex)
            stored_key = bytes.fromhex(key_hex)
            new_key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000)
            return hmac.compare_digest(new_key, stored_key)
        except Exception:
            return False

class TokenManager(BaseAuthenticator):
    """Manages JWT tokens creation and decoding."""
    def __init__(self, secret: Optional[str] = None, expiry_minutes: Optional[int] = None):
        self._secret = secret
        self._expiry_minutes = expiry_minutes

    @property
    def secret(self) -> str:
        return self._secret if self._secret is not None else config.JWT_SECRET

    @property
    def expiry_minutes(self) -> int:
        return self._expiry_minutes if self._expiry_minutes is not None else config.JWT_EXPIRY_MINUTES

    def issue_token(self, user_id: int, email: str, role: str) -> str:
        expiry = datetime.now(timezone.utc) + timedelta(minutes=self.expiry_minutes)
        payload = {
            "user_id": user_id,
            "email": email,
            "role": role,
            "exp": expiry,
        }
        return jwt.encode(payload, self.secret, algorithm="HS256")

    def decode_token(self, token: str) -> dict:
        try:
            return jwt.decode(token, self.secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            raise AuthenticationException("Access Denied — Token Expired. Please log in again.")
        except jwt.InvalidTokenError:
            raise AuthenticationException("Access Denied — Invalid Token. Please log in again.")

class SecurityGuard(BaseAuthenticator):
    """Enforces authorization checks."""
    def __init__(self, token_manager: TokenManager):
        self._token_manager = token_manager

    def require_roles(self, token: str, allowed_roles: list) -> dict:
        payload = self._token_manager.decode_token(token)
        if payload["role"] not in allowed_roles:
            raise AuthorizationException("Access denied. You do not have permission for this action.")
        return payload

# Module-level instances and functions for backwards compatibility and mock-ability
_token_manager = TokenManager()
_security_guard = SecurityGuard(_token_manager)

def hash_password(password: str) -> str:
    return PasswordHasher.hash_password(password)

def verify_password(password: str, stored_hash: str) -> bool:
    return PasswordHasher.verify_password(password, stored_hash)

def issue_token(user_id: int, email: str, role: str) -> str:
    return _token_manager.issue_token(user_id, email, role)

def decode_token(token: str) -> dict:
    return _token_manager.decode_token(token)

def require_roles(token: str, allowed_roles: list) -> dict:
    # Use global decode_token function to allow unit tests to mock decode_token properly
    payload = decode_token(token)
    if payload["role"] not in allowed_roles:
        raise AuthorizationException("Access denied. You do not have permission for this action.")
    return payload
