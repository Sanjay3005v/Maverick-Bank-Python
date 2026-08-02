import services.user_service as user_service
import views.console_view as view
from utils.auth import decode_token
from utils.exceptions import MaverickBankException


def handle_view_profile(token: str):
    view.print_header("My Profile")
    try:
        payload = decode_token(token)
        user, age = user_service.get_user(payload["user_id"], token)
        rows = [
            ["Name", f"{user.first_name} {user.last_name or ''}".strip()],
            ["Email", user.email],
            ["Phone", user.phone_number],
            ["Gender", user.gender],
            ["Date of Birth", user.date_of_birth.strftime("%d-%m-%Y") if hasattr(user.date_of_birth, 'strftime') else str(user.date_of_birth)],
            ["Age", age],
            ["Aadhaar", user.aadhaar_number],
            ["PAN", user.pan_number],
            ["Address", f"{user.address_line1}, {user.city}, {user.state} - {user.pincode}"],
            ["Active", "Yes" if user.is_active else "No"],
        ]
        view.print_table(["Field", "Value"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_view_user_by_id(token: str):
    view.print_header("View User Profile")
    user_id = view.prompt_int("Enter User ID")
    try:
        user, age = user_service.get_user(user_id, token)
        rows = [
            ["User ID", user.user_id],
            ["Name", f"{user.first_name} {user.last_name or ''}".strip()],
            ["Email", user.email],
            ["Phone", user.phone_number],
            ["Gender", user.gender],
            ["Date of Birth", user.date_of_birth.strftime("%d-%m-%Y") if hasattr(user.date_of_birth, 'strftime') else str(user.date_of_birth)],
            ["Age", age],
            ["Aadhaar", user.aadhaar_number],
            ["PAN", user.pan_number],
            ["Address", f"{user.address_line1}, {user.city}, {user.state} - {user.pincode}"],
            ["Active", "Yes" if user.is_active else "No"],
        ]
        view.print_table(["Field", "Value"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_update_profile(token: str):
    view.print_header("Update My Profile")
    first_name = view.prompt("First Name")
    last_name = view.prompt_optional("Last Name")
    phone = view.prompt("Phone Number (10 digits)")
    address1 = view.prompt("Address Line 1")
    address2 = view.prompt_optional("Address Line 2")
    city = view.prompt("City")
    state = view.prompt("State")
    pincode = view.prompt("Pincode")
    try:
        user_service.update_profile(first_name, last_name, phone, address1,
                                    address2, city, state, pincode, token)
        view.print_success("Profile updated successfully.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_users(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"All Users (Page {page})")
        try:
            users, total = user_service.list_all_paged(page, page_size, token)
            rows = [
                [u.user_id, f"{u.first_name} {u.last_name or ''}".strip(),
                 u.email, u.phone_number, "Active" if u.is_active else "Inactive"]
                for u in users
            ]
            view.print_table(["ID", "Name", "Email", "Phone", "Status"], rows)
            view.print_info(f"Page {page} | Total records: {total}")
            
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


def handle_activate_deactivate_user(token: str):
    user_id = view.prompt_int("Enter User ID")
    action = view.prompt("Action (activate / deactivate)")
    is_active = action.lower() == "activate"
    try:
        user_service.set_active(user_id, is_active, token)
        state = "activated" if is_active else "deactivated"
        view.print_success(f"User {user_id} has been {state}.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_list_employees(token: str):
    page = 1
    page_size = 10
    while True:
        view.print_header(f"All Employees (Page {page})")
        try:
            employees, total = user_service.list_employees_paged(page, page_size, token)
            rows = [
                [e.user_id, f"{e.first_name} {e.last_name or ''}".strip(),
                 e.email, e.phone_number, "Active" if e.is_active else "Inactive"]
                for e in employees
            ]
            view.print_table(["ID", "Name", "Email", "Phone", "Status"], rows)
            view.print_info(f"Page {page} | Total records: {total}")
            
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


def handle_view_employee(token: str):
    view.print_header("View Employee Details")
    employee_id = view.prompt_int("Enter Employee User ID")
    try:
        user, age = user_service.get_user(employee_id, token)
        import repositories.role_repository as role_repo
        role = role_repo.find_by_id(user.role_id)
        if role.role_name != "Employee":
            view.print_error("This user is not an employee.")
            view.press_enter()
            return
        
        rows = [
            ["User ID", user.user_id],
            ["Name", f"{user.first_name} {user.last_name or ''}".strip()],
            ["Email", user.email],
            ["Phone", user.phone_number],
            ["Gender", user.gender],
            ["Date of Birth", str(user.date_of_birth)],
            ["Age", age],
            ["Aadhaar", user.aadhaar_number],
            ["PAN", user.pan_number],
            ["Address", f"{user.address_line1}, {user.city}, {user.state} - {user.pincode}"],
            ["Active", "Yes" if user.is_active else "No"],
        ]
        view.print_table(["Field", "Value"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_update_employee_profile(token: str):
    view.print_header("Update Employee Profile")
    employee_id = view.prompt_int("Enter Employee User ID to Update")
    try:
        user, _ = user_service.get_user(employee_id, token)
        import repositories.role_repository as role_repo
        role = role_repo.find_by_id(user.role_id)
        if role.role_name != "Employee":
            view.print_error("This user is not an employee.")
            view.press_enter()
            return
    except MaverickBankException as e:
        view.print_error(str(e))
        view.press_enter()
        return

    first_name = view.prompt("First Name")
    last_name = view.prompt_optional("Last Name")
    phone = view.prompt("Phone Number (10 digits)")
    address1 = view.prompt("Address Line 1")
    address2 = view.prompt_optional("Address Line 2")
    city = view.prompt("City")
    state = view.prompt("State")
    pincode = view.prompt("Pincode")
    try:
        user_service.update_employee_profile(
            employee_id, first_name, last_name, phone, address1,
            address2, city, state, pincode, token
        )
        view.print_success("Employee profile updated successfully.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
