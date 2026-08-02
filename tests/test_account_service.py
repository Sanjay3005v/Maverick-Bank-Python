import pytest
from decimal import Decimal
from unittest.mock import patch, MagicMock
from services import account_service
from utils.exceptions import NotFoundException, ValidationException


@patch("repositories.user_repository.find_by_id")
@patch("repositories.branch_repository.find_by_id")
@patch("repositories.account_type_repository.find_by_id")
@patch("repositories.account_repository.create")
@patch("repositories.account_repository.find_by_id")
@patch("repositories.account_repository.find_by_account_number")
@patch("services.audit_log_service.log")
@patch("utils.auth.decode_token")
def test_create_account_success(mock_decode, mock_audit, mock_find_num, mock_find_id, mock_create, mock_at, mock_branch, mock_user):
    mock_decode.return_value = {"user_id": 1, "role": "Employee"}
    mock_user.return_value = MagicMock()
    mock_branch.return_value = MagicMock()
    mock_at.return_value = MagicMock()
    mock_find_num.return_value = None  # Account number is unique
    mock_create.return_value = 999

    created_acc = MagicMock()
    created_acc.account_number = "123456789012"
    mock_find_id.return_value = created_acc

    acc = account_service.create_account(
        user_id=10, branch_id=1, account_type_id=2, initial_deposit=Decimal("5000.00"), token="token"
    )
    assert acc.account_number == "123456789012"
    mock_create.assert_called_once()
    mock_audit.assert_called_once()


@patch("repositories.user_repository.find_by_id")
@patch("utils.auth.decode_token")
def test_create_account_user_not_found(mock_decode, mock_user):
    mock_decode.return_value = {"user_id": 1, "role": "Employee"}
    mock_user.return_value = None
    with pytest.raises(NotFoundException) as excinfo:
        account_service.create_account(
            user_id=99, branch_id=1, account_type_id=2, initial_deposit=Decimal("100.00"), token="token"
        )
    assert "User 99 not found" in str(excinfo.value)


@patch("repositories.user_repository.find_by_id")
@patch("repositories.branch_repository.find_by_id")
@patch("repositories.account_type_repository.find_by_id")
@patch("utils.auth.decode_token")
def test_create_account_negative_deposit(mock_decode, mock_at, mock_branch, mock_user):
    mock_decode.return_value = {"user_id": 1, "role": "Employee"}
    mock_user.return_value = MagicMock()
    mock_branch.return_value = MagicMock()
    mock_at.return_value = MagicMock()

    with pytest.raises(ValidationException) as excinfo:
        account_service.create_account(
            user_id=10, branch_id=1, account_type_id=2, initial_deposit=Decimal("-50.00"), token="token"
        )
    assert "cannot be negative" in str(excinfo.value)


@patch("repositories.account_repository.find_by_account_number")
@patch("repositories.account_repository.find_detail_by_id")
@patch("utils.auth.decode_token")
def test_get_account_by_number_success(mock_decode, mock_find_detail, mock_find_num):
    mock_decode.return_value = {"user_id": 10, "role": "Customer"}
    mock_acc = MagicMock()
    mock_acc.account_id = 999
    mock_find_num.return_value = mock_acc
    mock_find_detail.return_value = {"UserId": 10, "AccountNumber": "123456", "AccountId": 999}
    
    res = account_service.get_account_by_number("123456", "token")
    assert res["AccountNumber"] == "123456"
    mock_find_num.assert_called_once_with("123456")
    mock_find_detail.assert_called_once_with(999)


@patch("repositories.account_repository.find_by_account_number")
@patch("repositories.account_repository.update_status")
@patch("services.audit_log_service.log")
@patch("utils.auth.decode_token")
def test_update_account_status_by_number_success(mock_decode, mock_audit, mock_update, mock_find_num):
    mock_decode.return_value = {"user_id": 1, "role": "Employee"}
    mock_acc = MagicMock()
    mock_acc.account_id = 999
    mock_acc.status = "Active"
    mock_find_num.return_value = mock_acc
    
    account_service.update_account_status_by_number("123456", "Inactive", "token")
    mock_update.assert_called_once_with(999, "Inactive")
    mock_audit.assert_called_once()

