from datetime import datetime
from decimal import Decimal

import repositories.account_opening_request_repository as aor_repo
import repositories.user_repository as user_repo
import repositories.branch_repository as branch_repo
import repositories.account_type_repository as at_repo
import services.account_service as account_service
import services.audit_log_service as audit_log_service

from models.account_opening_request import AccountOpeningRequest
from utils.auth import require_roles
from utils.exceptions import (
    NotFoundException, ValidationException, AuthorizationException, ConflictException
)


def create_request(user_id: int, branch_id: int, account_type_id: int,
                   initial_deposit: Decimal, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if payload["role"] == "Customer" and payload["user_id"] != user_id:
        raise AuthorizationException("Access denied.")
    if not user_repo.find_by_id(user_id):
        raise NotFoundException(f"User {user_id} not found.")
    if not branch_repo.find_by_id(branch_id):
        raise NotFoundException(f"Branch {branch_id} not found.")
    if not at_repo.find_by_id(account_type_id):
        raise NotFoundException(f"Account type {account_type_id} not found.")
    if initial_deposit < Decimal("0"):
        raise ValidationException("Initial deposit cannot be negative.")
    if aor_repo.find_duplicate_pending(user_id, branch_id, account_type_id):
        raise ConflictException(
            "A pending opening request for the same branch and account type already exists."
        )
    req = AccountOpeningRequest(
        request_id=0,
        user_id=user_id,
        branch_id=branch_id,
        account_type_id=account_type_id,
        initial_deposit=initial_deposit,
        request_date=datetime.now(),
        status="Pending",
        reviewed_by=None,
        reviewed_date=None,
        remarks=None,
        created_account_id=None,
    )
    new_id = aor_repo.create(req)
    audit_log_service.log(
        payload["user_id"], "AccountOpeningRequested", "AccountOpeningRequest", new_id
    )
    return new_id


def list_pending_paged(page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee"])
    reqs = aor_repo.find_pending_paged(page, page_size)
    total = aor_repo.count_pending()
    return reqs, total


def list_by_user_paged(user_id: int, page: int, page_size: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if payload["role"] == "Customer" and payload["user_id"] != user_id:
        raise AuthorizationException("Access denied.")
    reqs = aor_repo.find_by_user_id_paged(user_id, page, page_size)
    total = aor_repo.count_by_user_id(user_id)
    return reqs, total


def approve_request(request_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    req = aor_repo.find_by_id(request_id)
    if not req:
        raise NotFoundException(f"Opening request {request_id} not found.")
    if req.status != "Pending":
        raise ValidationException("Only Pending requests can be approved.")
    account = account_service.create_account(
        req.user_id, req.branch_id, req.account_type_id, req.initial_deposit, token
    )
    aor_repo.update_status(
        request_id, "Approved", payload["user_id"],
        datetime.now(), None, account.account_id,
    )
    audit_log_service.log(
        payload["user_id"], "AccountOpeningApproved", "AccountOpeningRequest", request_id,
        '{"status":"Pending"}',
        f'{{"status":"Approved","account_id":{account.account_id}}}',
    )
    return account


def reject_request(request_id: int, remarks: str, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    req = aor_repo.find_by_id(request_id)
    if not req:
        raise NotFoundException(f"Opening request {request_id} not found.")
    if req.status != "Pending":
        raise ValidationException("Only Pending requests can be rejected.")
    aor_repo.update_status(
        request_id, "Rejected", payload["user_id"], datetime.now(), remarks, None
    )
    audit_log_service.log(
        payload["user_id"], "AccountOpeningRejected", "AccountOpeningRequest", request_id
    )


def approve_request_by_user_id(user_id: int, token: str):
    req = aor_repo.find_pending_by_user_id(user_id)
    if not req:
        raise NotFoundException(f"No pending account opening request found for user ID {user_id}.")
    return approve_request(req.request_id, token)


def reject_request_by_user_id(user_id: int, remarks: str, token: str):
    req = aor_repo.find_pending_by_user_id(user_id)
    if not req:
        raise NotFoundException(f"No pending account opening request found for user ID {user_id}.")
    return reject_request(req.request_id, remarks, token)

