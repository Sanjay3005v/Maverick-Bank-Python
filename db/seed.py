import os
import sys
import mysql.connector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from utils.auth import hash_password


def get_bare_connection():
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD
    )


def run_schema(conn):
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r") as f:
        sql = f.read()
    cursor = conn.cursor()
    for statement in sql.split(";"):
        stmt = statement.strip()
        if stmt:
            cursor.execute(stmt)
    conn.commit()
    cursor.close()


def seed_data(conn):
    cursor = conn.cursor()

    cursor.execute("USE maverick_bank")

    roles = ["Admin", "Employee", "Customer"]
    for role in roles:
        cursor.execute(
            "INSERT IGNORE INTO Roles (RoleName) VALUES (%s)",
            (role,)
        )

    account_types = ["Savings", "Current"]
    for at in account_types:
        cursor.execute(
            "INSERT IGNORE INTO AccountTypes (TypeName) VALUES (%s)",
            (at,)
        )

    transaction_types = ["Deposit", "Withdrawal", "Transfer"]
    for tt in transaction_types:
        cursor.execute(
            "INSERT IGNORE INTO TransactionTypes (TypeName) VALUES (%s)",
            (tt,)
        )

    # Seed multiple branches
    branches = [
        ("MaverickBank Main Branch", "MVRK0001001", "12 Finance Street", "Mumbai", "Maharashtra", "400001", "9000000001"),
        ("MaverickBank Delhi Branch", "MVRK0001002", "24 Nehru Place", "Delhi", "Delhi", "110019", "9000000003"),
        ("MaverickBank Bangalore Branch", "MVRK0001003", "56 MG Road", "Bangalore", "Karnataka", "560001", "9000000004")
    ]
    for br in branches:
        cursor.execute(
            """INSERT IGNORE INTO Branches
               (BranchName, IFSCCode, AddressLine1, City, State, Pincode, PhoneNumber)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            br
        )

    loan_types = [
        ("Home Loan", 8.50, 100000, 10000000, 12, 360),
        ("Personal Loan", 12.00, 10000, 500000, 6, 60),
        ("Car Loan", 9.50, 50000, 2000000, 12, 84),
        ("Education Loan", 7.00, 50000, 5000000, 12, 120),
    ]
    for lt in loan_types:
        cursor.execute(
            """INSERT IGNORE INTO LoanTypes
               (LoanName, InterestRate, MinimumAmount, MaximumAmount, MinimumTenureMonths, MaximumTenureMonths)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            lt
        )

    # Resolve roles
    cursor.execute("SELECT RoleId FROM Roles WHERE RoleName = 'Admin'")
    admin_role_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT RoleId FROM Roles WHERE RoleName = 'Employee'")
    emp_role_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT RoleId FROM Roles WHERE RoleName = 'Customer'")
    cust_role_id = cursor.fetchone()[0]

    # Admin
    admin_hash = hash_password("Admin@123")
    cursor.execute(
        """INSERT IGNORE INTO Users
           (RoleId, FirstName, LastName, Email, PhoneNumber, PasswordHash, Gender,
            DateOfBirth, AadhaarNumber, PANNumber, AddressLine1, City, State, Pincode, IsActive)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (admin_role_id, "System", "Admin", "admin@maverickbank.com", "9000000000",
         admin_hash, "Male", "1985-01-01", "000000000001", "ADMIN0001A",
         "1 Admin Lane", "Mumbai", "Maharashtra", "400001", 1)
    )

    # Employee
    emp_hash = hash_password("Employee@123")
    cursor.execute(
        """INSERT IGNORE INTO Users
           (RoleId, FirstName, LastName, Email, PhoneNumber, PasswordHash, Gender,
            DateOfBirth, AadhaarNumber, PANNumber, AddressLine1, City, State, Pincode, IsActive)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (emp_role_id, "Test", "Employee", "employee@maverickbank.com", "9000000002",
         emp_hash, "Female", "1992-06-15", "000000000002", "EMPLO0002B",
         "2 Employee Ave", "Mumbai", "Maharashtra", "400001", 1)
    )

    # Test Users
    cust_hash = hash_password("Customer@123")
    
    # Test User 1
    cursor.execute(
        """INSERT IGNORE INTO Users
           (RoleId, FirstName, LastName, Email, PhoneNumber, PasswordHash, Gender,
            DateOfBirth, AadhaarNumber, PANNumber, AddressLine1, City, State, Pincode, IsActive)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (cust_role_id, "test", "one", "test1@maverickbank.com", "9999999901",
         cust_hash, "Male", "1995-03-10", "111111111111", "TESTP00001",
         "101 Test Garden", "Mumbai", "Maharashtra", "400001", 1)
    )
    
    # Test User 2
    cursor.execute(
        """INSERT IGNORE INTO Users
           (RoleId, FirstName, LastName, Email, PhoneNumber, PasswordHash, Gender,
            DateOfBirth, AadhaarNumber, PANNumber, AddressLine1, City, State, Pincode, IsActive)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (cust_role_id, "test", "two", "test2@maverickbank.com", "9999999902",
         cust_hash, "Female", "1997-08-20", "222222222222", "TESTP00002",
         "202 Test Heights", "Delhi", "Delhi", "110019", 1)
    )

    # Fetch User IDs
    cursor.execute("SELECT UserId FROM Users WHERE Email = 'admin@maverickbank.com'")
    admin_user_id = cursor.fetchone()[0]

    cursor.execute("SELECT UserId FROM Users WHERE Email = 'test1@maverickbank.com'")
    user1_id = cursor.fetchone()[0]

    cursor.execute("SELECT UserId FROM Users WHERE Email = 'test2@maverickbank.com'")
    user2_id = cursor.fetchone()[0]

    # Resolve Branch IDs
    cursor.execute("SELECT BranchId FROM Branches WHERE IFSCCode = 'MVRK0001001'")
    branch1_id = cursor.fetchone()[0]

    cursor.execute("SELECT BranchId FROM Branches WHERE IFSCCode = 'MVRK0001002'")
    branch2_id = cursor.fetchone()[0]

    # Resolve Account Type IDs
    cursor.execute("SELECT AccountTypeId FROM AccountTypes WHERE TypeName = 'Savings'")
    savings_type_id = cursor.fetchone()[0]

    cursor.execute("SELECT AccountTypeId FROM AccountTypes WHERE TypeName = 'Current'")
    current_type_id = cursor.fetchone()[0]

    # Seed Accounts
    # User 1 Savings
    cursor.execute(
        """INSERT IGNORE INTO Accounts (UserId, BranchId, AccountTypeId, AccountNumber, Balance, Status)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (user1_id, branch1_id, savings_type_id, "ACT99901", 50000.00, "Active")
    )
    
    # User 1 Current
    cursor.execute(
        """INSERT IGNORE INTO Accounts (UserId, BranchId, AccountTypeId, AccountNumber, Balance, Status)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (user1_id, branch1_id, current_type_id, "ACT99902", 100000.00, "Active")
    )

    # User 2 Savings
    cursor.execute(
        """INSERT IGNORE INTO Accounts (UserId, BranchId, AccountTypeId, AccountNumber, Balance, Status)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (user2_id, branch2_id, savings_type_id, "ACT99903", 30000.00, "Active")
    )

    # Fetch Account IDs
    cursor.execute("SELECT AccountId FROM Accounts WHERE AccountNumber = 'ACT99901'")
    acct1_id = cursor.fetchone()[0]

    cursor.execute("SELECT AccountId FROM Accounts WHERE AccountNumber = 'ACT99903'")
    acct3_id = cursor.fetchone()[0]

    # Seed Loans
    cursor.execute("SELECT LoanTypeId FROM LoanTypes WHERE LoanName = 'Car Loan'")
    car_loan_id = cursor.fetchone()[0]

    cursor.execute("SELECT LoanTypeId FROM LoanTypes WHERE LoanName = 'Personal Loan'")
    personal_loan_id = cursor.fetchone()[0]

    cursor.execute("SELECT LoanTypeId FROM LoanTypes WHERE LoanName = 'Home Loan'")
    home_loan_id = cursor.fetchone()[0]

    # Insert Loan Applications (to satisfy FK constraints in Loans)
    # App 1 (Car Loan for User 1)
    cursor.execute(
        """INSERT IGNORE INTO LoanApplications (LoanApplicationId, UserId, LoanTypeId, RequestedAmount, TenureMonths, Purpose, MonthlyIncome, ApplicationStatus, ReviewedBy, ReviewedDate)
           VALUES (1, %s, %s, 80000.00, 36, 'Car purchase', 45000.00, 'Approved', %s, NOW())""",
        (user1_id, car_loan_id, admin_user_id)
    )
    
    # App 2 (Personal Loan for User 1)
    cursor.execute(
        """INSERT IGNORE INTO LoanApplications (LoanApplicationId, UserId, LoanTypeId, RequestedAmount, TenureMonths, Purpose, MonthlyIncome, ApplicationStatus, ReviewedBy, ReviewedDate)
           VALUES (2, %s, %s, 20000.00, 12, 'Medical bills', 45000.00, 'Approved', %s, NOW())""",
        (user1_id, personal_loan_id, admin_user_id)
    )

    # App 3 (Home Loan for User 2)
    cursor.execute(
        """INSERT IGNORE INTO LoanApplications (LoanApplicationId, UserId, LoanTypeId, RequestedAmount, TenureMonths, Purpose, MonthlyIncome, ApplicationStatus, ReviewedBy, ReviewedDate)
           VALUES (3, %s, %s, 200000.00, 60, 'Home renovation', 60000.00, 'Approved', %s, NOW())""",
        (user2_id, home_loan_id, admin_user_id)
    )

    # Insert Loans
    cursor.execute(
        """INSERT IGNORE INTO Loans (LoanId, LoanApplicationId, AccountId, ApprovedAmount, InterestRate, TenureMonths, EMIAmount, OutstandingAmount, StartDate, EndDate, LoanStatus)
           VALUES (1, 1, %s, 80000.00, 9.50, 36, 2500.00, 80000.00, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 36 MONTH), 'Active')""",
        (acct1_id,)
    )

    cursor.execute(
        """INSERT IGNORE INTO Loans (LoanId, LoanApplicationId, AccountId, ApprovedAmount, InterestRate, TenureMonths, EMIAmount, OutstandingAmount, StartDate, EndDate, LoanStatus)
           VALUES (2, 2, %s, 20000.00, 12.00, 12, 1800.00, 20000.00, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 12 MONTH), 'Active')""",
        (acct1_id,)
    )

    cursor.execute(
        """INSERT IGNORE INTO Loans (LoanId, LoanApplicationId, AccountId, ApprovedAmount, InterestRate, TenureMonths, EMIAmount, OutstandingAmount, StartDate, EndDate, LoanStatus)
           VALUES (3, 3, %s, 200000.00, 8.50, 60, 5000.00, 200000.00, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 60 MONTH), 'Active')""",
        (acct3_id,)
    )

    # Seed Beneficiaries
    cursor.execute(
        """INSERT IGNORE INTO Beneficiaries (BeneficiaryId, UserId, BeneficiaryName, AccountNumber, BankName, BranchName, IFSCCode, AccountId)
           VALUES (1, %s, 'test two', 'ACT99903', 'MaverickBank', 'MaverickBank Delhi Branch', 'MVRK0001002', %s)""",
        (user1_id, acct3_id)
    )

    cursor.execute(
        """INSERT IGNORE INTO Beneficiaries (BeneficiaryId, UserId, BeneficiaryName, AccountNumber, BankName, BranchName, IFSCCode, AccountId)
           VALUES (2, %s, 'test one', 'ACT99901', 'MaverickBank', 'MaverickBank Main Branch', 'MVRK0001001', %s)""",
        (user2_id, acct1_id)
    )

    conn.commit()
    cursor.close()


def main():
    print("Connecting to MySQL...")
    conn = get_bare_connection()
    print("Running schema...")
    run_schema(conn)
    print("Seeding data...")
    seed_data(conn)
    conn.close()
    print("Done. Database seeded successfully.")
    print("Default accounts:")
    print("  Admin    -> admin@maverickbank.com    / Admin@123")
    print("  Employee -> employee@maverickbank.com / Employee@123")


if __name__ == "__main__":
    main()
