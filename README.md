# MaverickBank (Python)

A console-based banking management system built with Python and MySQL. MaverickBank supports role-based workflows for Customers, Employees, and Admins, covering account management, transactions, loan applications and repayments, beneficiary management, account statements, and audit logging.

## Features

- **Authentication & Role-Based Access Control (RBAC)**
  - PBKDF2-HMAC-SHA256 password hashing and JWT (`HS256`) session tokens (`utils/auth.py`).
  - Customer self-registration, login, and OTP-based forgot/reset password flow.
  - Three roles: `Customer`, `Employee`, and `Admin`.
- **Customer Dashboard**
  - View and update profile.
  - View accounts and account details, request account opening or closure, and track opening requests.
  - Perform deposits, withdrawals, and fund transfers, and inspect transaction history and summaries.
  - Apply for loans, view loan details, and make loan repayments.
  - Add, list, and delete beneficiaries.
  - Generate account statements.
- **Employee Dashboard**
  - Access own-account actions (profile, accounts, deposit/withdraw/transfer, beneficiaries, statements).
  - Manage users and customer accounts (view/list users, create accounts, update account status, close accounts, activate/deactivate users).
  - Execute customer deposits, withdrawals, and transfers; inspect transaction history and summaries.
  - Approve or reject account opening requests, approve account closure requests, and review/approve/reject loan applications.
  - Create, view, list, and search branches; view user, branch, and application-wide audit logs.
- **Admin Dashboard**
  - Register, list, view, update, and activate/deactivate employees.
  - Manage loan types (create, update, delete, list, view) and update/delete branches.
  - Activate/deactivate users, view all audit logs, and access the Employee Menu.
- **Logging Middleware**
  - Decorator-based logging (`LoggingMiddleware`) writing execution traces and errors to `app.log`.

## Tech Stack & Dependencies

- **Language:** Python
- **Database:** MySQL (`mysql-connector-python`)
- **Authentication:** `PyJWT`
- **CLI Formatting:** `tabulate`
- **Configuration & Utilities:** `python-dotenv`, `python-dateutil`
- **Testing:** `pytest`

## Project Structure

```text
Maverick-Bank-Python/
├── config.py                  # Environment-backed database & JWT configuration
├── main.py                    # CLI entry point and top-level/role menu routing
├── requirements.txt           # Python dependencies
├── controllers/               # Input handling & controller layer (auth, accounts, loans, etc.)
├── db/
│   ├── connection.py          # MySQL connection and transaction context managers
│   ├── schema.sql             # Database schema for `maverick_bank`
│   └── seed.py                # Schema initialization and sample data seeder
├── middleware/
│   └── logging_middleware.py  # Logging decorator writing to app.log
├── models/                    # Domain model classes
├── repositories/              # MySQL data-access layer
├── services/                  # Business logic and authorization enforcement
├── tests/                     # Unit tests (pytest)
├── utils/                     # Auth helpers, custom exceptions, and input validators
└── views/                     # Console UI helpers and role-based menus
```

## Setup & Installation

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables (optional):**

   `config.py` loads variables from a `.env` file via `python-dotenv` and falls back to the defaults below:

   | Variable | Default |
   | --- | --- |
   | `DB_HOST` | `localhost` |
   | `DB_PORT` | `3306` |
   | `DB_USER` | `root` |
   | `DB_PASSWORD` | `""` |
   | `DB_NAME` | `maverick_bank` |
   | `JWT_SECRET` | `maverick_bank_jwt_secret_key_change_in_production` |
   | `JWT_EXPIRY_MINUTES` | `480` |

3. **Initialize and seed the MySQL database:**

   Ensure your MySQL server is running, then run:

   ```bash
   python db/seed.py
   ```

   This creates the `maverick_bank` database from `db/schema.sql` and seeds roles, account types, transaction types, branches, loan types, sample users, accounts, loans, and beneficiaries. Default seeded staff credentials printed by the script:
   - **Admin:** `admin@maverickbank.com` / `Admin@123`
   - **Employee:** `employee@maverickbank.com` / `Employee@123`

## Running the Application

```bash
python main.py
```

## Running Tests

Run the `pytest` unit test suite (located under `tests/`):

```bash
pytest
```
