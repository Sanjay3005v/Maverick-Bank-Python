import repositories.beneficiary_repository as ben_repo
import repositories.user_repository as user_repo
import repositories.account_repository as account_repo
import services.audit_log_service as audit_log_service

from models.beneficiary import Beneficiary
from datetime import datetime
from utils.auth import require_roles
from utils.exceptions import NotFoundException, AuthorizationException


def add_beneficiary(user_id: int, beneficiary_name: str, account_number: str,
                    bank_name: str, branch_name: str, ifsc_code: str, token: str):
    from utils.exceptions import ValidationException
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if payload["role"] == "Customer" and payload["user_id"] != user_id:
        raise AuthorizationException("Access denied.")
    if not user_repo.find_by_id(user_id):
        raise NotFoundException(f"User {user_id} not found.")
    
    internal_account = account_repo.find_by_account_number(account_number)
    if internal_account:
        resolved_account_id = internal_account.account_id
        owner = user_repo.find_by_id(internal_account.user_id)
        owner_name = f"{owner.first_name} {owner.last_name or ''}".strip()
        if beneficiary_name.strip().lower() != owner_name.lower():
            raise ValidationException(f"The exact name '{beneficiary_name}' does not match the account owner's name '{owner_name}'.")
        import repositories.branch_repository as branch_repo
        branch = branch_repo.find_by_id(internal_account.branch_id)
        bank_name = "MaverickBank"
        branch_name = branch.branch_name
        ifsc_code = branch.ifsc_code
    else:
        resolved_account_id = None
        if not bank_name or not branch_name or not ifsc_code:
            raise ValidationException("Bank details (Bank Name, Branch Name, IFSC Code) are required for external beneficiaries.")

    ben = Beneficiary(
        beneficiary_id=0,
        user_id=user_id,
        beneficiary_name=beneficiary_name,
        account_number=account_number,
        bank_name=bank_name,
        branch_name=branch_name,
        ifsc_code=ifsc_code,
        account_id=resolved_account_id,
        created_at=datetime.now(),
    )
    new_id = ben_repo.create(ben)
    audit_log_service.log(payload["user_id"], "BeneficiaryAdded", "Beneficiary", new_id)
    return ben_repo.find_by_id(new_id)


def list_beneficiaries_paged(user_id: int, page: int, page_size: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    if payload["role"] == "Customer" and payload["user_id"] != user_id:
        raise AuthorizationException("Access denied.")
    bens = ben_repo.find_by_user_id_paged(user_id, page, page_size)
    total = ben_repo.count_by_user_id(user_id)
    return bens, total


def delete_beneficiary(beneficiary_id: int, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    ben = ben_repo.find_by_id(beneficiary_id)
    if not ben:
        raise NotFoundException(f"Beneficiary {beneficiary_id} not found.")
    if payload["role"] == "Customer" and ben.user_id != payload["user_id"]:
        raise AuthorizationException("Access denied.")
    ben_repo.delete(beneficiary_id)
    audit_log_service.log(
        payload["user_id"], "BeneficiaryDeleted", "Beneficiary", beneficiary_id
    )


def delete_beneficiary_by_account_number(account_number: str, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    ben = ben_repo.find_by_user_and_account(payload["user_id"], account_number)
    if not ben:
        raise NotFoundException(f"Beneficiary account '{account_number}' not found.")
    ben_repo.delete(ben.beneficiary_id)
    audit_log_service.log(
        payload["user_id"], "BeneficiaryDeleted", "Beneficiary", ben.beneficiary_id
    )

