import services.beneficiary_service as ben_service
import views.console_view as view
from utils.auth import decode_token
from utils.exceptions import MaverickBankException


def handle_add_beneficiary(token: str):
    view.print_header("Add Beneficiary")
    payload = decode_token(token)
    user_id = payload["user_id"]
    beneficiary_name = view.prompt("Beneficiary Name")
    account_number = view.prompt("Account Number")
    
    import repositories.account_repository as account_repo
    internal_account = account_repo.find_by_account_number(account_number)
    
    bank_name = None
    branch_name = None
    ifsc_code = None
    
    if not internal_account:
        view.print_info("External beneficiary detected. Please enter bank details:")
        bank_name = view.prompt("Bank Name")
        branch_name = view.prompt("Branch Name")
        ifsc_code = view.prompt("IFSC Code")
    
    try:
        ben = ben_service.add_beneficiary(
            user_id, beneficiary_name, account_number, bank_name, branch_name, ifsc_code, token
        )
        view.print_success(f"Beneficiary '{ben.beneficiary_name}' added successfully.")
        if ben.account_id:
            view.print_info(f"Linked to internal account number: {ben.account_number}")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_beneficiaries(token: str):
    page = 1
    page_size = 10
    payload = decode_token(token)
    while True:
        view.print_header(f"My Beneficiaries (Page {page})")
        try:
            bens, total = ben_service.list_beneficiaries_paged(payload["user_id"], page, page_size, token)
            rows = [
                [b.beneficiary_name, b.account_number, b.bank_name, b.ifsc_code]
                for b in bens
            ]
            view.print_table(["Name", "Account No.", "Bank", "IFSC"], rows)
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


def handle_delete_beneficiary(token: str):
    view.print_header("Delete Beneficiary")
    account_number = view.prompt("Beneficiary Account Number to delete")
    if not view.confirm(f"Are you sure you want to delete beneficiary with account number {account_number}?"):
        view.print_info("Cancelled.")
        view.press_enter()
        return
    try:
        ben_service.delete_beneficiary_by_account_number(account_number, token)
        view.print_success(f"Beneficiary with account number {account_number} deleted.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
