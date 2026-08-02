from decimal import Decimal

import services.loan_type_service as lt_service
import repositories.loan_type_repository as lt_repo
import views.console_view as view
from utils.exceptions import MaverickBankException


def handle_create_loan_type(token: str):
    view.print_header("Create Loan Type")
    loan_name = view.prompt("Loan Type Name")
    interest_rate = view.prompt_decimal("Interest Rate (%)")
    min_amount = view.prompt_decimal("Minimum Amount")
    max_amount = view.prompt_decimal("Maximum Amount")
    min_tenure = view.prompt_int("Minimum Tenure (months)")
    max_tenure = view.prompt_int("Maximum Tenure (months)")
    try:
        lt_service.create_loan_type(
            loan_name, interest_rate, min_amount, max_amount, min_tenure, max_tenure, token
        )
        view.print_success(f"Loan type '{loan_name}' created successfully.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_update_loan_type(token: str):
    view.print_header("Update Loan Type")
    loan_name_to_update = view.prompt("Loan Type Name to Update")
    lt = lt_repo.find_by_name(loan_name_to_update)
    if not lt:
        view.print_error(f"Loan type '{loan_name_to_update}' not found.")
        view.press_enter()
        return
        
    loan_name = view.prompt("Loan Type Name")
    interest_rate = view.prompt_decimal("Interest Rate (%)")
    min_amount = view.prompt_decimal("Minimum Amount")
    max_amount = view.prompt_decimal("Maximum Amount")
    min_tenure = view.prompt_int("Minimum Tenure (months)")
    max_tenure = view.prompt_int("Maximum Tenure (months)")
    try:
        lt_service.update_loan_type(
            lt.loan_type_id, loan_name, interest_rate, min_amount, max_amount, min_tenure, max_tenure, token
        )
        view.print_success(f"Loan type '{loan_name_to_update}' updated successfully.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_delete_loan_type(token: str):
    view.print_header("Delete Loan Type")
    loan_name_to_delete = view.prompt("Loan Type Name to Delete")
    lt = lt_repo.find_by_name(loan_name_to_delete)
    if not lt:
        view.print_error(f"Loan type '{loan_name_to_delete}' not found.")
        view.press_enter()
        return
        
    if not view.confirm(f"Are you sure you want to delete loan type '{loan_name_to_delete}'?"):
        view.print_info("Cancelled.")
        view.press_enter()
        return
    try:
        lt_service.delete_loan_type(lt.loan_type_id, token)
        view.print_success(f"Loan type '{loan_name_to_delete}' deleted.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_loan_types():
    page = 1
    page_size = 10
    while True:
        view.print_header(f"Loan Types (Page {page})")
        try:
            lts, total = lt_service.list_loan_types_paged(page, page_size)
            rows = [
                [lt.loan_name, f"{lt.interest_rate:.2f}%",
                 f"₹{lt.minimum_amount:.0f}", f"₹{lt.maximum_amount:.0f}",
                 lt.minimum_tenure_months, lt.maximum_tenure_months]
                for lt in lts
            ]
            view.print_table(
                ["Name", "Rate", "Min Amt", "Max Amt", "Min Months", "Max Months"], rows
            )
            view.print_info(f"Page {page} | Total: {total}")
            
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


def handle_view_loan_type():
    view.print_header("Loan Type Details")
    loan_name = view.prompt("Loan Type Name")
    lt = lt_repo.find_by_name(loan_name)
    if not lt:
        view.print_error(f"Loan type '{loan_name}' not found.")
        view.press_enter()
        return
        
    try:
        lt = lt_service.get_loan_type(lt.loan_type_id)
        rows = [
            ["Name", lt.loan_name],
            ["Interest Rate", f"{lt.interest_rate:.2f}%"],
            ["Minimum Amount", f"₹{lt.minimum_amount:.2f}"],
            ["Maximum Amount", f"₹{lt.maximum_amount:.2f}"],
            ["Min Tenure", f"{lt.minimum_tenure_months} months"],
            ["Max Tenure", f"{lt.maximum_tenure_months} months"],
        ]
        view.print_table(["Field", "Value"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
