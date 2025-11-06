import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "expenses.json")


CATEGORIES = ["Food", "Transport", "Books & Stationery", "Sports","Education", "Clothes", "Unexpected"]
NEED_LEVELS = [1, 2, 3, 4, 5]

# Load data
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    else:
        return {"months": {}, "year_total": 0}

# Save data
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Add expense
def add_expense(data, category_var, amount_entry, need_var, date_entry):
    category = category_var.get()
    need = need_var.get()
    amount_text = amount_entry.get()
    date_text = date_entry.get().strip()

    if not category or not amount_text or not need:
        messagebox.showerror("Error", "Please fill all fields.")
        return

    try:
        amount = float(amount_text)
    except ValueError:
        messagebox.showerror("Error", "Invalid amount.")
        return

    if date_text == "":
        expense_date = datetime.now().date()
    else:
        try:
            expense_date = datetime.strptime(date_text, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD.")
            return

    month = expense_date.strftime("%B %Y")

    if month not in data["months"]:
        data["months"][month] = {"expenses": [], "total": 0}

    expense = {
        "category": category,
        "amount": amount,
        "need": need,
        "date": str(expense_date)
    }
    data["months"][month]["expenses"].append(expense)
    data["months"][month]["total"] += amount
    data["year_total"] += amount

    save_data(data)
    messagebox.showinfo("Success", f"Added {amount} to {category} on {expense_date} with need {need}.")

# Display summary
def display_summary(data, period='month'):
    if period == 'month':
        month = datetime.now().strftime("%B %Y")
        if month not in data["months"]:
            messagebox.showinfo("Summary", "No expenses for this month yet.")
            return
        expenses = data["months"][month]["expenses"]
        total_amount = data["months"][month]["total"]
        title = f"Monthly Summary ({month})"
    else:
        expenses = []
        for month_data in data["months"].values():
            expenses.extend(month_data["expenses"])
        total_amount = data["year_total"]
        title = f"Yearly Summary"

    # Create a window
    summary_win = tk.Toplevel()
    summary_win.title(title)
    summary_win.geometry("600x450")

    tree = ttk.Treeview(summary_win, columns=("Date", "Category", "Amount", "Need"), show='headings')
    tree.heading("Date", text="Date")
    tree.heading("Category", text="Category")
    tree.heading("Amount", text="Amount")
    tree.heading("Need", text="Need")

    for exp in expenses:
        tree.insert('', tk.END, values=(exp['date'], exp['category'], exp['amount'], exp['need']))

    tree.pack(expand=True, fill='both')

    # Category totals and need totals
    category_totals = {}
    need_totals = {i: 0 for i in range(1, 6)}

    for exp in expenses:
        category_totals[exp['category']] = category_totals.get(exp['category'], 0) + exp['amount']
        need_totals[exp['need']] += exp['amount']

    totals_text = f"\nCategory Totals:\n"
    for cat, total in category_totals.items():
        totals_text += f"{cat}: ₹{total}\n"

    totals_text += f"\nNeed Totals:\n"
    for need_level, total in need_totals.items():
        totals_text += f"Need {need_level}: ₹{total}\n"

    totals_text += f"\nTotal: ₹{total_amount}"

    totals_box = scrolledtext.ScrolledText(summary_win, height=10)
    totals_box.insert(tk.END, totals_text)
    totals_box.config(state='disabled')
    totals_box.pack(expand=False, fill='both')

# Reset month
def reset_month(data):
    month = datetime.now().strftime("%B %Y")
    if month in data["months"]:
        confirm = messagebox.askyesno("Confirm", f"Reset all data for {month}?")
        if confirm:
            data["year_total"] -= data["months"][month]["total"]
            del data["months"][month]
            save_data(data)
            messagebox.showinfo("Reset", f"{month} data reset.")

# Remove expense
def remove_expense(data):
    month = datetime.now().strftime("%B %Y")
    if month not in data["months"] or not data["months"][month]["expenses"]:
        messagebox.showinfo("Remove Expense", "No expenses to remove for this month.")
        return

    remove_win = tk.Toplevel()
    remove_win.title(f"Remove Expense ({month})")
    remove_win.geometry("600x400")

    tree = ttk.Treeview(remove_win, columns=("Date", "Category", "Amount", "Need"), show='headings')
    tree.heading("Date", text="Date")
    tree.heading("Category", text="Category")
    tree.heading("Amount", text="Amount")
    tree.heading("Need", text="Need")

    # Fill with current month’s expenses
    for i, exp in enumerate(data["months"][month]["expenses"]):
        tree.insert('', tk.END, iid=i, values=(exp['date'], exp['category'], exp['amount'], exp['need']))

    tree.pack(expand=True, fill='both')

    def delete_selected():
        selected = tree.selection()
        if not selected:
            messagebox.showerror("Error", "No expense selected.")
            return

        idx = int(selected[0])
        exp = data["months"][month]["expenses"][idx]

        confirm = messagebox.askyesno("Confirm", f"Delete expense: {exp['category']} ₹{exp['amount']} on {exp['date']}?")
        if confirm:
            # Update totals
            data["months"][month]["total"] -= exp["amount"]
            data["year_total"] -= exp["amount"]
            # Remove expense
            del data["months"][month]["expenses"][idx]

            # If month empty, delete it
            if not data["months"][month]["expenses"]:
                del data["months"][month]

            save_data(data)
            messagebox.showinfo("Removed", "Expense removed successfully.")
            remove_win.destroy()

    tk.Button(remove_win, text="Delete Selected", command=delete_selected).pack(pady=5)

# Main App
def main():
    data = load_data()

    root = tk.Tk()
    root.title("Advanced Expense Tracker")
    root.geometry("400x500")

    tk.Label(root, text="Select Category:").pack(pady=2)
    category_var = tk.StringVar(value=CATEGORIES[0])
    category_menu = ttk.Combobox(root, textvariable=category_var, values=CATEGORIES, state='readonly')
    category_menu.pack()

    tk.Label(root, text="Amount:").pack(pady=2)
    amount_entry = tk.Entry(root)
    amount_entry.pack()

    tk.Label(root, text="Need Level:").pack(pady=2)
    need_var = tk.IntVar(value=3)
    need_menu = ttk.Combobox(root, textvariable=need_var, values=NEED_LEVELS, state='readonly')
    need_menu.pack()

    tk.Label(root, text="Date (YYYY-MM-DD, optional):").pack(pady=2)
    date_entry = tk.Entry(root)
    date_entry.pack()

    tk.Button(root, text="Add Expense", width=20,
              command=lambda: add_expense(data, category_var, amount_entry, need_var, date_entry)).pack(pady=5)
    tk.Button(root, text="View Monthly Summary", width=20,
              command=lambda: display_summary(data, 'month')).pack(pady=5)
    tk.Button(root, text="View Yearly Summary", width=20,
              command=lambda: display_summary(data, 'year')).pack(pady=5)
    tk.Button(root, text="Remove Expense", width=20,
              command=lambda: remove_expense(data)).pack(pady=5)
    tk.Button(root, text="Reset This Month", width=20,
              command=lambda: reset_month(data)).pack(pady=5)
    tk.Button(root, text="Exit", width=20, command=root.destroy).pack(pady=5)

    root.mainloop()

if __name__ == "__main__":
    main()
