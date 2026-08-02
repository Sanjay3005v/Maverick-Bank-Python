import pytest
from decimal import Decimal
from unittest.mock import patch, MagicMock
from services import loan_service
from utils.exceptions import ValidationException
from models.loan_type import LoanType


@patch("repositories.user_repository.find_by_id")
@patch("repositories.loan_type_repository.find_by_id")
@patch("repositories.loan_application_repository.create")
@patch("services.audit_log_service.log")
@patch("utils.auth.decode_token")
def test_apply_for_loan_out_of_bounds(mock_decode, mock_audit, mock_create, mock_lt, mock_user):
    mock_decode.return_value = {"user_id": 10, "role": "Customer"}
    mock_user.return_value = MagicMock()
    
    # Loan amount range: 50,000 to 2,000,000. Tenure: 12 to 84 months.
    mock_lt.return_value = LoanType(
        loan_type_id=1, loan_name="Car Loan", interest_rate=Decimal("9.50"),
        minimum_amount=Decimal("50000.00"), maximum_amount=Decimal("2000000.00"),
        minimum_tenure_months=12, maximum_tenure_months=84
    )

    # Test amount too low
    with pytest.raises(ValidationException) as excinfo:
        loan_service.apply_for_loan(
            user_id=10, loan_type_id=1, requested_amount=Decimal("40000.00"),
            tenure_months=24, purpose="Buy a car", monthly_income=Decimal("50000.00"), token="token"
        )
    assert "amount must be between" in str(excinfo.value)

    # Test tenure too high
    with pytest.raises(ValidationException) as excinfo:
        loan_service.apply_for_loan(
            user_id=10, loan_type_id=1, requested_amount=Decimal("100000.00"),
            tenure_months=96, purpose="Buy a car", monthly_income=Decimal("50000.00"), token="token"
        )
    assert "Tenure must be between" in str(excinfo.value)


@patch("repositories.loan_type_repository.find_by_name")
@patch("services.loan_service.apply_for_loan")
def test_apply_for_loan_by_type_name_success(mock_apply, mock_find_name):
    mock_lt = MagicMock()
    mock_lt.loan_type_id = 999
    mock_find_name.return_value = mock_lt
    
    loan_service.apply_for_loan_by_type_name(
        user_id=10, loan_type_name="Car Loan", requested_amount=Decimal("100000.00"),
        tenure_months=24, purpose="Buy a car", monthly_income=Decimal("50000.00"), token="token"
    )
    mock_find_name.assert_called_once_with("Car Loan")
    mock_apply.assert_called_once_with(10, 999, Decimal("100000.00"), 24, "Buy a car", Decimal("50000.00"), "token")

