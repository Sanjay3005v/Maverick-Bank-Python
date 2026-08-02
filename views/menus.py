import views.console_view as view
import controllers.auth_controller as auth_ctrl
import controllers.user_controller as user_ctrl
import controllers.branch_controller as branch_ctrl
import controllers.account_controller as account_ctrl
import controllers.transaction_controller as txn_ctrl
import controllers.loan_type_controller as lt_ctrl
import controllers.loan_controller as loan_ctrl
import controllers.beneficiary_controller as ben_ctrl
import controllers.account_closure_request_controller as acr_ctrl
import controllers.account_opening_request_controller as aor_ctrl
import controllers.audit_log_controller as audit_ctrl
import controllers.report_controller as report_ctrl
from utils.exceptions import OperationCancelled


def customer_menu(token: str):
    while True:
        try:
            view.print_header("Customer Dashboard")
            view.print_info("[1]  View My Profile")
            view.print_info("[2]  Update My Profile")
            view.print_info("[3]  My Accounts")
            view.print_info("[4]  View Account Details")
            view.print_info("[5]  Request Account Opening")
            view.print_info("[6]  My Opening Requests")
            view.print_info("[7]  Request Account Closure")
            view.print_info("[8]  Deposit")
            view.print_info("[9]  Withdraw")
            view.print_info("[10] Transfer")
            view.print_info("[11] Transaction History")
            view.print_info("[12] Transaction Summary")
            view.print_info("[13] Apply for Loan")
            view.print_info("[14] My Loans")
            view.print_info("[15] View Loan Details")
            view.print_info("[16] Repay Loan")
            view.print_info("[17] Add Beneficiary")
            view.print_info("[18] My Beneficiaries")
            view.print_info("[19] Delete Beneficiary")
            view.print_info("[20] Generate Account Statement")
            view.print_info("[0]  Logout")
            choice = view.prompt_choice(list(range(21)))
            if choice == 0:
                break
            elif choice == 1:
                user_ctrl.handle_view_profile(token)
            elif choice == 2:
                user_ctrl.handle_update_profile(token)
            elif choice == 3:
                account_ctrl.handle_list_my_accounts(token)
            elif choice == 4:
                account_ctrl.handle_view_account(token)
            elif choice == 5:
                aor_ctrl.handle_create_opening_request(token)
            elif choice == 6:
                aor_ctrl.handle_list_my_opening_requests(token)
            elif choice == 7:
                acr_ctrl.handle_create_closure_request(token)
            elif choice == 8:
                txn_ctrl.handle_deposit(token)
            elif choice == 9:
                txn_ctrl.handle_withdraw(token)
            elif choice == 10:
                txn_ctrl.handle_transfer(token)
            elif choice == 11:
                txn_ctrl.handle_transaction_history(token)
            elif choice == 12:
                txn_ctrl.handle_transaction_summary(token)
            elif choice == 13:
                loan_ctrl.handle_apply_for_loan(token)
            elif choice == 14:
                loan_ctrl.handle_list_my_loans(token)
            elif choice == 15:
                loan_ctrl.handle_view_loan(token)
            elif choice == 16:
                loan_ctrl.handle_repay_loan(token)
            elif choice == 17:
                ben_ctrl.handle_add_beneficiary(token)
            elif choice == 18:
                ben_ctrl.handle_list_beneficiaries(token)
            elif choice == 19:
                ben_ctrl.handle_delete_beneficiary(token)
            elif choice == 20:
                report_ctrl.handle_generate_statement(token)
        except OperationCancelled:
            view.print_info("Operation cancelled.")


