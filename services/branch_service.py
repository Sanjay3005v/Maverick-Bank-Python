import repositories.branch_repository as branch_repo
import services.audit_log_service as audit_log_service

from models.branch import Branch
from utils.auth import require_roles
from utils.validators import validate_ifsc, validate_pincode
from utils.exceptions import NotFoundException, ConflictException, ValidationException


def _validate_fields(branch_name: str, ifsc: str, address1: str, city: str,
                     state: str, pincode: str, phone: str):
    if not branch_name.strip():
        raise ValidationException("Branch name cannot be empty.")
    if not validate_ifsc(ifsc):
        raise ValidationException("IFSC code must be exactly 11 characters.")
    if not validate_pincode(pincode):
        raise ValidationException("Pincode must be exactly 6 digits.")


def create_branch(branch_name: str, ifsc: str, address1: str, city: str,
                  state: str, pincode: str, phone: str, token: str):
    payload = require_roles(token, ["Admin", "Employee"])
    _validate_fields(branch_name, ifsc, address1, city, state, pincode, phone)
    if branch_repo.find_by_ifsc(ifsc):
        raise ConflictException(f"IFSC code '{ifsc}' is already registered.")
    branch = Branch(
        branch_id=0,
        branch_name=branch_name,
        ifsc_code=ifsc,
        address_line1=address1,
        city=city,
        state=state,
        pincode=pincode,
        phone_number=phone,
        created_at=None,
    )
    new_id = branch_repo.create(branch)
    audit_log_service.log(payload["user_id"], "BranchCreated", "Branch", new_id,
                          None, f'{{"ifsc":"{ifsc}"}}')
    return new_id


def update_branch(branch_id: int, branch_name: str, ifsc: str, address1: str,
                  city: str, state: str, pincode: str, phone: str, token: str):
    payload = require_roles(token, ["Admin"])
    existing = branch_repo.find_by_id(branch_id)
    if not existing:
        raise NotFoundException(f"Branch {branch_id} not found.")
    _validate_fields(branch_name, ifsc, address1, city, state, pincode, phone)
    conflict = branch_repo.find_by_ifsc(ifsc)
    if conflict and conflict.branch_id != branch_id:
        raise ConflictException(f"IFSC code '{ifsc}' is already used by another branch.")
    updated = Branch(
        branch_id=branch_id,
        branch_name=branch_name,
        ifsc_code=ifsc,
        address_line1=address1,
        city=city,
        state=state,
        pincode=pincode,
        phone_number=phone,
        created_at=existing.created_at,
    )
    branch_repo.update(updated)
    audit_log_service.log(payload["user_id"], "BranchUpdated", "Branch", branch_id)


def delete_branch(branch_id: int, token: str):
    payload = require_roles(token, ["Admin"])
    if not branch_repo.find_by_id(branch_id):
        raise NotFoundException(f"Branch {branch_id} not found.")
    branch_repo.delete(branch_id)
    audit_log_service.log(payload["user_id"], "BranchDeleted", "Branch", branch_id)


def get_branch(branch_id: int):
    branch = branch_repo.find_by_id(branch_id)
    if not branch:
        raise NotFoundException(f"Branch {branch_id} not found.")
    return branch


def list_branches_paged(page: int, page_size: int, token: str):
    require_roles(token, ["Admin", "Employee", "Customer"])
    branches = branch_repo.find_all_paged(page, page_size)
    total = branch_repo.count_all()
    return branches, total


def search_branches(name: str):
    return branch_repo.search_by_name(name)
