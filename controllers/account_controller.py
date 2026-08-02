from decimal import Decimal

import services.account_service as account_service
import services.account_type_service as at_service
import views.console_view as view
from utils.auth import decode_token
from utils.exceptions import MaverickBankException


def handle_create_account(token: str):
    view.print_header("Create Account")
    user_id = view.prompt_int("Customer User ID")
    branch_ifsc = view.prompt("Branch IFSC")
    
    import repositories.branch_repository as branch_repo
    branch = branch_repo.find_by_ifsc(branch_ifsc)
    if not branch:
        view.print_error(f"Branch with IFSC '{branch_ifsc}' not found.")
        view.press_enter()
        return

    types = at_service.list_all()
    view.print_section("Available Account Types")
    for t in types:
        view.print_info(f"  {t.type_name}")
    
    account_type_name = view.prompt("Account Type Name")
    import repositories.account_type_repository as at_repo
    at_type = at_repo.find_by_name(account_type_name)
    if not at_type:
        view.print_error(f"Account type '{account_type_name}' not found.")
        view.press_enter()
        return

    initial_deposit = view.prompt_decimal("Initial Deposit Amount")
    try:
        account = account_service.create_account(user_id, branch.branch_id, at_type.account_type_id, initial_deposit, token)
        view.print_success(f"Account created! Account Number: {account.account_number}")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_view_account(token: str):
    view.print_header("Account Details")
    account_number = view.prompt("Account Number")
    try:
        d = account_service.get_account_by_number(account_number, token)
        rows = [
            ["Account Number", d["AccountNumber"]],
            ["Account Type", d["AccountTypeName"]],
            ["Balance", f"₹{Decimal(str(d['Balance'])):.2f}"],
            ["Status", d["Status"]],
            ["Opened Date", d["OpenedDate"].strftime("%d-%m-%Y %H:%M:%S") if hasattr(d["OpenedDate"], "strftime") else str(d["OpenedDate"])],
            ["Closed Date", (d["ClosedDate"].strftime("%d-%m-%Y %H:%M:%S") if hasattr(d["ClosedDate"], "strftime") else str(d["ClosedDate"])) if d["ClosedDate"] else "N/A"],
            ["Branch", d["BranchName"]],
            ["IFSC", d["IFSCCode"]],
            ["Branch Address", f"{d['BranchAddress']}, {d['BranchCity']}, {d['BranchState']}"],
            ["Account Holder", f"{d['FirstName']} {d['LastName'] or ''}".strip()],
        ]
        view.print_table(["Field", "Value"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_all_accounts(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"All Accounts (Page {page})")
        try:
            accounts, total = account_service.list_all_paged(page, page_size, token)
            rows = [
                [a.account_number, a.user_id, f"₹{a.balance:.2f}", a.status]
                for a in accounts
            ]
            view.print_table(["Account Number", "User ID", "Balance", "Status"], rows)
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


def handle_list_my_accounts(token: str):
    page = 1
    page_size = 10
    payload = decode_token(token)
    while True:
        view.print_header(f"My Accounts (Page {page})")
        try:
            accounts, total = account_service.list_by_user_paged(payload["user_id"], page, page_size, token)
            rows = [
                [a.account_number, f"₹{a.balance:.2f}", a.status]
                for a in accounts
            ]
            view.print_table(["Account Number", "Balance", "Status"], rows)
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


def handle_list_accounts_by_user(token: str):
    view.print_header("Accounts by User")
    user_id = view.prompt_int("User ID")
    page = 1
    page_size = 10
    while True:
        try:
            accounts, total = account_service.list_by_user_paged(user_id, page, page_size, token)
            rows = [
                [a.account_number, f"₹{a.balance:.2f}", a.status]
                for a in accounts
            ]
            view.print_table(["Account Number", "Balance", "Status"], rows)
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


def handle_update_account_status(token: str):
    view.print_header("Update Account Status")
    account_number = view.prompt("Account Number")
    status = view.prompt("New Status (Active / Inactive / Closed)")
    try:
        account_service.update_account_status_by_number(account_number, status, token)
        view.print_success(f"Account {account_number} status updated to {status}.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_close_account(token: str):
    view.print_header("Close Account")
    account_number = view.prompt("Account Number to close")
    if not view.confirm(f"Confirm closing account {account_number}?"):
        view.print_info("Cancelled.")
        view.press_enter()
        return
    try:
        account_service.close_account_by_number(account_number, token)
        view.print_success(f"Account {account_number} has been closed.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
