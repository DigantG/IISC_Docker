# tools.py
import sqlite3
from datetime import datetime
import uuid
from langchain_core.tools import StructuredTool
from database import DB_FILE # Import DB_FILE from database.py

def check_account_balance(customer_id: str):
    # ... (copy content of check_account_balance function from notebook here) ...
    conn = None
    try:
        print(f"Tool: check_account_balance invoked with customer_id: {customer_id}")
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT a.account_number, a.balance
            FROM accounts a
            JOIN customers c ON a.customer_id = c.customer_id
            WHERE c.customer_id = ?
            """,
            (customer_id,)
        )
        result = cursor.fetchone()

        if result:
            account_number, balance = result
            output = f"Account Number: {account_number}, Current Balance: ₹{balance:,.2f}"
        else:
            output = f"No account found for customer ID: {customer_id}"

        print(f"Tool Output: {output}")
        return output

    except Exception as e:
        error_message = f"An error occurred while checking account balance: {e}"
        print(f"Tool Error: {error_message}")
        return error_message
    finally:
        if conn:
            conn.close()

check_account_balance_tool = StructuredTool.from_function(
    name="check_account_balance",
    description="Tool to check the current balance of a customer's account using their customer ID.",
    func=check_account_balance,
)

def view_transactions(customer_id: str, limit: int = 10):
    # ... (copy content of view_transactions function from notebook here) ...
    conn = None
    try:
        print(f"Tool: view_transactions invoked with customer_id: {customer_id}, limit: {limit}")
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # Validate if customer_id exists
        cursor.execute("SELECT customer_id FROM customers WHERE customer_id = ?", (customer_id,))
        if not cursor.fetchone():
            output = f"Error: Customer ID {customer_id} not found."
            print(f"Tool Output: {output}")
            return output

        cursor.execute(
            """
            SELECT
                t.transaction_timestamp,
                t.transaction_type,
                t.amount,
                t.description
            FROM transactions t
            JOIN accounts a ON t.account_id = a.account_id
            WHERE a.customer_id = ?
            ORDER BY t.transaction_timestamp DESC
            LIMIT ?
            """,
            (customer_id, limit)
        )
        results = cursor.fetchall()

        if not results:
            output = f"No transactions found for customer ID: {customer_id}"
        else:
            headers = ["Timestamp", "Type", "Amount", "Description"]
            table_rows = []
            table_rows.append(f"{headers[0]:<20} {headers[1]:<10} {headers[2]:<10} {headers[3]:<30}")
            table_rows.append("-" * 70)
            for row in results:
                table_rows.append(f"{row[0]:<20} {row[1]:<10} {row[2]:<10.2f} {row[3]:<30}")
            output = "\n".join(table_rows)

        print(f"Tool Output:\n{output}")
        return output

    except Exception as e:
        error_message = f"An error occurred while viewing transactions: {e}"
        print(f"Tool Error: {error_message}")
        return error_message
    finally:
        if conn:
            conn.close()

view_transactions_tool = StructuredTool.from_function(
    name="view_transactions",
    description="Tool to view recent transaction history for a customer using their customer ID and an optional limit.",
    func=view_transactions,
)

def filter_transactions(customer_id: str, transaction_type: str, limit: int = 10):
    # ... (copy content of filter_transactions function from notebook here) ...
    conn = None
    try:
        print(f"Tool: filter_transactions invoked with customer_id: {customer_id}, type: {transaction_type}, limit: {limit}")
        transaction_type = transaction_type.lower()
        if transaction_type not in ['debit', 'credit']:
            output = f"Error: Invalid transaction type '{transaction_type}'. Must be 'debit' or 'credit'."
            print(f"Tool Output: {output}")
            return output

        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # Validate if customer_id exists
        cursor.execute("SELECT customer_id FROM customers WHERE customer_id = ?", (customer_id,))
        if not cursor.fetchone():
            output = f"Error: Customer ID {customer_id} not found."
            print(f"Tool Output: {output}")
            return output

        cursor.execute(
            """
            SELECT
                t.transaction_timestamp,
                t.transaction_type,
                t.amount,
                t.description
            FROM transactions t
            JOIN accounts a ON t.account_id = a.account_id
            WHERE a.customer_id = ? AND t.transaction_type = ?
            ORDER BY t.transaction_timestamp DESC
            LIMIT ?
            """,
            (customer_id, transaction_type, limit)
        )
        results = cursor.fetchall()

        if not results:
            output = f"No {transaction_type} transactions found for customer ID: {customer_id}"
        else:
            headers = ["Timestamp", "Type", "Amount", "Description"]
            table_rows = []
            table_rows.append(f"{headers[0]:<20} {headers[1]:<10} {headers[2]:<10} {headers[3]:<30}")
            table_rows.append("-" * 70)
            for row in results:
                table_rows.append(f"{row[0]:<20} {row[1]:<10} {row[2]:<10.2f} {row[3]:<30}")
            output = "\n".join(table_rows)

        print(f"Tool Output:\n{output}")
        return output

    except Exception as e:
        error_message = f"An error occurred while filtering transactions: {e}"
        print(f"Tool Error: {error_message}")
        return error_message
    finally:
        if conn:
            conn.close()

filter_transactions_tool = StructuredTool.from_function(
    name="filter_transactions",
    description="Tool to retrieve filtered transaction history (debit or credit) for a customer using their customer ID.",
    func=filter_transactions,
)

def transfer_money(sender_customer_id: str, receiver_account_number: str, amount: float):
    # ... (copy content of transfer_money function from notebook here) ...
    if amount <= 0:
        output = "Error: Transfer amount must be greater than zero."
        print(f"Tool Output: {output}")
        return output

    conn = None
    try:
        print(f"Tool: transfer_money invoked: Sender: {sender_customer_id}, Receiver: {receiver_account_number}, Amount: {amount}")
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # Check sender account
        cursor.execute("SELECT account_id, balance FROM accounts WHERE customer_id = ?", (sender_customer_id,))
        sender_account = cursor.fetchone()
        if not sender_account:
            output = f"Error: Sender customer ID {sender_customer_id} not found."
            print(f"Tool Output: {output}")
            return output
        sender_account_id, sender_balance = sender_account

        # Check receiver account
        cursor.execute("SELECT account_id FROM accounts WHERE account_number = ?", (receiver_account_number,))
        receiver_account = cursor.fetchone()
        if not receiver_account:
            output = f"Error: Receiver account number {receiver_account_number} not found."
            print(f"Tool Output: {output}")
            return output
        receiver_account_id = receiver_account[0]

        # Check sufficient balance
        if sender_balance < amount:
            output = f"Error: Insufficient balance. Current balance is ₹{sender_balance:,.2f}"
            print(f"Tool Output: {output}")
            return output

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Transaction logic
        cursor.execute("UPDATE accounts SET balance = balance - ? WHERE account_id = ?", (amount, sender_account_id))
        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE account_id = ?", (amount, receiver_account_id))

        # Insert transaction records
        cursor.execute(
            "INSERT INTO transactions (transaction_id, account_id, transaction_type, amount, description, transaction_timestamp) VALUES (?, ?, 'debit', ?, ?, ?)",
            (f"TXN-{uuid.uuid4().hex[:8]}", sender_account_id, amount, f"Transfer to {receiver_account_number}", timestamp)
        )
        cursor.execute(
            "INSERT INTO transactions (transaction_id, account_id, transaction_type, amount, description, transaction_timestamp) VALUES (?, ?, 'credit', ?, ?, ?)",
            (f"TXN-{uuid.uuid4().hex[:8]}", receiver_account_id, amount, f"Transfer from {sender_customer_id}", timestamp)
        )

        conn.commit()
        output = f"Successfully transferred ₹{amount:,.2f} to account {receiver_account_number}."
        print(f"Tool Output: {output}")
        return output
    except Exception as e:
        if conn:
            conn.rollback()
        error_message = f"An error occurred during transfer: {e}"
        print(f"Tool Error: {error_message}")
        return error_message
    finally:
        if conn:
            conn.close()

transfer_money_tool = StructuredTool.from_function(
    name="transfer_money",
    description="Tool to transfer money from a sender's customer ID to a receiver's account number.",
    func=transfer_money,
)

def generate_mini_statement(customer_id: str, limit: int = 5):
    # ... (copy content of generate_mini_statement function from notebook here) ...
    conn = None
    try:
        print(f"Tool: generate_mini_statement invoked for customer_id: {customer_id}, limit: {limit}")
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # Validate if customer_id exists
        cursor.execute("SELECT name FROM customers WHERE customer_id = ?", (customer_id,))
        customer = cursor.fetchone()
        if not customer:
            output = f"Error: Customer ID {customer_id} not found."
            print(f"Tool Output: {output}")
            return output

        # Fetch account details
        cursor.execute("SELECT account_id, account_number, balance FROM accounts WHERE customer_id = ?", (customer_id,))
        account = cursor.fetchone()
        if not account:
            output = f"Error: Account not found for customer {customer_id}."
            print(f"Tool Output: {output}")
            return output

        account_id, account_number, current_balance = account
        masked_account = "XXXX" + account_number[-4:] if len(account_number) >= 4 else "XXXX" + account_number

        # Fetch latest transactions
        cursor.execute(
            """
            SELECT transaction_timestamp, transaction_type, amount, description
            FROM transactions
            WHERE account_id = ?
            ORDER BY transaction_timestamp DESC
            LIMIT ?
            """,
            (account_id, limit)
        )
        transactions = cursor.fetchall()

        if not transactions:
            output = f"No transactions found for customer ID: {customer_id}"
            print(f"Tool Output: {output}")
            return output

        # Format the output into a structured mini statement
        timestamp_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = []
        lines.append("=" * 60)
        lines.append(f"                   MINI STATEMENT                   ")
        lines.append("=" * 60)
        lines.append(f"Customer Name  : {customer[0]}")
        lines.append(f"Account Number : {masked_account}")
        lines.append(f"Generated On   : {timestamp_now}")
        lines.append("-" * 60)
        lines.append(f"{'Date/Time':<20} | {'Type':<6} | {'Amount':<10} | {'Description'}")
        lines.append("-" * 60)

        # Assuming running balance display is complex without full history, just showing transactions
        for txn in transactions:
            lines.append(f"{txn[0]:<20} | {txn[1]:<6} | ₹{txn[2]:<9.2f} | {txn[3]}")

        lines.append("-" * 60)
        lines.append(f"Current Balance: ₹{current_balance:,.2f}")
        lines.append("=" * 60)

        output = "\n".join(lines)
        print(f"Tool Output:\n{output}")
        return output

    except Exception as e:
        error_message = f"An error occurred while generating mini statement: {e}"
        print(f"Tool Error: {error_message}")
        return error_message
    finally:
        if conn:
            conn.close()

generate_mini_statement_tool = StructuredTool.from_function(
    name="generate_mini_statement",
    description="Tool to generate a mini statement for a customer using their customer ID. Optionally limits the number of transactions shown.",
    func=generate_mini_statement,
)

tools = [
    check_account_balance_tool,
    view_transactions_tool,
    filter_transactions_tool,
    transfer_money_tool,
    generate_mini_statement_tool
]