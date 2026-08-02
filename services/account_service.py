import random
import string
from datetime import datetime
from decimal import Decimal

import repositories.account_repository as account_repo
import repositories.user_repository as user_repo
import repositories.branch_repository as branch_repo
import repositories.account_type_repository as at_repo
import services.audit_log_service as audit_log_service

from models.account import Account
from utils.auth import require_roles
from utils.exceptions import (
    NotFoundException, ValidationException, AuthorizationException, ConflictException
)


def _generate_account_number() -> str:
    while True:
        number = "".join(random.choices(string.digits, k=12))
        if not account_repo.find_by_account_number(number):
            return number


def create_account(user_id: int, branch_id: int, account_type_id: int,
                   initial_deposit: Decimal, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    if not user_repo.find_by_id(user_id):
        raise NotFoundException(f"User {user_id} not found.")
    if not branch_repo.find_by_id(branch_id):
        raise NotFoundException(f"Branch {branch_id} not found.")
    if not at_repo.find_by_id(account_type_id):
        raise NotFoundException(f"Account type {account_type_id} not found.")
    if initial_deposit < Decimal("0"):
        raise ValidationException("Initial deposit cannot be negative.")
    account = Account(
        account_id=0,
        user_id=user_id,
        branch_id=branch_id,
        account_type_id=account_type_id,
        account_number=_generate_account_number(),
        balance=initial_deposit,
        status="Active",
        opened_date=datetime.now(),
        closed_date=None,
    )
    new_id = account_repo.create(account)
    audit_log_service.log(
        payload["user_id"], "AccountCreated", "Account", new_id,
        None, f'{{"user_id":{user_id},"balance":{initial_deposit}}}',
    )
    return account_repo.find_by_id(new_id)


def get_account(account_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    detail = account_repo.find_detail_by_id(account_id)
    if not detail:
        raise NotFoundException(f"Account {account_id} not found.")
    if payload["role"] == "Customer" and detail["UserId"] != payload["user_id"]:
        raise AuthorizationException("Access denied.")
    return detail


def list_all_paged(page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee"])
    accounts = account_repo.find_all_paged(page, page_size)
    total = account_repo.count_all()
    return accounts, total


def list_by_user_paged(target_user_id: int, page: int, page_size: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if payload["role"] == "Customer" and payload["user_id"] != target_user_id:
        raise AuthorizationException("Access denied.")
    accounts = account_repo.find_by_user_id_paged(target_user_id, page, page_size)
    total = account_repo.count_by_user_id(target_user_id)
    return accounts, total


def update_account_status(account_id: int, new_status: str, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    account = account_repo.find_by_id(account_id)
    if not account:
        raise NotFoundException(f"Account {account_id} not found.")
    old_status = account.status
    account_repo.update_status(account_id, new_status)
    audit_log_service.log(
        payload["user_id"], "AccountStatusUpdated", "Account", account_id,
        f'{{"status":"{old_status}"}}', f'{{"status":"{new_status}"}}',
    )


def close_account(account_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    account = account_repo.find_by_id(account_id)
    if not account:
        raise NotFoundException(f"Account {account_id} not found.")
    if account.status == "Closed":
        raise ValidationException("Account is already closed.")
    account_repo.close_account(account_id, datetime.now())
    audit_log_service.log(
        payload["user_id"], "AccountClosed", "Account", account_id,
        f'{{"status":"{account.status}"}}', '{"status":"Closed"}',
    )


def get_account_by_number(account_number: str, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    account = account_repo.find_by_account_number(account_number)
    if not account:
        raise NotFoundException(f"Account '{account_number}' not found.")
    detail = account_repo.find_detail_by_id(account.account_id)
    if payload["role"] == "Customer" and detail["UserId"] != payload["user_id"]:
        raise AuthorizationException("Access denied.")
    return detail


def update_account_status_by_number(account_number: str, new_status: str, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    account = account_repo.find_by_account_number(account_number)
    if not account:
        raise NotFoundException(f"Account '{account_number}' not found.")
    old_status = account.status
    account_repo.update_status(account.account_id, new_status)
    audit_log_service.log(
        payload["user_id"], "AccountStatusUpdated", "Account", account.account_id,
        f'{{"status":"{old_status}"}}', f'{{"status":"{new_status}"}}',
    )


def close_account_by_number(account_number: str, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    account = account_repo.find_by_account_number(account_number)
    if not account:
        raise NotFoundException(f"Account '{account_number}' not found.")
    if account.status == "Closed":
        raise ValidationException("Account is already closed.")
    account_repo.close_account(account.account_id, datetime.now())
    audit_log_service.log(
        payload["user_id"], "AccountClosed", "Account", account.account_id,
        f'{{"status":"{account.status}"}}', '{"status":"Closed"}',
    )

