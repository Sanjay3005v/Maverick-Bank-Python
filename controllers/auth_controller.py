import services.auth_service as auth_service
import views.console_view as view
from utils.exceptions import MaverickBankException


def handle_register_customer():
    view.print_header("Customer Registration")
    first_name = view.prompt("First Name")
    last_name = view.prompt_optional("Last Name")
    email = view.prompt("Email")
    phone = view.prompt("Phone Number (10 digits)")
    password = view.prompt("Password")
    gender = view.prompt("Gender (Male/Female/Other)")
    dob = view.prompt_date_of_birth("Date of Birth")
    aadhaar = view.prompt("Aadhaar Number (12 digits)")
    pan = view.prompt("PAN Number (e.g. ABCDE1234F)")
    address1 = view.prompt("Address Line 1")
    address2 = view.prompt_optional("Address Line 2")
    city = view.prompt("City")
    state = view.prompt("State")
    pincode = view.prompt("Pincode (6 digits)")
    try:
        user_id = auth_service.register_customer(
            first_name, last_name, email, phone, password, gender,
            dob, aadhaar, pan, address1, address2, city, state, pincode,
        )
        view.print_success(f"Registration successful! Your user ID is {user_id}.")
        view.print_info("Your account is inactive. Please ask an Admin to activate it.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred. Please try again.")
    view.press_enter()


def handle_register_employee(token: str):
    view.print_header("Register New Employee")
    first_name = view.prompt("First Name")
    last_name = view.prompt_optional("Last Name")
    email = view.prompt("Email")
    phone = view.prompt("Phone Number (10 digits)")
    password = view.prompt("Temporary Password")
    gender = view.prompt("Gender (Male/Female/Other)")
    dob = view.prompt_date_of_birth("Date of Birth")
    aadhaar = view.prompt("Aadhaar Number (12 digits)")
    pan = view.prompt("PAN Number (e.g. ABCDE1234F)")
    address1 = view.prompt("Address Line 1")
    address2 = view.prompt_optional("Address Line 2")
    city = view.prompt("City")
    state = view.prompt("State")
    pincode = view.prompt("Pincode (6 digits)")
    try:
        user_id = auth_service.register_employee(
            first_name, last_name, email, phone, password, gender,
            dob, aadhaar, pan, address1, address2, city, state, pincode, token,
        )
        view.print_success(f"Employee registered successfully! User ID: {user_id}")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_login():
    view.print_header("Login")
    email = view.prompt("Email")
    password = view.prompt("Password")
    try:
        token = auth_service.login(email, password)
        view.print_success("Login successful!")
        return token
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
    return None


def handle_forgot_password():
    view.print_header("Forgot Password")
    email = view.prompt("Email Address")
    try:
        auth_service.forgot_password(email)
        view.print_info("If the email is registered, an OTP has been sent.")
    except Exception:
        view.print_info("If the email is registered, an OTP has been sent.")
    view.press_enter()


def handle_reset_password():
    view.print_header("Reset Password")
    email = view.prompt("Email Address")
    otp = view.prompt("OTP")
    new_password = view.prompt("New Password")
    try:
        auth_service.reset_password(email, otp, new_password)
        view.print_success("Password reset successfully. You can now log in.")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
