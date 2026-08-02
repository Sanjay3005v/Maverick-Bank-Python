import repositories.account_type_repository as at_repo
from utils.exceptions import NotFoundException


def get_account_type(account_type_id: int):
    at = at_repo.find_by_id(account_type_id)
    if not at:
        raise NotFoundException(f"Account type {account_type_id} not found.")
    return at


def list_all():
    return at_repo.find_all()