def employee_menu(token: str):
    while True:
        try:
            view.print_header("Employee Dashboard")
            view.print_info("--- Own Account Actions -------------------------------")
            view.print_info("[1]  View My Profile")
            view.print_info("[2]  Update My Profile")
            view.print_info("[3]  My Accounts")
            view.print_info("[4]  Deposit (own account)")
            view.print_info("[5]  Withdraw (own account)")
            view.print_info("[6]  Transfer (own account)")
            view.print_info("[7]  My Beneficiaries")
            view.print_info("[8]  Add Beneficiary")
            view.print_info("[9]  Generate My Statement")
            view.print_info("--- Customer / Account Management ---------------------")
            view.print_info("[10] View User Profile")
            view.print_info("[11] List All Users")
            view.print_info("[12] View Account Details")
            view.print_info("[13] List All Accounts")
            view.print_info("[14] Accounts by User")
            view.print_info("[15] Create Account")
            view.print_info("[16] Update Account Status")
            view.print_info("[17] Close Account")
            view.print_info("[18] Deposit for Customer")
            view.print_info("[19] Withdraw for Customer")
            view.print_info("[20] Transfer for Customer")
            view.print_info("[21] Transaction History")
            view.print_info("[22] Transaction Summary")
            view.print_info("─── Requests ──────────────────────────────────────────")
            view.print_info("[23] Pending Opening Requests")
            view.print_info("[24] Approve Opening Request")
            view.print_info("[25] Reject Opening Request")
            view.print_info("[26] Pending Closure Requests")
            view.print_info("[27] Approve Closure Request")
            view.print_info("─── Loans ─────────────────────────────────────────────")
            view.print_info("[28] Pending Loan Applications")
            view.print_info("[29] Approve Loan Application")
            view.print_info("[30] Reject Loan Application")
            view.print_info("[31] View Loan Details")
            view.print_info("[32] List Loan Types")
            view.print_info("--- Branches ------------------------------------------")
            view.print_info("[33] Create Branch")
            view.print_info("[34] View Branch")
            view.print_info("[35] List Branches")
            view.print_info("[36] Search Branches")
            view.print_info("--- Audit ---------------------------------------------")
            view.print_info("[37] View User Audit Logs")
            view.print_info("[38] View Branch Audit Logs")
            view.print_info("[39] View Entire Application Audit Logs")
            view.print_info("--- User Management -----------------------------------")
            view.print_info("[40] Activate / Deactivate User")
            view.print_info("[0]  Logout")
            choice = view.prompt_choice(list(range(41)))
            if choice == 0:
                break
            elif choice == 1:
                user_ctrl.handle_view_profile(token)
            elif choice == 2:
                user_ctrl.handle_update_profile(token)
            elif choice == 3:
                account_ctrl.handle_list_my_accounts(token)
            elif choice == 4:
                txn_ctrl.handle_deposit(token)
            elif choice == 5:
                txn_ctrl.handle_withdraw(token)
            elif choice == 6:
                txn_ctrl.handle_transfer(token)
            elif choice == 7:
                ben_ctrl.handle_list_beneficiaries(token)
            elif choice == 8:
                ben_ctrl.handle_add_beneficiary(token)
            elif choice == 9:
                report_ctrl.handle_generate_statement(token)
            elif choice == 10:
                user_ctrl.handle_view_user_by_id(token)
            elif choice == 11:
                user_ctrl.handle_list_users(token)
            elif choice == 12:
                account_ctrl.handle_view_account(token)
            elif choice == 13:
                account_ctrl.handle_list_all_accounts(token)
            elif choice == 14:
                account_ctrl.handle_list_accounts_by_user(token)
            elif choice == 15:
                account_ctrl.handle_create_account(token)
            elif choice == 16:
                account_ctrl.handle_update_account_status(token)
            elif choice == 17:
                account_ctrl.handle_close_account(token)
            elif choice == 18:
                txn_ctrl.handle_deposit(token)
            elif choice == 19:
                txn_ctrl.handle_withdraw(token)
            elif choice == 20:
                txn_ctrl.handle_transfer(token)
            elif choice == 21:
                txn_ctrl.handle_transaction_history(token)
            elif choice == 22:
                txn_ctrl.handle_transaction_summary(token)
            elif choice == 23:
                aor_ctrl.handle_list_pending_opening_requests(token)
            elif choice == 24:
                aor_ctrl.handle_approve_opening_request(token)
            elif choice == 25:
                aor_ctrl.handle_reject_opening_request(token)
            elif choice == 26:
                acr_ctrl.handle_list_pending_closure_requests(token)
            elif choice == 27:
                acr_ctrl.handle_approve_closure_request(token)
            elif choice == 28:
                loan_ctrl.handle_list_pending_applications(token)
            elif choice == 29:
                loan_ctrl.handle_approve_loan(token)
            elif choice == 30:
                loan_ctrl.handle_reject_loan(token)
            elif choice == 31:
                loan_ctrl.handle_view_loan(token)
            elif choice == 32:
                lt_ctrl.handle_list_loan_types()
            elif choice == 33:
                branch_ctrl.handle_create_branch(token)
            elif choice == 34:
                branch_ctrl.handle_view_branch()
            elif choice == 35:
                branch_ctrl.handle_list_branches(token)
            elif choice == 36:
                branch_ctrl.handle_search_branches()
            elif choice == 37:
                audit_ctrl.handle_list_user_audit_logs(token)
            elif choice == 38:
                audit_ctrl.handle_list_branch_audit_logs(token)
            elif choice == 39:
                audit_ctrl.handle_list_all_audit_logs(token)
            elif choice == 40:
                user_ctrl.handle_activate_deactivate_user(token)
        except OperationCancelled:
            view.print_info("Operation cancelled.")


