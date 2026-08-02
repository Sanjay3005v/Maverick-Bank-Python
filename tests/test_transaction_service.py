import pytest
from decimal import Decimal
from unittest.mock import patch, MagicMock, ANY
from services import transaction_service
from utils.exceptions import (
    ValidationException, InsufficientBalanceException, NotFoundException
)
from models.account import Account


@patch("repositories.account_repository.find_by_id")
@patch("repositories.transaction_repository.create_tx")
@patch("repositories.transaction_repository.find_by_id")
@patch("repositories.transaction_type_repository.find_by_name_tx")
@patch("repositories.account_repository.update_balance_tx")
@patch("services.audit_log_service.log")
@patch("utils.auth.decode_token")
def test_deposit_success(mock_decode, mock_audit, mock_update, mock_tt, mock_find_tx, mock_create_tx, mock_find_acc):
    mock_decode.return_value = {"user_id": 10, "role": "Customer"}
    mock_acc = Account(
        account_id=1, user_id=10, branch_id=1, account_type_id=1,
        account_number="ACC123", balance=Decimal("1000.00"), status="Active",
        opened_date=None, closed_date=None
    )
    mock_find_acc.return_value = mock_acc
    mock_tt.return_value = MagicMock(transaction_type_id=1)
    mock_create_tx.return_value = 100
    mock_find_tx.return_value = MagicMock(amount=Decimal("500.00"), transaction_reference="TXN123")

    txn = transaction_service.deposit(account_id=1, amount=Decimal("500.00"), description="test deposit", token="token")
    assert txn.amount == Decimal("500.00")
    mock_update.assert_called_once_with(ANY, 1, Decimal("1500.00"))



@patch("repositories.account_repository.find_by_id")
@patch("utils.auth.decode_token")
def test_withdraw_insufficient_balance(mock_decode, mock_find_acc):
    mock_decode.return_value = {"user_id": 10, "role": "Customer"}
    mock_acc = Account(
        account_id=1, user_id=10, branch_id=1, account_type_id=1,
        account_number="ACC123", balance=Decimal("100.00"), status="Active",
        opened_date=None, closed_date=None
    )
    mock_find_acc.return_value = mock_acc

    with pytest.raises(InsufficientBalanceException):
        transaction_service.withdraw(account_id=1, amount=Decimal("500.00"), description="overdraw", token="token")


@patch("repositories.account_repository.find_by_id")
@patch("utils.auth.decode_token")
def test_transfer_inactive_source(mock_decode, mock_find_acc):
    mock_decode.return_value = {"user_id": 10, "role": "Customer"}
    
    source = Account(
        account_id=1, user_id=10, branch_id=1, account_type_id=1,
        account_number="SRC123", balance=Decimal("1000.00"), status="Inactive",
        opened_date=None, closed_date=None
    )
    dest = Account(
        account_id=2, user_id=11, branch_id=1, account_type_id=1,
        account_number="DST123", balance=Decimal("500.00"), status="Active",
        opened_date=None, closed_date=None
    )
    
    mock_find_acc.side_effect = lambda aid: source if aid == 1 else dest

    with pytest.raises(ValidationException) as excinfo:
        transaction_service.transfer(from_account_id=1, to_account_id=2, amount=Decimal("100.00"), description="failed", token="token")
    assert "not active" in str(excinfo.value)
