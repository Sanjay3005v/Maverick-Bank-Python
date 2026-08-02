import sys
from dotenv import load_dotenv

load_dotenv()

import views.console_view as view
import controllers.auth_controller as auth_ctrl
from views.menus import customer_menu, employee_menu, admin_menu
from utils.auth import decode_token
from utils.exceptions import MaverickBankException, OperationCancelled
from middleware.logging_middleware import LoggingMiddleware

logger = LoggingMiddleware()
current_session_token = None


@logger
def top_level_menu():
    global current_session_token
    while True:
        try:
            view.print_header("Welcome to MaverickBank")
            view.print_info("[1] Login")
            view.print_info("[2] Register")
            view.print_info("[3] Forgot Password")
            view.print_info("[4] Reset Password")
            view.print_info("[0] Exit")
            choice = view.prompt_choice([0, 1, 2, 3, 4])
            if choice == 0:
                view.print_info("Thank you for using MaverickBank. Goodbye!")
                sys.exit(0)
            elif choice == 1:
                token = auth_ctrl.handle_login()
                if token:
                    current_session_token = token
                    dispatch_role_menu(token)
                    current_session_token = None
            elif choice == 2:
                auth_ctrl.handle_register_customer()
            elif choice == 3:
                auth_ctrl.handle_forgot_password()
            elif choice == 4:
                auth_ctrl.handle_reset_password()
        except OperationCancelled:
            view.print_info("Operation cancelled.")


@logger
def dispatch_role_menu(token: str):
    try:
        payload = decode_token(token)
        role = payload["role"]
        if role == "Admin":
            admin_menu(token)
        elif role == "Employee":
            employee_menu(token)
        elif role == "Customer":
            customer_menu(token)
        else:
            view.print_error(f"Unknown role: {role}")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("Session error. Please log in again.")


@logger
def main():
    try:
        top_level_menu()
    except KeyboardInterrupt:
        view.print_info("\nSession interrupted. Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
