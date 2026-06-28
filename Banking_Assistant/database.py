# database.py
import sqlite3
from datetime import datetime

DB_FILE = "banking_system.db"

def init_db():
    # ... (copy content of init_db function from notebook here) ...
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    # CREATE TABLES
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT,
        phone TEXT
    );
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS accounts (
        account_id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        account_number TEXT UNIQUE NOT NULL,
        balance REAL NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    );
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        transaction_id TEXT PRIMARY KEY,
        account_id TEXT NOT NULL,
        transaction_type TEXT NOT NULL CHECK(transaction_type IN ('debit', 'credit')),
        amount REAL NOT NULL,
        description TEXT,
        transaction_timestamp TEXT NOT NULL,
        FOREIGN KEY (account_id) REFERENCES accounts(account_id)
    );
    """)
    # INSERT SAMPLE DATA
    customers_data = [
        ("C1", "Aarav Sharma", "aarav@example.com", "9876543210"),
        ("C2", "Rahul Verma", "rahul@example.com", "9876501234"),
        ("C3", "Priya Mehta", "priya@example.com", "9876512345"),
        ("C4", "Neha Kapoor", "neha@example.com", "9876523456"),
        ("C5", "Rohan Singh", "rohan@example.com", "9876534567"),
        ("C6", "Ananya Gupta", "ananya@example.com", "9876545678")
    ]

    accounts_data = [
        ("A1", "C1", "ACC1001", 48300.00),
        ("A2", "C2", "ACC1002", 28300.00),
        ("A3", "C3", "ACC1003", 43500.00),
        ("A4", "C4", "ACC1004", 0.00),
        ("A5", "C5", "ACC1005", 55300.00),
        ("A6", "C6", "ACC1006", 36500.00)
    ]

    transactions_data = [
        ("T1", "A1", "credit", 50000.00, "Salary credited", "2026-05-01 10:00:00"),
        ("T2", "A1", "debit", 2500.00, "Online shopping", "2026-05-02 14:30:00"),
        ("T3", "A1", "debit", 1200.00, "Electricity bill", "2026-05-03 09:15:00"),
        ("T4", "A1", "credit", 5000.00, "Refund received", "2026-05-04 16:45:00"),
        ("T5", "A1", "debit", 3000.00, "Restaurant", "2026-05-05 20:10:00"),
        ("T6", "A2", "credit", 30000.00, "Salary credited", "2026-05-01 10:10:00"),
        ("T7", "A2", "debit", 1500.00, "Mobile recharge", "2026-05-03 12:00:00"),
        ("T8", "A2", "debit", 2200.00, "Groceries", "2026-05-04 18:20:00"),
        ("T9", "A2", "credit", 2000.00, "Cashback", "2026-05-05 11:00:00"),
        ("T10", "A3", "credit", 45000.00, "Salary credited", "2026-05-01 10:20:00"),
        ("T11", "A3", "debit", 2200.00, "Grocery purchase", "2026-05-04 18:30:00"),
        ("T12", "A3", "debit", 1500.00, "Uber rides", "2026-05-05 09:00:00"),
        ("T13", "A3", "credit", 3000.00, "Freelance payment", "2026-05-06 13:15:00"),
        ("T14", "A3", "debit", 800.00, "Coffee shop", "2026-05-06 18:45:00"),
        ("T15", "A5", "credit", 60000.00, "Salary credited", "2026-05-01 09:30:00"),
        ("T16", "A5", "debit", 5000.00, "Flight booking", "2026-05-02 08:45:00"),
        ("T17", "A5", "debit", 2500.00, "Hotel booking", "2026-05-03 21:10:00"),
        ("T18", "A5", "credit", 4000.00, "Bonus", "2026-05-05 10:00:00"),
        ("T19", "A5", "debit", 1200.00, "Fuel", "2026-05-06 08:30:00"),
        ("T20", "A6", "credit", 40000.00, "Salary credited", "2026-05-01 10:50:00"),
        ("T21", "A6", "debit", 3000.00, "Shopping", "2026-05-05 17:10:00"),
        ("T22", "A6", "debit", 2000.00, "Gym membership", "2026-05-06 07:30:00"),
        ("T23", "A6", "credit", 1500.00, "Cashback", "2026-05-06 14:00:00")
    ]
    cursor.executemany("""
    INSERT OR IGNORE INTO customers
    (customer_id, name, email, phone)
    VALUES (?, ?, ?, ?);
    """, customers_data)

    cursor.executemany("""
    INSERT OR IGNORE INTO accounts
    (account_id, customer_id, account_number, balance)
    VALUES (?, ?, ?, ?);
    """, accounts_data)

    cursor.executemany("""
    INSERT OR IGNORE INTO transactions
    (transaction_id, account_id, transaction_type, amount, description, transaction_timestamp)
    VALUES (?, ?, ?, ?, ?, ?);
    """, transactions_data)
    conn.commit()
    conn.close()

def sql_query(query):
    # ... (copy content of sql_query function from notebook here) ...
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(query)
    result = cursor.fetchall()
    conn.close()
    return result