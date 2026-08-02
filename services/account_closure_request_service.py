from datetime import datetime
from decimal import Decimal

import repositories.account_closure_request_repository as acr_repo
import repositories.account_repository as account_repo
import services.audit_log_service as audit_log_service

from models.account_closure_request import AccountClosureRequest
from utils.auth import require_roles
from utils.exceptions import (
    NotFoundException, ValidationException, AuthorizationException, ConflictException
)


def create_request(account_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    account = account_repo.find_by_id(account_id)
    if not account:
        raise NotFoundException(f"Account {account_id} not found.")
    if payload["role"] == "Customer" and account.user_id != payload["user_id"]:
        raise AuthorizationException("Access denied.")
    if account.status == "Closed":
        raise ValidationException("Account is already closed.")
    if account.balance != Decimal("0"):
        raise ValidationException("Account balance must be zero before requesting closure.")
    if acr_repo.find_pending_by_account(account_id):
        raise ConflictException("A pending closure request already exists for this account.")
    req = AccountClosureRequest(
        request_id=0,
        account_id=account_id,
        requested_by=payload["user_id"],
        request_date=datetime.now(),
        status="Pending",
        reviewed_by=None,
        reviewed_date=None,
        remarks=None,
    )
    new_id = acr_repo.create(req)
    audit_log_service.log(
        payload["user_id"], "AccountClosureRequested", "AccountClosureRequest", new_id,
        None, f'{{"account_id":{account_id}}}',
    )
    return new_id


def list_pending_paged(page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee"])
    reqs = acr_repo.find_pending_paged(page, page_size)
    total = acr_repo.count_pending()
    return reqs, total


def approve_request(request_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    req = acr_repo.find_by_id(request_id)
    if not req:
        raise NotFoundException(f"Closure request {request_id} not found.")
    if req.status != "Pending":
        raise ValidationException("Only Pending requests can be approved.")
    account_repo.close_account(req.account_id, datetime.now())
    acr_repo.update_status(request_id, "Approved", payload["user_id"], datetime.now(), None)
    audit_log_service.log(
        payload["user_id"], "AccountClosureApproved", "AccountClosureRequest", request_id,
        '{"status":"Pending"}', '{"status":"Approved"}',
    )


def create_request_by_account_number(account_number: str, token: str):
    account = account_repo.find_by_account_number(account_number)
    if not account:
        raise NotFoundException(f"Account '{account_number}' not found.")
    return create_request(account.account_id, token)


def approve_request_by_account_number(account_number: str, token: str):
    account = account_repo.find_by_account_number(account_number)
    if not account:
        raise NotFoundException(f"Account '{account_number}' not found.")
    req = acr_repo.find_pending_by_account(account.account_id)
    if not req:
        raise NotFoundException(f"No pending closure request found for account '{account_number}'.")
    return approve_request(req.request_id, token)

