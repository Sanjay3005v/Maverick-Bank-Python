from decimal import Decimal

import services.loan_service as loan_service
import services.loan_type_service as lt_service
import repositories.account_repository as account_repo
import repositories.loan_type_repository as lt_repo
import views.console_view as view
from utils.auth import decode_token
from utils.exceptions import MaverickBankException


def handle_apply_for_loan(token: str):
    view.print_header("Apply for Loan")
    payload = decode_token(token)
    user_id = payload["user_id"]
    lts, _ = lt_service.list_loan_types_paged(1, 50)
    view.print_section("Available Loan Types")
    for lt in lts:
        view.print_info(
            f"  {lt.loan_name} | Rate: {lt.interest_rate:.2f}% | "
            f"₹{lt.minimum_amount:.0f}–₹{lt.maximum_amount:.0f} | "
            f"{lt.minimum_tenure_months}–{lt.maximum_tenure_months} months"
        )
    loan_type_name = view.prompt("Loan Type Name")
    requested_amount = view.prompt_decimal("Requested Amount")
    tenure_months = view.prompt_int("Tenure (months)")
    purpose = view.prompt("Purpose")
    monthly_income = view.prompt_decimal("Monthly Income")
    try:
        loan_service.apply_for_loan_by_type_name(
            user_id, loan_type_name, requested_amount, tenure_months, purpose, monthly_income, token
        )
        view.print_success("Loan application submitted successfully.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_approve_loan(token: str):
    view.print_header("Approve Loan Application")
    user_id = view.prompt_int("Customer User ID")
    approved_amount = view.prompt_decimal("Approved Amount")
    try:
        loan = loan_service.approve_loan_by_user_id(user_id, approved_amount, token)
        view.print_success(
            f"Loan approved! EMI: ₹{loan.emi_amount:.2f}/month | Outstanding: ₹{loan.outstanding_amount:.2f}"
        )
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception as ex:
        view.print_error(f"An unexpected error occurred: {ex}")
    view.press_enter()


def handle_reject_loan(token: str):
    view.print_header("Reject Loan Application")
    user_id = view.prompt_int("Customer User ID")
    remarks = view.prompt("Rejection Reason / Remarks")
    try:
        loan_service.reject_loan_by_user_id(user_id, remarks, token)
        view.print_success(f"Loan application for User ID {user_id} rejected.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_repay_loan(token: str):
    view.print_header("Repay Loan")
    account_number = view.prompt("Account Number")
    amount = view.prompt_decimal("Repayment Amount")
    payment_method = view.prompt("Payment Method (e.g. Online Transfer, Cash)")
    remarks = view.prompt_optional("Remarks")
    try:
        loan_service.repay_loan_by_account_number(account_number, amount, payment_method, remarks, token)
        view.print_success(f"Repayment of ₹{amount:.2f} recorded for account {account_number}.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_pending_applications(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"Pending Loan Applications (Page {page})")
        try:
            apps, total = loan_service.list_pending_applications_paged(page, page_size, token)
            
            rows = []
            for a in apps:
                lt = lt_repo.find_by_id(a.loan_type_id)
                lt_name = lt.loan_name if lt else f"Type {a.loan_type_id}"
                rows.append([
                    a.user_id, lt_name, f"₹{a.requested_amount:.2f}",
                    a.tenure_months, a.applied_date.strftime("%d-%m-%Y") if hasattr(a.applied_date, 'strftime') else str(a.applied_date)
                ])
                
            view.print_table(["User ID", "Type", "Amount", "Tenure", "Applied"], rows)
            view.print_info(f"Page {page} | Total pending: {total}")
            
            action = view.prompt_pagination(page, total, page_size)
            if action == "next":
                page += 1
            elif action == "prev":
                page -= 1
            else:
                break
        except MaverickBankException as e:
            view.print_error(str(e))
            view.press_enter()
            break
        except Exception:
            view.print_error("An unexpected error occurred.")
            view.press_enter()
            break


def handle_list_my_loans(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"My Loans (Page {page})")
        payload = decode_token(token)
        try:
            loans, total = loan_service.list_loans_by_user_paged(payload["user_id"], page, page_size, token)
            rows = [
                [f"₹{l.approved_amount:.2f}", f"{l.interest_rate:.2f}%",
                 l.tenure_months, f"₹{l.outstanding_amount:.2f}", l.loan_status]
                for l in loans
            ]
            view.print_table(
                ["Amount", "Rate", "Months", "Outstanding", "Status"], rows
            )
            view.print_info(f"Page {page} | Total loans: {total}")
            
            action = view.prompt_pagination(page, total, page_size)
            if action == "next":
                page += 1
            elif action == "prev":
                page -= 1
            else:
                break
        except MaverickBankException as e:
            view.print_error(str(e))
            view.press_enter()
            break
        except Exception:
            view.print_error("An unexpected error occurred.")
            view.press_enter()
            break


def handle_view_loan(token: str):
    view.print_header("Loan Details")
    account_number = view.prompt("Account Number")
    try:
        loan = loan_service.get_loan_by_account_number(account_number, token)
        rows = [
            ["Account Number", account_number],
            ["Approved Amount", f"₹{loan.approved_amount:.2f}"],
            ["Interest Rate", f"{loan.interest_rate:.2f}%"],
            ["Tenure", f"{loan.tenure_months} months"],
            ["EMI Amount", f"₹{loan.emi_amount:.2f}"],
            ["Outstanding", f"₹{loan.outstanding_amount:.2f}"],
            ["Start Date", loan.start_date.strftime("%d-%m-%Y") if hasattr(loan.start_date, 'strftime') else str(loan.start_date)],
            ["End Date", loan.end_date.strftime("%d-%m-%Y") if hasattr(loan.end_date, 'strftime') else str(loan.end_date)],
            ["Status", loan.loan_status],
        ]
        view.print_table(["Field", "Value"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
