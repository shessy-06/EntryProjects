import sqlite3
conn = sqlite3.connect('try.db')
cursor = conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON")

# Create account table 
cursor.execute('''
    CREATE TABLE IF NOT EXISTS account(
        account_no INTEGER PRIMARY KEY,
        acc_holder_name VARCHAR(100),
        balance REAL,
        CHECK(length(account_no) = 10) -- must be 10 digits
    )
''')

#create transactions table
cursor.execute('''      
    CREATE TABLE IF NOT EXISTS transactions(
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        account_no INTEGER NOT NULL,
        transaction_type VARCHAR(10),
        balance REAL,
        FOREIGN KEY(account_no) REFERENCES account(account_no))
''')

# Create users table 
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username VARCHAR(50) UNIQUE NOT NULL,
        password VARCHAR(50) NOT NULL,
        role TEXT CHECK(role IN ('admin', 'customer')) NOT NULL,
        account_no INTEGER,
        FOREIGN KEY(account_no) REFERENCES account(account_no)
    )
''')

# Insert admin value
cursor.execute('''
    INSERT OR IGNORE INTO users(username, password, role)
    VALUES(?, ?, ?)
''', ('admin', 'admin123', 'admin'))

conn.commit()
conn.close()

print("Database 'try.db' created successfully with tables: account, transactions, users")



#create admin login function
def admin_login():
    username=input("Enter username: ")
    password=input("Enter password: ")
    conn=sqlite3.connect("try.db")
    cursor=conn.cursor()
    cursor.execute('''
                    SELECT * FROM users WHERE username=? AND password=? AND role='admin'
''', (username, password))
    result= cursor.fetchone() 
    conn.close()
    if result:
        print("Admin Login successful.")
        return True
    else:
        print("Invalid username or password.")
        return False
    

    
#customer registration function
def customer_register():
    username = input("Choose a username: ")
    password = input("Choose a password: ")
    account_no = input("Enter your 10-digit account number (given by bank): ")

    conn = sqlite3.connect("try.db")
    cursor = conn.cursor()

    
    cursor.execute("SELECT * FROM account WHERE account_no=?", (account_no,))
    account = cursor.fetchone()
    if not account:
        print(" Account number not found. Please contact admin to create your account first.")
        conn.close()
        return

    
    cursor.execute("SELECT * FROM users WHERE account_no=?", (account_no,))
    if cursor.fetchone():
        print(" This account is already registered with a username.")
        conn.close()
        return

    try:
        cursor.execute('''
            INSERT INTO users(username, password, role, account_no) VALUES(?,?,?,?)
        ''', (username, password, 'customer', account_no))
        conn.commit()
        print(" Customer registered successfully.")
    except sqlite3.IntegrityError:
        print(" Username already exists. Choose another one.")

    conn.close()

 

#customer login function  
def customer_login():
    username = input("Enter username: ")
    password = input("Enter password: ")
    conn = sqlite3.connect("try.db")
    cursor = conn.cursor()
    cursor.execute('''
        SELECT account_no FROM users WHERE username=? AND password=? AND role='customer'
    ''', (username, password))
    result = cursor.fetchone()
    conn.close()
    if result:
        print(" Customer Login successful.")
        return result[0]  # returns account_no
    else:
        print(" Invalid customer credentials.")
        return None

def create_account():
    conn = sqlite3.connect("try.db")
    cursor = conn.cursor()

   
    account_no = input("Enter 10-digit account number: ")
    if len(account_no) != 10 or not account_no.isdigit():
        print(" Account number must be exactly 10 digits.")
        conn.close()
        return

    acc_holder_name = input("Enter account holder name: ")
    balance = 1000.0  # Default balance

    try:
        cursor.execute('''
            INSERT INTO account(account_no, acc_holder_name, balance) 
            VALUES (?, ?, ?)
        ''', (account_no, acc_holder_name, balance))
    except sqlite3.IntegrityError:
        print(" Account number already exists.")
        conn.close()
        return

    conn.commit()
    conn.close()
    print(f" Account {account_no} created successfully for {acc_holder_name}.")


   

     

# deposit
def deposit(account_no, amount):
    conn = sqlite3.connect('try.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE account SET balance = balance + ? WHERE account_no = ?", (amount, account_no))
    cursor.execute("""INSERT INTO transactions(date, account_no, transaction_type, balance) 
                      VALUES(CURRENT_TIMESTAMP, ?, 'Deposit', ?)""", (account_no, amount))
    conn.commit()
    conn.close()
    print(f"Deposited {amount} to account {account_no} successfully.")


# withdraw
def withdraw(account_no, amount):
    conn = sqlite3.connect('try.db')
    cursor = conn.cursor()
    cursor.execute("SELECT balance FROM account WHERE account_no=?", (account_no,))
    result = cursor.fetchone()

    if not result:
        print("Account not found.")
        conn.close()
        return

    balance = result[0]
    if amount > balance:
        print("Insufficient balance for withdrawal.")
    else:
        cursor.execute("UPDATE account SET balance = balance - ? WHERE account_no = ?", (amount, account_no))
        cursor.execute("""INSERT INTO transactions(date, account_no, transaction_type, balance) 
                          VALUES(CURRENT_TIMESTAMP, ?, 'Withdraw', ?)""", (account_no, amount))
        conn.commit()
        print(f"Withdrew {amount} from account {account_no} successfully.")
    conn.close()


# view balance
def view_balance(account_no):
    conn = sqlite3.connect('try.db')
    cursor = conn.cursor()
    cursor.execute("SELECT balance FROM account WHERE account_no = ?", (account_no,))
    result = cursor.fetchone()
    conn.close()
    if result:
        print(f"Balance for account {account_no} is {result[0]}.")
    else:
        print("Account not found.")


#view transaction history
def view_transaction_history(account_no):
    conn = sqlite3.connect('try.db')
    cursor = conn.cursor()
    cursor.execute('''
                    SELECT * FROM transactions WHERE account_no = ?
