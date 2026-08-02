from datetime import datetime, date
from decimal import Decimal

import repositories.loan_application_repository as la_repo
import repositories.loan_repository as loan_repo
import repositories.loan_repayment_repository as repayment_repo
import repositories.loan_type_repository as lt_repo
import repositories.user_repository as user_repo
import repositories.account_repository as account_repo
import services.audit_log_service as audit_log_service

from models.loan_application import LoanApplication
from models.loan import Loan
from models.loan_repayment import LoanRepayment
from utils.auth import require_roles
from utils.exceptions import (
    NotFoundException, ValidationException, AuthorizationException
)


def apply_for_loan(user_id: int, loan_type_id: int, requested_amount: Decimal,
                   tenure_months: int, purpose: str, monthly_income: Decimal, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if payload["role"] == "Customer" and payload["user_id"] != user_id:
        raise AuthorizationException("Access denied.")
    if not user_repo.find_by_id(user_id):
        raise NotFoundException(f"User {user_id} not found.")
    lt = lt_repo.find_by_id(loan_type_id)
    if not lt:
        raise NotFoundException(f"Loan type {loan_type_id} not found.")
    if requested_amount < lt.minimum_amount or requested_amount > lt.maximum_amount:
        raise ValidationException(
            f"Requested amount must be between {lt.minimum_amount} and {lt.maximum_amount}."
        )
    if tenure_months < lt.minimum_tenure_months or tenure_months > lt.maximum_tenure_months:
        raise ValidationException(
            f"Tenure must be between {lt.minimum_tenure_months} and {lt.maximum_tenure_months} months."
        )
    application = LoanApplication(
        loan_application_id=0,
        user_id=user_id,
        loan_type_id=loan_type_id,
        requested_amount=requested_amount,
        tenure_months=tenure_months,
        purpose=purpose,
        monthly_income=monthly_income,
        application_status="Pending",
        applied_date=datetime.now(),
        reviewed_by=None,
        reviewed_date=None,
        remarks=None,
    )
    new_id = la_repo.create(application)
    audit_log_service.log(
        payload["user_id"], "LoanApplicationSubmitted", "LoanApplication", new_id,
        None, f'{{"user_id":{user_id},"amount":{requested_amount}}}',
    )
    return new_id


def approve_loan(application_id: int, approved_amount: Decimal, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    application = la_repo.find_by_id(application_id)
    if not application:
        raise NotFoundException(f"Loan application {application_id} not found.")
    if application.application_status != "Pending":
        raise ValidationException("Only Pending applications can be approved.")
    lt = lt_repo.find_by_id(application.loan_type_id)
    account = account_repo.find_first_active_by_user_id(application.user_id)
    if not account:
        raise NotFoundException("No active account found for this user.")
    start = date.today()
    from dateutil.relativedelta import relativedelta
    end = start + relativedelta(months=application.tenure_months)
    emi = (approved_amount / application.tenure_months).quantize(Decimal("0.01"))
    loan = Loan(
        loan_id=0,
        loan_application_id=application_id,
        account_id=account.account_id,
        approved_amount=approved_amount,
        interest_rate=lt.interest_rate,
        tenure_months=application.tenure_months,
        emi_amount=emi,
        outstanding_amount=approved_amount,
        start_date=start,
        end_date=end,
        loan_status="Active",
    )
    loan_id = loan_repo.create(loan)
    new_balance = account.balance + approved_amount
    account_repo.update_balance(account.account_id, new_balance)
    la_repo.update_status(application_id, "Approved", payload["user_id"], datetime.now(), None)
    audit_log_service.log(
        payload["user_id"], "LoanApproved", "Loan", loan_id,
        None, f'{{"application_id":{application_id},"amount":{approved_amount}}}',
    )
    return loan_repo.find_by_id(loan_id)


def reject_loan(application_id: int, remarks: str, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    application = la_repo.find_by_id(application_id)
    if not application:
        raise NotFoundException(f"Loan application {application_id} not found.")
    if application.application_status != "Pending":
        raise ValidationException("Only Pending applications can be rejected.")
    la_repo.update_status(application_id, "Rejected", payload["user_id"], datetime.now(), remarks)
    audit_log_service.log(
        payload["user_id"], "LoanRejected", "LoanApplication", application_id,
        None, f'{{"remarks":"{remarks}"}}',
    )


def repay_loan(loan_id: int, amount: Decimal, payment_method: str, remarks, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    loan = loan_repo.find_by_id(loan_id)
    if not loan:
        raise NotFoundException(f"Loan {loan_id} not found.")
    application = la_repo.find_by_id(loan.loan_application_id)
    if payload["role"] == "Customer" and application.user_id != payload["user_id"]:
        raise AuthorizationException("Access denied.")
    if loan.loan_status == "Closed":
        raise ValidationException("This loan is already fully repaid.")
    if amount <= Decimal("0"):
        raise ValidationException("Repayment amount must be greater than zero.")
    if amount > loan.outstanding_amount:
        raise ValidationException(
            f"Amount exceeds outstanding balance of {loan.outstanding_amount:.2f}."
        )
    new_outstanding = loan.outstanding_amount - amount
    new_status = "Closed" if new_outstanding == Decimal("0") else "Active"
    repayment = LoanRepayment(
        repayment_id=0,
        loan_id=loan_id,
        amount_paid=amount,
        payment_date=date.today(),
        payment_method=payment_method,
        remarks=remarks,
    )
    rep_id = repayment_repo.create(repayment)
    loan_repo.update_outstanding(loan_id, new_outstanding, new_status)
    audit_log_service.log(
        payload["user_id"], "LoanRepayment", "LoanRepayment", rep_id,
        f'{{"outstanding":{loan.outstanding_amount}}}',
        f'{{"outstanding":{new_outstanding},"status":"{new_status}"}}',
    )
    return repayment_repo.find_by_loan_id(loan_id)


def list_pending_applications_paged(page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee"])
    apps = la_repo.find_pending_paged(page, page_size)
    total = la_repo.count_pending()
    return apps, total


def list_loans_by_user_paged(user_id: int, page: int, page_size: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if payload["role"] == "Customer" and payload["user_id"] != user_id:
        raise AuthorizationException("Access denied.")
    loans = loan_repo.find_by_user_id_paged(user_id, page, page_size)
    total = loan_repo.count_by_user_id(user_id)
    return loans, total


def get_loan(loan_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    loan = loan_repo.find_by_id(loan_id)
    if not loan:
        raise NotFoundException(f"Loan {loan_id} not found.")
    if payload["role"] == "Customer":
        application = la_repo.find_by_id(loan.loan_application_id)
        if application.user_id != payload["user_id"]:
            raise AuthorizationException("Access denied.")
    return loan


def apply_for_loan_by_type_name(user_id: int, loan_type_name: str, requested_amount: Decimal,
                                tenure_months: int, purpose: str, monthly_income: Decimal, token: str):
    lt = lt_repo.find_by_name(loan_type_name)
    if not lt:
        raise NotFoundException(f"Loan type '{loan_type_name}' not found.")
    return apply_for_loan(user_id, lt.loan_type_id, requested_amount, tenure_months, purpose, monthly_income, token)


def approve_loan_by_user_id(user_id: int, approved_amount: Decimal, token: str):
    application = la_repo.find_pending_by_user_id(user_id)
    if not application:
        raise NotFoundException(f"No pending loan application found for user ID {user_id}.")
    return approve_loan(application.loan_application_id, approved_amount, token)


def reject_loan_by_user_id(user_id: int, remarks: str, token: str):
    application = la_repo.find_pending_by_user_id(user_id)
    if not application:
        raise NotFoundException(f"No pending loan application found for user ID {user_id}.")
    return reject_loan(application.loan_application_id, remarks, token)


def repay_loan_by_account_number(account_number: str, amount: Decimal, payment_method: str, remarks, token: str):
    account = account_repo.find_by_account_number(account_number)
    if not account:
        raise NotFoundException(f"Account '{account_number}' not found.")
    loan = loan_repo.find_active_loan_by_account_id(account.account_id)
    if not loan:
        raise NotFoundException(f"No active loan found for account '{account_number}'.")
    return repay_loan(loan.loan_id, amount, payment_method, remarks, token)


def get_loan_by_account_number(account_number: str, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    account = account_repo.find_by_account_number(account_number)
    if not account:
        raise NotFoundException(f"Account '{account_number}' not found.")
    loan = loan_repo.find_active_loan_by_account_id(account.account_id)
    if not loan:
        raise NotFoundException(f"No active loan found for account '{account_number}'.")
    if payload["role"] == "Customer" and account.user_id != payload["user_id"]:
        raise AuthorizationException("Access denied.")
    return loan

