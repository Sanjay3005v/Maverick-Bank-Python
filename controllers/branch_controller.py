import services.branch_service as branch_service
import repositories.branch_repository as branch_repo
import views.console_view as view
from utils.exceptions import MaverickBankException


def handle_create_branch(token: str):
    view.print_header("Create Branch")
    branch_name = view.prompt("Branch Name")
    ifsc = view.prompt("IFSC Code (11 chars)")
    address1 = view.prompt("Address Line 1")
    city = view.prompt("City")
    state = view.prompt("State")
    pincode = view.prompt("Pincode (6 digits)")
    phone = view.prompt("Phone Number")
    try:
        branch_service.create_branch(branch_name, ifsc, address1, city, state, pincode, phone, token)
        view.print_success(f"Branch '{branch_name}' (IFSC: {ifsc}) created successfully.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_update_branch(token: str):
    view.print_header("Update Branch")
    ifsc_code = view.prompt("Branch IFSC to update")
    branch = branch_repo.find_by_ifsc(ifsc_code)
    if not branch:
        view.print_error(f"Branch with IFSC '{ifsc_code}' not found.")
        view.press_enter()
        return
        
    branch_name = view.prompt("Branch Name")
    ifsc = view.prompt("New IFSC Code (11 chars)")
    address1 = view.prompt("Address Line 1")
    city = view.prompt("City")
    state = view.prompt("State")
    pincode = view.prompt("Pincode (6 digits)")
    phone = view.prompt("Phone Number")
    try:
        branch_service.update_branch(branch.branch_id, branch_name, ifsc, address1, city, state, pincode, phone, token)
        view.print_success(f"Branch (IFSC: {ifsc_code}) updated successfully.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_delete_branch(token: str):
    view.print_header("Delete Branch")
    ifsc_code = view.prompt("Branch IFSC to delete")
    branch = branch_repo.find_by_ifsc(ifsc_code)
    if not branch:
        view.print_error(f"Branch with IFSC '{ifsc_code}' not found.")
        view.press_enter()
        return
        
    if not view.confirm(f"Are you sure you want to delete branch with IFSC {ifsc_code}?"):
        view.print_info("Cancelled.")
        view.press_enter()
        return
    try:
        branch_service.delete_branch(branch.branch_id, token)
        view.print_success(f"Branch {ifsc_code} deleted.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_view_branch(token: str = None):
    view.print_header("View Branch")
    ifsc_code = view.prompt("Branch IFSC")
    branch = branch_repo.find_by_ifsc(ifsc_code)
    if not branch:
        view.print_error(f"Branch with IFSC '{ifsc_code}' not found.")
        view.press_enter()
        return
        
    try:
        branch = branch_service.get_branch(branch.branch_id)
        rows = [
            ["Name", branch.branch_name],
            ["IFSC Code", branch.ifsc_code],
            ["Address", branch.address_line1],
            ["City", branch.city],
            ["State", branch.state],
            ["Pincode", branch.pincode],
            ["Phone", branch.phone_number],
        ]
        view.print_table(["Field", "Value"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_branches(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"All Branches (Page {page})")
        try:
            branches, total = branch_service.list_branches_paged(page, page_size, token)
            rows = [
                [b.branch_name, b.ifsc_code, b.city, b.state]
                for b in branches
            ]
            view.print_table(["Name", "IFSC", "City", "State"], rows)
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


def handle_search_branches():
    view.print_header("Search Branches")
    name = view.prompt("Search by branch name")
    try:
        branches = branch_service.search_branches(name)
        rows = [
            [b.branch_name, b.ifsc_code, b.city, b.state]
            for b in branches
        ]
        view.print_table(["Name", "IFSC", "City", "State"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
