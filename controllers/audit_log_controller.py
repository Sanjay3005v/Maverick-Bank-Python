import services.audit_log_service as audit_log_service
import repositories.branch_repository as branch_repo
import views.console_view as view
from utils.exceptions import MaverickBankException


def handle_list_all_audit_logs(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"All Audit Logs (Page {page})")
        try:
            logs, total = audit_log_service.list_all_paged(page, page_size, token)
            rows = [
                [l.user_id, l.action, l.entity_name, l.action_date.strftime("%d-%m-%Y %H:%M:%S") if hasattr(l.action_date, 'strftime') else str(l.action_date)]
                for l in logs
            ]
            view.print_table(["User ID", "Action", "Entity", "Date"], rows)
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


def handle_list_user_audit_logs(token: str):
    view.print_header("User Audit Logs")
    user_id = view.prompt_int("User ID")
    page = 1
    page_size = 10
    while True:
        try:
            logs, total = audit_log_service.list_by_user_paged(user_id, page, page_size, token)
            rows = [
                [l.action, l.entity_name, l.action_date.strftime("%d-%m-%Y %H:%M:%S") if hasattr(l.action_date, 'strftime') else str(l.action_date)]
                for l in logs
            ]
            view.print_table(["Action", "Entity", "Date"], rows)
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


def handle_list_branch_audit_logs(token: str):
    view.print_header("Branch Audit Logs")
    branch_ifsc = view.prompt("Branch IFSC")
    branch = branch_repo.find_by_ifsc(branch_ifsc)
    if not branch:
        view.print_error(f"Branch with IFSC '{branch_ifsc}' not found.")
        view.press_enter()
        return
        
    page = 1
    page_size = 10
    while True:
        try:
            logs, total = audit_log_service.list_by_branch_paged(branch.branch_id, page, page_size, token)
            rows = [
                [l.user_id, l.action, l.entity_name, l.action_date.strftime("%d-%m-%Y %H:%M:%S") if hasattr(l.action_date, 'strftime') else str(l.action_date)]
                for l in logs
            ]
            view.print_table(["User ID", "Action", "Entity", "Date"], rows)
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
