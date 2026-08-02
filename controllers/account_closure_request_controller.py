import services.account_closure_request_service as acr_service
import repositories.account_repository as account_repo
import views.console_view as view
from utils.exceptions import MaverickBankException


def handle_create_closure_request(token: str):
    view.print_header("Request Account Closure")
    account_number = view.prompt("Account Number to close")
    try:
        acr_service.create_request_by_account_number(account_number, token)
        view.print_success(f"Closure request for account {account_number} submitted.")
        view.print_info("A staff member will review your request.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_pending_closure_requests(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"Pending Account Closure Requests (Page {page})")
        try:
            reqs, total = acr_service.list_pending_paged(page, page_size, token)
            
            rows = []
            for r in reqs:
                acc = account_repo.find_by_id(r.account_id)
                acc_num = acc.account_number if acc else f"Acc {r.account_id}"
                rows.append([
                    acc_num, r.requested_by, r.request_date.strftime("%d-%m-%Y") if hasattr(r.request_date, 'strftime') else str(r.request_date), r.status
                ])
                
            view.print_table(["Account Number", "Requested By (User ID)", "Date", "Status"], rows)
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


def handle_approve_closure_request(token: str):
    view.print_header("Approve Account Closure Request")
    account_number = view.prompt("Account Number to close")
    try:
        acr_service.approve_request_by_account_number(account_number, token)
        view.print_success(f"Closure request for account {account_number} approved. Account has been closed.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
