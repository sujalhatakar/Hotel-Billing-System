from tkinter import *
import tkinter.messagebox as tmsg
import sqlite3
import pandas as pd

# Create DB and table if it doesn't exist
conn = sqlite3.connect("bills.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS bill_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    time TEXT,
    customer_name TEXT,
    contact TEXT,
    payment_method TEXT,
    card_holder TEXT,
    total_amount REAL,
    items TEXT
)
""")
conn.commit()
conn.close()

# Function to generate report
def generate_report():
    conn = sqlite3.connect("bills.db")
    df = pd.read_sql_query("SELECT * FROM bill_records", conn)

    # Monthly income report
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.to_period('M')
    monthly_income = df.groupby('month')['total_amount'].sum()

    # Yearly summary
    df['year'] = df['date'].dt.year
    yearly_income = df.groupby('year')['total_amount'].sum()

    # Top 5 customers
    top_customers = df.groupby('customer_name')['total_amount'].sum().sort_values(ascending=False).head()

    # Payment method usage
    payment_count = df['payment_method'].value_counts()

    # Prepare report content
    report_content = "💰 Monthly Income Report:\n"
    report_content += str(monthly_income) + "\n\n"
    report_content += "📅 Yearly Income Report:\n"
    report_content += str(yearly_income) + "\n\n"
    report_content += "🏆 Top Customers:\n"
    report_content += str(top_customers) + "\n\n"
    report_content += "💳 Payment Method Usage:\n"
    report_content += str(payment_count) + "\n"

    # Save report to a text file with utf-8 encoding
    with open("income_report.txt", "w", encoding="utf-8") as report_file:
        report_file.write(report_content)

    # Display the report in a new window
    report_window = Toplevel()
    report_window.title("Income Report")
    report_window.geometry("600x600")

    report_text = Text(report_window, font=("Courier New", 12))
    report_text.pack(expand=True, fill=BOTH)
    report_text.insert(END, report_content)

    conn.close()

# Main application window
root = Tk()
root.title("Hotel Billing System")
root.geometry("800x600")

# Add a button for generating reports
report_button = Button(root, text="Generate Report", command=generate_report, font=("Arial", 14))
report_button.pack(pady=20)

# Start the main loop
root.mainloop()