''', (account_no,))
    transactions = cursor.fetchall()
    conn.close()
    if transactions:
        print("Transaction History:")
        for transaction in transactions:
            print(transaction)
    else:
        print("No transactions found for this account.")

def delete_account(account_no):
    conn = sqlite3.connect('try.db')
    cursor = conn.cursor()
    cursor.execute('''
                    DELETE FROM users WHERE account_no = ?
''', (account_no,))
    conn.commit()
    conn.close()
    print(f"Account {account_no} deleted successfully.")

# update account
def update_account(account_no, new_acc_holder_name, new_balance):
    conn = sqlite3.connect('try.db')
    cursor = conn.cursor()
    cursor.execute("""UPDATE account SET acc_holder_name = ?, balance = ? 
                      WHERE account_no = ?""", (new_acc_holder_name, new_balance, account_no))
    if cursor.rowcount == 0:
        print("Account not found.")
    else:
        print(f"Account {account_no} updated successfully.")
    conn.commit()
    conn.close()

def admin_menu():
    while True:
        print("__Admin Menu__")
        print("1. Create Account")
        print("2. View Account")
        print("3. Update Account")
        print("4. Delete Account")
        print("5. Exit")
        choice = input("Enter your choice: ")
        if choice == '1':
            create_account()
        elif choice == '2':
            account_no = int(input("Enter account number to view: "))
            view_balance(account_no)
            view_transaction_history(account_no)
        elif choice == '3':
            account_no = int(input("Enter account number to update: "))
            new_acc_holder_name = input("Enter new account holder name: ")
            new_balance = float(input("Enter new balance: "))
            update_account(account_no, new_acc_holder_name, new_balance)
        elif choice == '4':
            account_no = int(input("Enter account number to delete: "))
            delete_account(account_no)
        elif choice == '5':
            print("Exiting admin menu.")
            break
        else:
            print("Invalid choice. Please try again.")

def customer_menu(acc_no):
    while True:
        print("__Customer Menu__:")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. View Balance")
        print("4. View Transaction History")
        print("5. Exit")
        choice = input("Enter your choice: ")
        if choice == '1':
            account_no = int(input("Enter account number: "))
            amount = float(input("Enter amount to deposit: "))
            deposit(account_no, amount)

        elif choice == '2':
            account_no = int(input("Enter account number: "))
            amount = float(input("Enter amount to withdraw: "))
            withdraw(account_no, amount)

        elif choice == '3':
            account_no = int(input("Enter account number: "))
            view_balance(account_no)
        elif choice == '4':
            account_no = int(input("Enter account number: "))
            view_transaction_history(account_no)
        elif choice == '5':
            print("Exiting customer menu.")
            break
        else:
            print("Invalid choice. Please try again.")

def main():
    while True:
        print("\n_______Banking Management System ______")
        print("1. Login")
        print("2. Register (Customer only)")
        print("3. Exit")
        choice = input("Enter choice: ")

        # Login
        if choice == '1':
            print("\n______Select Role to Login____")
            print("1. Admin")
            print("2. Customer")
            role_choice = input("Enter choice: ")

            if role_choice == '1':
                if admin_login():
                    admin_menu()

            elif role_choice == '2':
                acc_no = customer_login()
                if acc_no:
                    customer_menu(acc_no)
            else:
                print("Invalid role choice.")

        # Register (only customer)
        elif choice == '2':
            customer_register()

        #Exit
        elif choice == '3':
            print("Exiting system. Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")



main()                           
