from decimal import Decimal

import services.transaction_service as txn_service
import views.console_view as view
import repositories.account_repository as account_repo
from utils.exceptions import MaverickBankException

_account_number_cache = {}

def get_account_number_by_id(account_id):
    if not account_id:
        return "—"
    if account_id not in _account_number_cache:
        acc = account_repo.find_by_id(account_id)
        _account_number_cache[account_id] = acc.account_number if acc else f"Acc {account_id}"
    return _account_number_cache[account_id]


def _display_transactions(transactions):
    rows = [
        [
            t.transaction_reference,
            f"₹{t.amount:.2f}",
            get_account_number_by_id(t.from_account_id),
            get_account_number_by_id(t.to_account_id),
            t.transaction_status,
            t.transaction_date.strftime("%d-%m-%Y %H:%M:%S") if hasattr(t.transaction_date, 'strftime') else str(t.transaction_date),
        ]
        for t in transactions
    ]
    view.print_table(
        ["Reference", "Amount", "From", "To", "Status", "Date"], rows
    )


def handle_deposit(token: str):
    view.print_header("Deposit")
    account_number = view.prompt("Account Number")
    amount = view.prompt_decimal("Amount")
    description = view.prompt_optional("Description")
    
    acc = account_repo.find_by_account_number(account_number)
    if not acc:
        view.print_error(f"Account '{account_number}' not found.")
        view.press_enter()
        return
        
    try:
        txn = txn_service.deposit(acc.account_id, amount, description, token)
        view.print_success(f"Deposit of ₹{txn.amount:.2f} completed.")
        view.print_info(f"Reference: {txn.transaction_reference}")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_withdraw(token: str):
    view.print_header("Withdrawal")
    account_number = view.prompt("Account Number")
    amount = view.prompt_decimal("Amount")
    description = view.prompt_optional("Description")
    
    acc = account_repo.find_by_account_number(account_number)
    if not acc:
        view.print_error(f"Account '{account_number}' not found.")
        view.press_enter()
        return

    try:
        txn = txn_service.withdraw(acc.account_id, amount, description, token)
        view.print_success(f"Withdrawal of ₹{txn.amount:.2f} completed.")
        view.print_info(f"Reference: {txn.transaction_reference}")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_transfer(token: str):
    view.print_header("Transfer Funds")
    from_account_number = view.prompt("From Account Number")
    to_account_number = view.prompt("To Account Number")
    amount = view.prompt_decimal("Amount")
    description = view.prompt_optional("Description")
    
    from_acc = account_repo.find_by_account_number(from_account_number)
    if not from_acc:
        view.print_error(f"Source account '{from_account_number}' not found.")
        view.press_enter()
        return
        
    to_acc = account_repo.find_by_account_number(to_account_number)
    if not to_acc:
        view.print_error(f"Destination account '{to_account_number}' not found.")
        view.press_enter()
        return

    try:
        txn = txn_service.transfer(from_acc.account_id, to_acc.account_id, amount, description, token)
        view.print_success(f"Transfer of ₹{txn.amount:.2f} completed.")
        view.print_info(f"Reference: {txn.transaction_reference}")
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def handle_transaction_history(token: str):
    view.print_header("Transaction History")
    account_number = view.prompt("Account Number")
    
    acc = account_repo.find_by_account_number(account_number)
    if not acc:
        view.print_error(f"Account '{account_number}' not found.")
        view.press_enter()
        return
        
    view.print_section("Filter Mode")
    view.print_info("[1] Last 10 transactions")
    view.print_info("[2] Date range")
    view.print_info("[3] Last 30 days")
    view.print_info("[4] Paged")
    choice = view.prompt_choice([1, 2, 3, 4])
    
    try:
        if choice == 1:
            transactions, total = txn_service.get_transactions(acc.account_id, "last10", token)
            _display_transactions(transactions)
            view.press_enter()
        elif choice == 2:
            from_date = view.prompt_date("From Date")
            to_date = view.prompt_date("To Date")
            transactions, total = txn_service.get_transactions(
                acc.account_id, "daterange", token, from_date=from_date, to_date=to_date
            )
            _display_transactions(transactions)
            view.press_enter()
        elif choice == 3:
            transactions, total = txn_service.get_transactions(acc.account_id, "lastmonth", token)
            _display_transactions(transactions)
            view.press_enter()
        else:
            page = 1
            page_size = 10
            while True:
                view.print_header(f"Transaction History (Page {page})")
                transactions, total = txn_service.get_transactions(
                    acc.account_id, "paged", token, page=page, page_size=page_size
                )
                _display_transactions(transactions)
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
    except Exception:
        view.print_error("An unexpected error occurred.")
        view.press_enter()


def handle_transaction_summary(token: str):
    view.print_header("Transaction Summary")
    account_number = view.prompt("Account Number")
    
    acc = account_repo.find_by_account_number(account_number)
    if not acc:
        view.print_error(f"Account '{account_number}' not found.")
        view.press_enter()
        return

    try:
        summary = txn_service.get_summary(acc.account_id, token)
        rows = [
            ["Total Inbound", f"₹{Decimal(str(summary['total_inbound'])):.2f}"],
            ["Total Outbound", f"₹{Decimal(str(summary['total_outbound'])):.2f}"],
            ["Inbound Count", summary["inbound_count"]],
            ["Outbound Count", summary["outbound_count"]],
        ]
        view.print_table(["Metric", "Value"], rows)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()
