import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# ============================================================
# DATABASE CONNECTION
# ============================================================

conn = sqlite3.connect("bank.db")
cursor = conn.cursor()

# Accounts table
cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_no TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    age INTEGER,
    gender TEXT,
    account_type TEXT,
    phone TEXT,
    email TEXT,
    address TEXT,
    balance REAL DEFAULT 0
)
""")

# Transactions table
cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_no TEXT,
    transaction_type TEXT,
    amount REAL,
    transaction_date TEXT
)
""")

conn.commit()


# ============================================================
# COMMON FUNCTIONS
# ============================================================

def clear_tree(tree):
    for item in tree.get_children():
        tree.delete(item)


def get_account_balance(account_no):
    cursor.execute(
        "SELECT balance FROM accounts WHERE account_no=?",
        (account_no,)
    )
    result = cursor.fetchone()

    if result:
        return result[0]

    return None


# ============================================================
# ACCOUNT MANAGEMENT
# ============================================================

def account_form():

    win = tk.Toplevel(root)
    win.title("Account Management")
    win.geometry("1200x700")
    win.configure(bg="#E8F8F5")

    # ---------------- TITLE ----------------

    tk.Label(
        win,
        text="🏦 ACCOUNT MANAGEMENT",
        font=("Arial", 24, "bold"),
        bg="#117A65",
        fg="white",
        pady=12
    ).pack(fill="x")

    # ---------------- FORM ----------------

    form = tk.Frame(
        win,
        bg="#D1F2EB",
        padx=15,
        pady=15
    )

    form.pack(
        fill="x",
        padx=10,
        pady=10
    )

    fields = [
        "Account No",
        "Name",
        "Age",
        "Gender",
        "Account Type",
        "Phone",
        "Email",
        "Address",
        "Balance"
    ]

    entries = {}

    for i, field in enumerate(fields):

        row = i // 3
        col = (i % 3) * 2

        tk.Label(
            form,
            text=field,
            font=("Arial", 11, "bold"),
            bg="#D1F2EB"
        ).grid(
            row=row,
            column=col,
            padx=8,
            pady=8,
            sticky="w"
        )

        if field == "Gender":

            entry = ttk.Combobox(
                form,
                values=["Male", "Female", "Other"],
                width=20,
                state="readonly"
            )

        elif field == "Account Type":

            entry = ttk.Combobox(
                form,
                values=[
                    "Savings",
                    "Current",
                    "Salary",
                    "Fixed Deposit"
                ],
                width=20,
                state="readonly"
            )

        else:

            entry = tk.Entry(
                form,
                width=22
            )

        entry.grid(
            row=row,
            column=col + 1,
            padx=8,
            pady=8
        )

        entries[field] = entry

    # ========================================================
    # CLEAR FORM
    # ========================================================

    def clear_fields():

        for entry in entries.values():
            entry.delete(0, tk.END)

    # ========================================================
    # ADD ACCOUNT
    # ========================================================

    def add_account():

        values = [
            entries["Account No"].get(),
            entries["Name"].get(),
            entries["Age"].get(),
            entries["Gender"].get(),
            entries["Account Type"].get(),
            entries["Phone"].get(),
            entries["Email"].get(),
            entries["Address"].get(),
            entries["Balance"].get()
        ]

        if values[0] == "" or values[1] == "":
            messagebox.showwarning(
                "Warning",
                "Account Number and Name are required"
            )
            return

        try:

            balance = float(values[8]) if values[8] else 0

            cursor.execute("""
                INSERT INTO accounts
                (
                    account_no,
                    name,
                    age,
                    gender,
                    account_type,
                    phone,
                    email,
                    address,
                    balance
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                values[0],
                values[1],
                values[2],
                values[3],
                values[4],
                values[5],
                values[6],
                values[7],
                balance
            ))

            conn.commit()

            # Record opening deposit
            if balance > 0:

                cursor.execute("""
                    INSERT INTO transactions
                    (
                        account_no,
                        transaction_type,
                        amount,
                        transaction_date
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    values[0],
                    "Opening Balance",
                    balance,
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                ))

                conn.commit()

            messagebox.showinfo(
                "Success",
                "Account created successfully"
            )

            display_accounts()
            clear_fields()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Error",
                "Account Number already exists"
            )

        except ValueError:

            messagebox.showerror(
                "Error",
                "Enter a valid balance"
            )

    # ========================================================
    # DISPLAY ACCOUNTS
    # ========================================================

    def display_accounts():

        clear_tree(tree)

        cursor.execute("""
            SELECT
                id,
                account_no,
                name,
                age,
                gender,
                account_type,
                phone,
                email,
                address,
                balance
            FROM accounts
            ORDER BY id DESC
        """)

        for row in cursor.fetchall():

            tree.insert(
                "",
                "end",
                values=row
            )

    # ========================================================
    # SELECT ACCOUNT
    # ========================================================

    def select_account(event):

        selected = tree.focus()

        if not selected:
            return

        values = tree.item(
            selected,
            "values"
        )

        field_values = values[1:]

        for i, field in enumerate(fields):

            entries[field].delete(
                0,
                tk.END
            )

            entries[field].insert(
                0,
                field_values[i]
            )

    # ========================================================
    # UPDATE ACCOUNT
    # ========================================================

    def update_account():

        selected = tree.focus()

        if not selected:

            messagebox.showwarning(
                "Warning",
                "Select an account first"
            )

            return

        values = tree.item(
            selected,
            "values"
        )

        try:

            cursor.execute("""
                UPDATE accounts
                SET
                    account_no=?,
                    name=?,
                    age=?,
                    gender=?,
                    account_type=?,
                    phone=?,
                    email=?,
                    address=?,
                    balance=?
                WHERE id=?
            """, (
                entries["Account No"].get(),
                entries["Name"].get(),
                entries["Age"].get(),
                entries["Gender"].get(),
                entries["Account Type"].get(),
                entries["Phone"].get(),
                entries["Email"].get(),
                entries["Address"].get(),
                float(entries["Balance"].get()),
                values[0]
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Account updated successfully"
            )

            display_accounts()
            clear_fields()

        except ValueError:

            messagebox.showerror(
                "Error",
                "Enter a valid balance"
            )

    # ========================================================
    # DELETE ACCOUNT
    # ========================================================

    def delete_account():

        selected = tree.focus()

        if not selected:

            messagebox.showwarning(
                "Warning",
                "Select an account first"
            )

            return

        values = tree.item(
            selected,
            "values"
        )

        answer = messagebox.askyesno(
            "Confirm Delete",
            "Do you want to delete this account?"
        )

        if answer:

            cursor.execute(
                "DELETE FROM accounts WHERE id=?",
                (values[0],)
            )

            cursor.execute(
                "DELETE FROM transactions WHERE account_no=?",
                (values[1],)
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Account deleted successfully"
            )

            display_accounts()
            clear_fields()

    # ========================================================
    # BUTTONS
    # ========================================================

    button_frame = tk.Frame(
        win,
        bg="#E8F8F5"
    )

    button_frame.pack(
        pady=5
    )

    tk.Button(
        button_frame,
        text="➕ Create Account",
        command=add_account,
        bg="#27AE60",
        fg="white",
        font=("Arial", 11, "bold"),
        width=16
    ).grid(
        row=0,
        column=0,
        padx=5
    )

    tk.Button(
        button_frame,
        text="✏️ Update",
        command=update_account,
        bg="#2980B9",
        fg="white",
        font=("Arial", 11, "bold"),
        width=14
    ).grid(
        row=0,
        column=1,
        padx=5
    )

    tk.Button(
        button_frame,
        text="❌ Delete",
        command=delete_account,
        bg="#C0392B",
        fg="white",
        font=("Arial", 11, "bold"),
        width=14
    ).grid(
        row=0,
        column=2,
        padx=5
    )

    tk.Button(
        button_frame,
        text="🧹 Clear",
        command=clear_fields,
        bg="#F39C12",
        fg="white",
        font=("Arial", 11, "bold"),
        width=14
    ).grid(
        row=0,
        column=3,
        padx=5
    )

    # ========================================================
    # TREEVIEW
    # ========================================================

    table_frame = tk.Frame(win)

    table_frame.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    columns = (
        "ID",
        "Account No",
        "Name",
        "Age",
        "Gender",
        "Account Type",
        "Phone",
        "Email",
        "Address",
        "Balance"
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    for col in columns:

        tree.heading(
            col,
            text=col
        )

        tree.column(
            col,
            width=120
        )

    tree.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar_y = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    scrollbar_y.pack(
        side="right",
        fill="y"
    )

    scrollbar_x = ttk.Scrollbar(
        win,
        orient="horizontal",
        command=tree.xview
    )

    scrollbar_x.pack(
        fill="x",
        padx=10
    )

    tree.configure(
        yscrollcommand=scrollbar_y.set,
        xscrollcommand=scrollbar_x.set
    )

    tree.bind(
        "<ButtonRelease-1>",
        select_account
    )

    display_accounts()


# ============================================================
# DEPOSIT FORM
# ============================================================

def deposit_form():

    win = tk.Toplevel(root)
    win.title("Deposit Money")
    win.geometry("600x450")
    win.configure(bg="#E8F8F5")

    tk.Label(
        win,
        text="💰 DEPOSIT MONEY",
        font=("Arial", 24, "bold"),
        bg="#148F77",
        fg="white",
        pady=15
    ).pack(fill="x")

    form = tk.Frame(
        win,
        bg="#D1F2EB",
        padx=30,
        pady=30
    )

    form.pack(
        padx=30,
        pady=30
    )

    tk.Label(
        form,
        text="Account Number",
        font=("Arial", 12, "bold"),
        bg="#D1F2EB"
    ).grid(
        row=0,
        column=0,
        padx=10,
        pady=15
    )

    account_entry = tk.Entry(
        form,
        width=25
    )

    account_entry.grid(
        row=0,
        column=1,
        pady=15
    )

    tk.Label(
        form,
        text="Amount",
        font=("Arial", 12, "bold"),
        bg="#D1F2EB"
    ).grid(
        row=1,
        column=0,
        padx=10,
        pady=15
    )

    amount_entry = tk.Entry(
        form,
        width=25
    )

    amount_entry.grid(
        row=1,
        column=1,
        pady=15
    )

    def deposit():

        account_no = account_entry.get()
        amount_text = amount_entry.get()

        try:

            amount = float(amount_text)

            if amount <= 0:
                raise ValueError

            balance = get_account_balance(
                account_no
            )

            if balance is None:

                messagebox.showerror(
                    "Error",
                    "Account not found"
                )

                return

            new_balance = balance + amount

            cursor.execute("""
                UPDATE accounts
                SET balance=?
                WHERE account_no=?
            """, (
                new_balance,
                account_no
            ))

            cursor.execute("""
                INSERT INTO transactions
                (
                    account_no,
                    transaction_type,
                    amount,
                    transaction_date
                )
                VALUES (?, ?, ?, ?)
            """, (
                account_no,
                "Deposit",
                amount,
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                f"₹{amount:.2f} deposited successfully\n"
                f"New Balance: ₹{new_balance:.2f}"
            )

            account_entry.delete(0, tk.END)
            amount_entry.delete(0, tk.END)

        except ValueError:

            messagebox.showerror(
                "Error",
                "Enter a valid amount"
            )

    tk.Button(
        form,
        text="💰 Deposit",
        command=deposit,
        bg="#27AE60",
        fg="white",
        font=("Arial", 12, "bold"),
        width=18,
        height=2
    ).grid(
        row=2,
        column=0,
        columnspan=2,
        pady=20
    )


# ============================================================
# WITHDRAW FORM
# ============================================================

def withdraw_form():

    win = tk.Toplevel(root)
    win.title("Withdraw Money")
    win.geometry("600x450")
    win.configure(bg="#FDEDEC")

    tk.Label(
        win,
        text="💸 WITHDRAW MONEY",
        font=("Arial", 24, "bold"),
        bg="#C0392B",
        fg="white",
        pady=15
    ).pack(fill="x")

    form = tk.Frame(
        win,
        bg="#FADBD8",
        padx=30,
        pady=30
    )

    form.pack(
        padx=30,
        pady=30
    )

    tk.Label(
        form,
        text="Account Number",
        font=("Arial", 12, "bold"),
        bg="#FADBD8"
    ).grid(
        row=0,
        column=0,
        padx=10,
        pady=15
    )

    account_entry = tk.Entry(
        form,
        width=25
    )

    account_entry.grid(
        row=0,
        column=1,
        pady=15
    )

    tk.Label(
        form,
        text="Amount",
        font=("Arial", 12, "bold"),
        bg="#FADBD8"
    ).grid(
        row=1,
        column=0,
        padx=10,
        pady=15
    )

    amount_entry = tk.Entry(
        form,
        width=25
    )

    amount_entry.grid(
        row=1,
        column=1,
        pady=15
    )

    def withdraw():

        account_no = account_entry.get()
        amount_text = amount_entry.get()

        try:

            amount = float(amount_text)

            if amount <= 0:
                raise ValueError

            balance = get_account_balance(
                account_no
            )

            if balance is None:

                messagebox.showerror(
                    "Error",
                    "Account not found"
                )

                return

            if amount > balance:

                messagebox.showerror(
                    "Error",
                    "Insufficient balance"
                )

                return

            new_balance = balance - amount

            cursor.execute("""
                UPDATE accounts
                SET balance=?
                WHERE account_no=?
            """, (
                new_balance,
                account_no
            ))

            cursor.execute("""
                INSERT INTO transactions
                (
                    account_no,
                    transaction_type,
                    amount,
                    transaction_date
                )
                VALUES (?, ?, ?, ?)
            """, (
                account_no,
                "Withdraw",
                amount,
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                f"₹{amount:.2f} withdrawn successfully\n"
                f"Remaining Balance: ₹{new_balance:.2f}"
            )

            account_entry.delete(0, tk.END)
            amount_entry.delete(0, tk.END)

        except ValueError:

            messagebox.showerror(
                "Error",
                "Enter a valid amount"
            )

    tk.Button(
        form,
        text="💸 Withdraw",
        command=withdraw,
        bg="#C0392B",
        fg="white",
        font=("Arial", 12, "bold"),
        width=18,
        height=2
    ).grid(
        row=2,
        column=0,
        columnspan=2,
        pady=20
    )


# ============================================================
# SEARCH ACCOUNT
# ============================================================

def search_form():

    win = tk.Toplevel(root)
    win.title("Search Account")
    win.geometry("1000x550")
    win.configure(bg="#EBF5FB")

    tk.Label(
        win,
        text="🔍 SEARCH ACCOUNT",
        font=("Arial", 24, "bold"),
        bg="#2874A6",
        fg="white",
        pady=15
    ).pack(fill="x")

    search_frame = tk.Frame(
        win,
        bg="#D6EAF8",
        padx=20,
        pady=20
    )

    search_frame.pack(
        fill="x",
        padx=10,
        pady=10
    )

    tk.Label(
        search_frame,
        text="Account Number / Name",
        font=("Arial", 12, "bold"),
        bg="#D6EAF8"
    ).pack(
        side="left",
        padx=10
    )

    search_entry = tk.Entry(
        search_frame,
        width=30
    )

    search_entry.pack(
        side="left",
        padx=10
    )

    columns = (
        "ID",
        "Account No",
        "Name",
        "Account Type",
        "Phone",
        "Balance"
    )

    tree = ttk.Treeview(
        win,
        columns=columns,
        show="headings"
    )

    for col in columns:

        tree.heading(
            col,
            text=col
        )

        tree.column(
            col,
            width=140
        )

    tree.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    def search():

        clear_tree(tree)

        keyword = search_entry.get()

        cursor.execute("""
            SELECT
                id,
                account_no,
                name,
                account_type,
                phone,
                balance
            FROM accounts
            WHERE account_no LIKE ?
               OR name LIKE ?
        """, (
            "%" + keyword + "%",
            "%" + keyword + "%"
        ))

        for row in cursor.fetchall():

            tree.insert(
                "",
                "end",
                values=row
            )

    tk.Button(
        search_frame,
        text="🔍 Search",
        command=search,
        bg="#2980B9",
        fg="white",
        font=("Arial", 11, "bold"),
        width=15
    ).pack(
        side="left",
        padx=10
    )


# ============================================================
# TRANSACTION HISTORY
# ============================================================

def transaction_form():

    win = tk.Toplevel(root)
    win.title("Transaction History")
    win.geometry("900x600")
    win.configure(bg="#F4ECF7")

    tk.Label(
        win,
        text="📋 TRANSACTION HISTORY",
        font=("Arial", 24, "bold"),
        bg="#6C3483",
        fg="white",
        pady=15
    ).pack(fill="x")

    top = tk.Frame(
        win,
        bg="#E8DAEF",
        pady=15
    )

    top.pack(
        fill="x",
        padx=10,
        pady=10
    )

    tk.Label(
        top,
        text="Account Number:",
        font=("Arial", 11, "bold"),
        bg="#E8DAEF"
    ).pack(
        side="left",
        padx=10
    )

    account_entry = tk.Entry(
        top,
        width=25
    )

    account_entry.pack(
        side="left"
    )

    columns = (
        "ID",
        "Account No",
        "Transaction Type",
        "Amount",
        "Date"
    )

    tree = ttk.Treeview(
        win,
        columns=columns,
        show="headings"
    )

    for col in columns:

        tree.heading(
            col,
            text=col
        )

        tree.column(
            col,
            width=160
        )

    tree.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    def show_transactions():

        clear_tree(tree)

        account_no = account_entry.get()

        cursor.execute("""
            SELECT *
            FROM transactions
            WHERE account_no=?
            ORDER BY id DESC
        """, (account_no,))

        for row in cursor.fetchall():

            tree.insert(
                "",
                "end",
                values=row
            )

    tk.Button(
        top,
        text="📋 Show Transactions",
        command=show_transactions,
        bg="#8E44AD",
        fg="white",
        font=("Arial", 11, "bold")
    ).pack(
        side="left",
        padx=15
    )


# ============================================================
# ABOUT
# ============================================================

def about():

    messagebox.showinfo(
        "About",
        "🏦 Bank Management System\n\n"
        "Developed using:\n"
        "Python Tkinter\n"
        "SQLite Database\n\n"
        "Educational / Student Project"
    )


# ============================================================
# MAIN MDI WINDOW
# ============================================================

root = tk.Tk()

root.title(
    "🏦 Bank Management System"
)

root.geometry(
    "1250x750"
)

root.configure(
    bg="#17202A"
)


# ============================================================
# MENU BAR
# ============================================================

menubar = tk.Menu(root)


# ---------------- MASTER MENU ----------------

master_menu = tk.Menu(
    menubar,
    tearoff=0
)

master_menu.add_command(
    label="👤 Account Management",
    command=account_form
)

menubar.add_cascade(
    label="Master",
    menu=master_menu
)


# ---------------- TRANSACTION MENU ----------------

transaction_menu = tk.Menu(
    menubar,
    tearoff=0
)

transaction_menu.add_command(
    label="💰 Deposit",
    command=deposit_form
)

transaction_menu.add_command(
    label="💸 Withdraw",
    command=withdraw_form
)

transaction_menu.add_separator()

transaction_menu.add_command(
    label="📋 Transaction History",
    command=transaction_form
)

menubar.add_cascade(
    label="Transactions",
    menu=transaction_menu
)


# ---------------- REPORT MENU ----------------

report_menu = tk.Menu(
    menubar,
    tearoff=0
)

report_menu.add_command(
    label="🔍 Search Account",
    command=search_form
)

menubar.add_cascade(
    label="Reports",
    menu=report_menu
)


# ---------------- HELP MENU ----------------

help_menu = tk.Menu(
    menubar,
    tearoff=0
)

help_menu.add_command(
    label="ℹ About",
    command=about
)

help_menu.add_separator()

help_menu.add_command(
    label="❌ Exit",
    command=root.destroy
)

menubar.add_cascade(
    label="Help",
    menu=help_menu
)

root.config(
    menu=menubar
)


# ============================================================
# DASHBOARD
# ============================================================

tk.Label(
    root,
    text="🏦 BANK MANAGEMENT SYSTEM",
    font=("Arial", 32, "bold"),
    bg="#17202A",
    fg="white"
).pack(
    pady=30
)

tk.Label(
    root,
    text="Tkinter + SQLite | MDI Style Application",
    font=("Arial", 16),
    bg="#17202A",
    fg="#A9DFBF"
).pack()


dashboard = tk.Frame(
    root,
    bg="#17202A"
)

dashboard.pack(
    pady=60
)


# ============================================================
# DASHBOARD BUTTONS
# ============================================================

buttons = [
    (
        "👤\nAccount\nManagement",
        account_form,
        "#117A65"
    ),
    (
        "💰\nDeposit",
        deposit_form,
        "#148F77"
    ),
    (
        "💸\nWithdraw",
        withdraw_form,
        "#C0392B"
    ),
    (
        "🔍\nSearch\nAccount",
        search_form,
        "#2874A6"
    ),
    (
        "📋\nTransaction\nHistory",
        transaction_form,
        "#6C3483"
    )
]

for i, (text, command, color) in enumerate(buttons):

    tk.Button(
        dashboard,
        text=text,
        command=command,
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        font=("Arial", 14, "bold"),
        width=16,
        height=5,
        relief="raised",
        bd=3
    ).grid(
        row=0,
        column=i,
        padx=8
    )


# ============================================================
# STATUS BAR
# ============================================================

tk.Label(
    root,
    text="🏦 Welcome to Bank Management System",
    font=("Arial", 11),
    bg="#212F3D",
    fg="white",
    pady=10
).pack(
    side="bottom",
    fill="x"
)


# ============================================================
# START APPLICATION
# ============================================================

root.mainloop()

conn.close()
