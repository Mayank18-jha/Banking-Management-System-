import sqlite3
import os
from datetime import datetime

DB_DIR = "database"
DB_PATH = os.path.join(DB_DIR, "bank.db")
os.makedirs(DB_DIR, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Create tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    balance REAL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER,
    type TEXT,
    amount REAL,
    date TEXT,
    FOREIGN KEY (account_id) REFERENCES accounts(id)
)
""")

conn.commit()

def create_account():
    name = input("Account holder name: ")
    cursor.execute("INSERT INTO accounts (name) VALUES (?)", (name,))
    conn.commit()
    print("✅ Account created")

def deposit():
    acc_id = int(input("Account ID: "))
    amount = float(input("Deposit amount: "))

    cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, acc_id))
    cursor.execute("""
        INSERT INTO transactions (account_id, type, amount, date)
        VALUES (?, 'DEPOSIT', ?, ?)
    """, (acc_id, amount, datetime.now()))

    conn.commit()
    print("💰 Deposit successful")

def withdraw():
    acc_id = int(input("Account ID: "))
    amount = float(input("Withdraw amount: "))

    cursor.execute("SELECT balance FROM accounts WHERE id = ?", (acc_id,))
    balance = cursor.fetchone()

    if balance and balance[0] >= amount:
        cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, acc_id))
        cursor.execute("""
            INSERT INTO transactions (account_id, type, amount, date)
            VALUES (?, 'WITHDRAW', ?, ?)
        """, (acc_id, amount, datetime.now()))
        conn.commit()
        print("💸 Withdrawal successful")
    else:
        print("❌ Insufficient balance")

def view_accounts():
    cursor.execute("SELECT * FROM accounts")
    rows = cursor.fetchall()

    print("\nID | Name | Balance")
    print("-" * 30)
    for row in rows:
        print(row)

def transaction_history():
    acc_id = int(input("Account ID: "))
    cursor.execute("""
    SELECT type, amount, date FROM transactions
    WHERE account_id = ?
    """, (acc_id,))
    rows = cursor.fetchall()

    print("\nType | Amount | Date")
    print("-" * 40)
    for row in rows:
        print(row)

def menu():
    while True:
        print("""
====== Banking Management System ======
1. Create Account
2. Deposit
3. Withdraw
4. View Accounts
5. Transaction History
6. Exit
""")
        choice = input("Enter choice: ")

        if choice == "1":
            create_account()
        elif choice == "2":
            deposit()
        elif choice == "3":
            withdraw()
        elif choice == "4":
            view_accounts()
        elif choice == "5":
            transaction_history()
        elif choice == "6":
            print("👋 Exiting banking system")
            break
        else:
            print("❌ Invalid choice")

menu()
conn.close()
