from datetime import datetime
from decimal import Decimal

import repositories.account_repository as account_repo
import repositories.transaction_repository as txn_repo

from utils.auth import require_roles
from utils.exceptions import NotFoundException, AuthorizationException


def generate_statement(account_id: int, from_date: datetime, to_date: datetime, token: str):
    payload = require_roles(token, ["Admin", "Employee", "Customer"])
    detail = account_repo.find_detail_by_id(account_id)
    if not detail:
        raise NotFoundException(f"Account {account_id} not found.")
    if payload["role"] == "Customer" and detail["UserId"] != payload["user_id"]:
        raise AuthorizationException("Access denied.")
    transactions = txn_repo.find_by_account_date_range(account_id, from_date, to_date)
    summary = txn_repo.get_summary(account_id)
    return detail, transactions, summary
