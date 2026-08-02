from decimal import Decimal

import repositories.loan_type_repository as lt_repo
import services.audit_log_service as audit_log_service

from models.loan_type import LoanType
from utils.auth import require_roles
from utils.exceptions import NotFoundException, ConflictException, ValidationException


def _validate_ranges(min_amount: Decimal, max_amount: Decimal,
                     min_tenure: int, max_tenure: int):
    if min_amount >= max_amount:
        raise ValidationException("MinimumAmount must be less than MaximumAmount.")
    if min_tenure >= max_tenure:
        raise ValidationException("MinimumTenureMonths must be less than MaximumTenureMonths.")


def create_loan_type(loan_name: str, interest_rate: Decimal, min_amount: Decimal,
                     max_amount: Decimal, min_tenure: int, max_tenure: int, token: str):
    payload = require_roles(token, ["Admin"])
    _validate_ranges(min_amount, max_amount, min_tenure, max_tenure)
    if lt_repo.find_by_name(loan_name):
        raise ConflictException(f"Loan type '{loan_name}' already exists.")
    lt = LoanType(
        loan_type_id=0,
        loan_name=loan_name,
        interest_rate=interest_rate,
        minimum_amount=min_amount,
        maximum_amount=max_amount,
        minimum_tenure_months=min_tenure,
        maximum_tenure_months=max_tenure,
    )
    new_id = lt_repo.create(lt)
    audit_log_service.log(payload["user_id"], "LoanTypeCreated", "LoanType", new_id)
    return new_id


def update_loan_type(loan_type_id: int, loan_name: str, interest_rate: Decimal,
                     min_amount: Decimal, max_amount: Decimal,
                     min_tenure: int, max_tenure: int, token: str):
    payload = require_roles(token, ["Admin"])
    existing = lt_repo.find_by_id(loan_type_id)
    if not existing:
        raise NotFoundException(f"Loan type {loan_type_id} not found.")
    _validate_ranges(min_amount, max_amount, min_tenure, max_tenure)
    conflict = lt_repo.find_by_name(loan_name)
    if conflict and conflict.loan_type_id != loan_type_id:
        raise ConflictException(f"Loan type name '{loan_name}' is already used.")
    updated = LoanType(
        loan_type_id=loan_type_id,
        loan_name=loan_name,
        interest_rate=interest_rate,
        minimum_amount=min_amount,
        maximum_amount=max_amount,
        minimum_tenure_months=min_tenure,
        maximum_tenure_months=max_tenure,
    )
    lt_repo.update(updated)
    audit_log_service.log(payload["user_id"], "LoanTypeUpdated", "LoanType", loan_type_id)


def delete_loan_type(loan_type_id: int, token: str):
    payload = require_roles(token, ["Admin"])
    if not lt_repo.find_by_id(loan_type_id):
        raise NotFoundException(f"Loan type {loan_type_id} not found.")
    lt_repo.delete(loan_type_id)
    audit_log_service.log(payload["user_id"], "LoanTypeDeleted", "LoanType", loan_type_id)


def get_loan_type(loan_type_id: int):
    lt = lt_repo.find_by_id(loan_type_id)
    if not lt:
        raise NotFoundException(f"Loan type {loan_type_id} not found.")
    return lt


def list_loan_types_paged(page: int, page_size: int):
    lts = lt_repo.find_all_paged(page, page_size)
    total = lt_repo.count_all()
    return lts, total