def manage_employee_menu(token: str):
    while True:
        try:
            view.print_header("Manage Employee Data")
            view.print_info("[1] Register Employee")
            view.print_info("[2] List All Employees")
            view.print_info("[3] View Employee Details")
            view.print_info("[4] Update Employee Details")
            view.print_info("[5] Activate / Deactivate Employee")
            view.print_info("[0] Back to Admin Dashboard")
            choice = view.prompt_choice(list(range(6)))
            if choice == 0:
                break
            elif choice == 1:
                auth_ctrl.handle_register_employee(token)
            elif choice == 2:
                user_ctrl.handle_list_employees(token)
            elif choice == 3:
                user_ctrl.handle_view_employee(token)
            elif choice == 4:
                user_ctrl.handle_update_employee_profile(token)
            elif choice == 5:
                user_ctrl.handle_activate_deactivate_user(token)
        except OperationCancelled:
            view.print_info("Operation cancelled.")


def admin_menu(token: str):
    while True:
        try:
            view.print_header("Admin Dashboard")
            view.print_info("--- Employee Management --------------------------------")
            view.print_info("[1]  Manage Employee Data")
            view.print_info("--- User Management ------------------------------------")
            view.print_info("[2]  Activate / Deactivate User")
            view.print_info("[3]  View All Audit Logs")
            view.print_info("--- Loan Types -----------------------------------------")
            view.print_info("[4]  Create Loan Type")
            view.print_info("[5]  Update Loan Type")
            view.print_info("[6]  Delete Loan Type")
            view.print_info("[7]  List Loan Types")
            view.print_info("[8]  View Loan Type")
            view.print_info("--- Branches (Full CRUD) -------------------------------")
            view.print_info("[9]  Update Branch")
            view.print_info("[10] Delete Branch")
            view.print_info("--- All Employee Actions -------------------------------")
            view.print_info("[11] Go to Employee Menu")
            view.print_info("[0]  Logout")
            choice = view.prompt_choice(list(range(12)))
            if choice == 0:
                break
            elif choice == 1:
                manage_employee_menu(token)
            elif choice == 2:
                user_ctrl.handle_activate_deactivate_user(token)
            elif choice == 3:
                audit_ctrl.handle_list_all_audit_logs(token)
            elif choice == 4:
                lt_ctrl.handle_create_loan_type(token)
            elif choice == 5:
                lt_ctrl.handle_update_loan_type(token)
            elif choice == 6:
                lt_ctrl.handle_delete_loan_type(token)
            elif choice == 7:
                lt_ctrl.handle_list_loan_types()
            elif choice == 8:
                lt_ctrl.handle_view_loan_type()
            elif choice == 9:
                branch_ctrl.handle_update_branch(token)
            elif choice == 10:
                branch_ctrl.handle_delete_branch(token)
            elif choice == 11:
                employee_menu(token)
        except OperationCancelled:
            view.print_info("Operation cancelled.")

