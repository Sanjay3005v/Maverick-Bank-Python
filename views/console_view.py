import os
from datetime import datetime
from decimal import Decimal, InvalidOperation

from tabulate import tabulate
from utils.exceptions import OperationCancelled

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title: str):
    width = 60
    print(f"\n{'=' * width}")
    print(f"  {title} (type 'exit' to cancel/go back)")
    print(f"{'=' * width}\n")


def print_section(title: str):
    print(f"\n-- {title} {'-' * (40 - len(title))}")


def print_success(msg: str):
    print(f"\n[SUCCESS] {msg}")


def print_error(msg: str):
    print(f"\n[ERROR] {msg}")


def print_info(msg: str):
    print(msg)


def print_warning(msg: str):
    print(f"\n[WARNING] {msg}")


def print_table(headers: list, rows: list):
    if not rows:
        print_info("No records found.")
        return
    if len(headers) == 2 and headers[0] in ("Field", "Metric") and headers[1] == "Value":
        for row in rows:
            print(f"  {row[0]}: {row[1]}")
        print()
    else:
        print(tabulate(rows, headers=headers, tablefmt="simple"))


def prompt(label: str) -> str:
    val = input(f"  {label}: ").strip()
    if val.lower() == "exit":
        raise OperationCancelled("Operation cancelled.")
    return val


def prompt_optional(label: str):
    val = input(f"  {label} (press Enter to skip): ").strip()
    if val.lower() == "exit":
        raise OperationCancelled("Operation cancelled.")
    return val if val else None


def prompt_int(label: str) -> int:
    while True:
        raw = input(f"  {label}: ").strip()
        if raw.lower() == "exit":
            raise OperationCancelled("Operation cancelled.")
        try:
            return int(raw)
        except ValueError:
            print_error("Please enter a valid whole number.")


def prompt_decimal(label: str) -> Decimal:
    while True:
        raw = input(f"  {label}: ").strip()
        if raw.lower() == "exit":
            raise OperationCancelled("Operation cancelled.")
        try:
            val = Decimal(raw)
            if val < 0:
                print_error("Please enter a non-negative number.")
                continue
            return val
        except InvalidOperation:
            print_error("Please enter a valid decimal number (e.g. 1500.00).")


def prompt_date(label: str) -> datetime:
    while True:
        raw = input(f"  {label} (DD-MM-YYYY): ").strip()
        if raw.lower() == "exit":
            raise OperationCancelled("Operation cancelled.")
        try:
            return datetime.strptime(raw, "%d-%m-%Y")
        except ValueError:
            print_error("Invalid date. Use DD-MM-YYYY format.")


def prompt_date_of_birth(label: str = "Date of Birth"):
    while True:
        raw = input(f"  {label} (DD-MM-YYYY): ").strip()
        if raw.lower() == "exit":
            raise OperationCancelled("Operation cancelled.")
        try:
            return datetime.strptime(raw, "%d-%m-%Y").date()
        except ValueError:
            print_error("Invalid date. Use DD-MM-YYYY format.")


def prompt_choice(options: list, label: str = "Choose an option") -> int:
    while True:
        raw = input(f"  {label}: ").strip()
        if raw.lower() == "exit":
            raise OperationCancelled("Operation cancelled.")
        try:
            choice = int(raw)
            if choice in options:
                return choice
            print_error(f"Please enter one of: {options}")
        except ValueError:
            print_error("Please enter a valid number.")


def prompt_pagination(current_page: int, total_records: int, page_size: int = 10) -> str:
    import math
    total_pages = max(1, math.ceil(total_records / page_size))
    print(f"\nShowing page {current_page} of {total_pages} (Total: {total_records})")
    
    options = []
    prompts = []
    if current_page < total_pages:
        options.append("n")
        prompts.append("[n] Next Page")
    if current_page > 1:
        options.append("p")
        prompts.append("[p] Previous Page")
    options.append("q")
    prompts.append("[q] Quit/Exit Menu")
    
    print("  " + " | ".join(prompts))
    while True:
        choice = input("  Enter option: ").strip().lower()
        if choice == "exit" or choice == "q":
            return "exit"
        elif choice == "n" and "n" in options:
            return "next"
        elif choice == "p" and "p" in options:
            return "prev"
        else:
            print_error("Invalid option. Please choose from the available options.")


def press_enter():
    input("\n  Press Enter to continue...")


def confirm(label: str) -> bool:
    raw = input(f"  {label} (y/n): ").strip().lower()
    if raw.lower() == "exit":
        raise OperationCancelled("Operation cancelled.")
    return raw == "y"
