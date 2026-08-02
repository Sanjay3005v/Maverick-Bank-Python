import services.account_opening_request_service as aor_service
import services.account_type_service as at_service
import repositories.branch_repository as branch_repo
import repositories.account_type_repository as at_repo
import views.console_view as view
from utils.auth import decode_token
from utils.exceptions import MaverickBankException


def handle_create_opening_request(token: str):
    view.print_header("Request Account Opening")
    payload = decode_token(token)
    user_id = payload["user_id"]
    
    branch_ifsc = view.prompt("Branch IFSC")
    branch = branch_repo.find_by_ifsc(branch_ifsc)
    if not branch:
        view.print_error(f"Branch with IFSC '{branch_ifsc}' not found.")
        view.press_enter()
        return
        
    types = at_service.list_all()
    view.print_section("Account Types")
    for t in types:
        view.print_info(f"  {t.type_name}")
        
    account_type_name = view.prompt("Account Type Name")
    at_type = at_repo.find_by_name(account_type_name)
    if not at_type:
        view.print_error(f"Account type '{account_type_name}' not found.")
        view.press_enter()
        return
        
    initial_deposit = view.prompt_decimal("Initial Deposit Amount")
    try:
        aor_service.create_request(user_id, branch.branch_id, at_type.account_type_id, initial_deposit, token)
        view.print_success("Account opening request submitted successfully.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_pending_opening_requests(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"Pending Account Opening Requests (Page {page})")
        try:
            reqs, total = aor_service.list_pending_paged(page, page_size, token)
            
            rows = []
            for r in reqs:
                branch = branch_repo.find_by_id(r.branch_id)
                ifsc = branch.ifsc_code if branch else f"Branch {r.branch_id}"
                at_type = at_repo.find_by_id(r.account_type_id)
                at_name = at_type.type_name if at_type else f"Type {r.account_type_id}"
                
                rows.append([
                    r.user_id, ifsc, at_name, f"₹{r.initial_deposit:.2f}", r.request_date.strftime("%d-%m-%Y") if hasattr(r.request_date, 'strftime') else str(r.request_date)
                ])
                
            view.print_table(
                ["User ID", "Branch IFSC", "Type", "Deposit", "Date"], rows
            )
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


def handle_list_my_opening_requests(token: str):
    view.print_header("My Account Opening Requests")
    payload = decode_token(token)
    page = 1
    page_size = 10
    while True:
        try:
            reqs, total = aor_service.list_by_user_paged(payload["user_id"], page, page_size, token)
            
            rows = []
            for r in reqs:
                branch = branch_repo.find_by_id(r.branch_id)
                ifsc = branch.ifsc_code if branch else f"Branch {r.branch_id}"
                at_type = at_repo.find_by_id(r.account_type_id)
                at_name = at_type.type_name if at_type else f"Type {r.account_type_id}"
                
                rows.append([
                    ifsc, at_name, f"₹{r.initial_deposit:.2f}", r.status, r.request_date.strftime("%d-%m-%Y") if hasattr(r.request_date, 'strftime') else str(r.request_date)
                ])
                
            view.print_table(
                ["Branch IFSC", "Type", "Deposit", "Status", "Date"], rows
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


def handle_approve_opening_request(token: str):
    view.print_header("Approve Account Opening Request")
    user_id = view.prompt_int("Customer User ID")
    try:
        account = aor_service.approve_request_by_user_id(user_id, token)
        view.print_success(
            f"Opening request for user ID {user_id} approved. Account Number: {account.account_number}"
        )
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_reject_opening_request(token: str):
    view.print_header("Reject Account Opening Request")
    user_id = view.prompt_int("Customer User ID")
    remarks = view.prompt("Rejection Reason")
    try:
        aor_service.reject_request_by_user_id(user_id, remarks, token)
        view.print_success(f"Request for user ID {user_id} rejected.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
