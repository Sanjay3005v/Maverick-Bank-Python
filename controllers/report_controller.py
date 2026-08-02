import os
from decimal import Decimal
from datetime import datetime

import services.report_service as report_service
import repositories.account_repository as account_repo
import views.console_view as view
from utils.exceptions import MaverickBankException

_account_number_cache = {}

def get_account_number_by_id(account_id):
    if not account_id:
        return "—"
    if account_id not in _account_number_cache:
        acc = account_repo.find_by_id(account_id)
        _account_number_cache[account_id] = acc.account_number if acc else f"Acc {account_id}"
    return _account_number_cache[account_id]


def handle_generate_statement(token: str):
    view.print_header("Account Statement")
    account_number = view.prompt("Account Number")
    
    acc = account_repo.find_by_account_number(account_number)
    if not acc:
        view.print_error(f"Account '{account_number}' not found.")
        view.press_enter()
        return

    from_date = view.prompt_date("From Date")
    to_date = view.prompt_date("To Date")
    try:
        detail, transactions, summary = report_service.generate_statement(
            acc.account_id, from_date, to_date, token
        )
        _display_statement(detail, transactions, summary, from_date, to_date)
        if view.confirm("Save this statement to a .txt file?"):
            _save_statement(acc.account_id, detail, transactions, summary, from_date, to_date)
    except MaverickBankException as e:
        view.print_error(str(e))
    except Exception:
        view.print_error("An unexpected error occurred.")
    view.press_enter()


def _display_statement(detail, transactions, summary, from_date, to_date):
    view.print_section("Account Information")
    info_rows = [
        ["Account Holder", f"{detail['FirstName']} {detail['LastName'] or ''}".strip()],
        ["Account Number", detail["AccountNumber"]],
        ["Account Type", detail["AccountTypeName"]],
        ["Branch", detail["BranchName"]],
        ["IFSC", detail["IFSCCode"]],
        ["Status", detail["Status"]],
        ["Current Balance", f"₹{Decimal(str(detail['Balance'])):.2f}"],
        ["Period", f"{from_date.strftime('%d-%m-%Y')} to {to_date.strftime('%d-%m-%Y')}"],
    ]
    view.print_table(["Field", "Value"], info_rows)

    view.print_section("Summary")
    summary_rows = [
        ["Total Inbound", f"₹{Decimal(str(summary['total_inbound'])):.2f}"],
        ["Total Outbound", f"₹{Decimal(str(summary['total_outbound'])):.2f}"],
        ["Inbound Transactions", summary["inbound_count"]],
        ["Outbound Transactions", summary["outbound_count"]],
    ]
    view.print_table(["Metric", "Value"], summary_rows)

    view.print_section("Transactions")
    txn_rows = [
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
    view.print_table(["Reference", "Amount", "From", "To", "Status", "Date"], txn_rows)


def _save_statement(account_id, detail, transactions, summary, from_date, to_date):
    filename = f"statement_{detail['AccountNumber']}_{from_date.strftime('%d%m%y')}_{to_date.strftime('%d%m%y')}.txt"
    lines = [
        "=" * 70,
        "  MAVERICK BANK — ACCOUNT STATEMENT",
        "=" * 70,
        f"  Account Holder : {detail['FirstName']} {detail['LastName'] or ''}".strip(),
        f"  Account Number : {detail['AccountNumber']}",
        f"  Account Type   : {detail['AccountTypeName']}",
        f"  Branch         : {detail['BranchName']} ({detail['IFSCCode']})",
        f"  Status         : {detail['Status']}",
        f"  Balance        : ₹{Decimal(str(detail['Balance'])):.2f}",
        f"  Period         : {from_date.strftime('%d-%m-%Y')} to {to_date.strftime('%d-%m-%Y')}",
        f"  Generated At   : {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
        "=" * 70,
        "",
        "  SUMMARY",
        f"  Total Inbound  : ₹{Decimal(str(summary['total_inbound'])):.2f} ({summary['inbound_count']} txns)",
        f"  Total Outbound : ₹{Decimal(str(summary['total_outbound'])):.2f} ({summary['outbound_count']} txns)",
        "",
        "  TRANSACTIONS",
        "-" * 70,
        f"  {'Reference':<20} {'Amount':>12} {'From':>12} {'To':>12} {'Date':<20}",
        "-" * 70,
    ]
    for t in transactions:
        frm = get_account_number_by_id(t.from_account_id)
        to = get_account_number_by_id(t.to_account_id)
        dt_str = t.transaction_date.strftime("%d-%m-%Y %H:%M:%S") if hasattr(t.transaction_date, 'strftime') else str(t.transaction_date)
        lines.append(
            f"  {t.transaction_reference:<20} ₹{t.amount:>10.2f} {frm:>12} {to:>12}  {dt_str}"
        )
    lines.append("=" * 70)
    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    view.print_success(f"Statement saved to: {os.path.abspath(filename)}")
