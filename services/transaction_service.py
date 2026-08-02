import uuid
from datetime import datetime
from decimal import Decimal

import repositories.account_repository as account_repo
import repositories.transaction_repository as txn_repo
import repositories.transaction_type_repository as txn_type_repo
import services.audit_log_service as audit_log_service

from db.connection import get_transaction
from models.transaction import Transaction
from utils.auth import require_roles
from utils.exceptions import (
    NotFoundException, ValidationException, AuthorizationException, InsufficientBalanceException
)


def _generate_reference() -> str:
    return "TXN" + uuid.uuid4().hex[:12].upper()


def _assert_account_active(account, account_id: int):
    if not account:
        raise NotFoundException(f"Account {account_id} not found.")
    if account.status != "Active":
        raise ValidationException(f"Account {account_id} is not active.")


def _assert_owns_or_staff(payload: dict, account_user_id: int):
    if payload["role"] == "Customer" and account_user_id != payload["user_id"]:
        raise AuthorizationException("Access denied.")


def deposit(account_id: int, amount: Decimal, description, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    account = account_repo.find_by_id(account_id)
    _assert_account_active(account, account_id)
    _assert_owns_or_staff(payload, account.user_id)
    if amount <= Decimal("0"):
        raise ValidationException("Amount must be greater than zero.")
    reference = _generate_reference()
    new_balance = account.balance + amount
    with get_transaction() as conn:
        account_repo.update_balance_tx(conn, account_id, new_balance)
        txn_type = txn_type_repo.find_by_name_tx(conn, "Deposit")
        txn = Transaction(
            transaction_id=0,
            transaction_type_id=txn_type.transaction_type_id,
            from_account_id=None,
            to_account_id=account_id,
            amount=amount,
            transaction_reference=reference,
            description=description,
            transaction_status="Completed",
            transaction_date=datetime.now(),
        )
        txn_id = txn_repo.create_tx(conn, txn)
    audit_log_service.log(
        payload["user_id"], "Deposit", "Transaction", txn_id,
        None, f'{{"account_id":{account_id},"amount":{amount}}}',
    )
    return txn_repo.find_by_id(txn_id)


def withdraw(account_id: int, amount: Decimal, description, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    account = account_repo.find_by_id(account_id)
    _assert_account_active(account, account_id)
    _assert_owns_or_staff(payload, account.user_id)
    if amount <= Decimal("0"):
        raise ValidationException("Amount must be greater than zero.")
    if account.balance < amount:
        raise InsufficientBalanceException("Insufficient balance.")
    reference = _generate_reference()
    new_balance = account.balance - amount
    with get_transaction() as conn:
        account_repo.update_balance_tx(conn, account_id, new_balance)
        txn_type = txn_type_repo.find_by_name_tx(conn, "Withdrawal")
        txn = Transaction(
            transaction_id=0,
            transaction_type_id=txn_type.transaction_type_id,
            from_account_id=account_id,
            to_account_id=None,
            amount=amount,
            transaction_reference=reference,
            description=description,
            transaction_status="Completed",
            transaction_date=datetime.now(),
        )
        txn_id = txn_repo.create_tx(conn, txn)
    audit_log_service.log(
        payload["user_id"], "Withdrawal", "Transaction", txn_id,
        None, f'{{"account_id":{account_id},"amount":{amount}}}',
    )
    return txn_repo.find_by_id(txn_id)


def transfer(from_account_id: int, to_account_id: int, amount: Decimal, description, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if from_account_id == to_account_id:
        raise ValidationException("Source and destination accounts must be different.")
    from_account = account_repo.find_by_id(from_account_id)
    to_account = account_repo.find_by_id(to_account_id)
    _assert_account_active(from_account, from_account_id)
    _assert_account_active(to_account, to_account_id)
    _assert_owns_or_staff(payload, from_account.user_id)
    if amount <= Decimal("0"):
        raise ValidationException("Amount must be greater than zero.")
    if from_account.balance < amount:
        raise InsufficientBalanceException("Insufficient balance.")
    reference = _generate_reference()
    new_from_balance = from_account.balance - amount
    new_to_balance = to_account.balance + amount
    with get_transaction() as conn:
        account_repo.update_balance_tx(conn, from_account_id, new_from_balance)
        account_repo.update_balance_tx(conn, to_account_id, new_to_balance)
        txn_type = txn_type_repo.find_by_name_tx(conn, "Transfer")
        txn = Transaction(
            transaction_id=0,
            transaction_type_id=txn_type.transaction_type_id,
            from_account_id=from_account_id,
            to_account_id=to_account_id,
            amount=amount,
            transaction_reference=reference,
            description=description,
            transaction_status="Completed",
            transaction_date=datetime.now(),
        )
        txn_id = txn_repo.create_tx(conn, txn)
    audit_log_service.log(
        payload["user_id"], "Transfer", "Transaction", txn_id,
        None, f'{{"from":{from_account_id},"to":{to_account_id},"amount":{amount}}}',
    )
    return txn_repo.find_by_id(txn_id)


def get_transactions(account_id: int, filter_mode: str, token: str,
                     from_date=None, to_date=None, page: int = 1, page_size: int = 10):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    account = account_repo.find_by_id(account_id)
    if not account:
        raise NotFoundException(f"Account {account_id} not found.")
    _assert_owns_or_staff(payload, account.user_id)
    if filter_mode == "last10":
        txns = txn_repo.find_last10_by_account(account_id)
        return txns, len(txns)
    elif filter_mode == "daterange":
        if not from_date or not to_date:
            raise ValidationException("Date range filter requires from_date and to_date.")
        txns = txn_repo.find_by_account_date_range(account_id, from_date, to_date)
        return txns, len(txns)
    elif filter_mode == "lastmonth":
        txns = txn_repo.find_last_month_by_account(account_id)
        return txns, len(txns)
    else:
        txns = txn_repo.find_by_account_paged(account_id, page, page_size)
        total = txn_repo.count_by_account(account_id)
        return txns, total


def get_summary(account_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    account = account_repo.find_by_id(account_id)
    if not account:
        raise NotFoundException(f"Account {account_id} not found.")
    _assert_owns_or_staff(payload, account.user_id)
    return txn_repo.get_summary(account_id)
