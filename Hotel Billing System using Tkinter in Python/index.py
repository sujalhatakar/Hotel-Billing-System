from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk
import tkinter.messagebox as tmsg
import os
import time
import sqlite3
from collections import defaultdict
from datetime import datetime

def generate_report():
    conn = sqlite3.connect("bills.db")
    cursor = conn.cursor()
    cursor.execute("SELECT date, total_amount, payment_method FROM bill_records")
    rows = cursor.fetchall()
    conn.close()

    monthly_summary = defaultdict(float)
    yearly_summary = defaultdict(float)
    payment_summary = defaultdict(float)
    customer_count = defaultdict(int)

    for date_str, amount, payment_method in rows:
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            month_key = dt.strftime("%Y-%m")
            year_key = dt.strftime("%Y")
            monthly_summary[month_key] += amount
            yearly_summary[year_key] += amount
            payment_summary[payment_method] += amount
            customer_count[month_key] += 1
        except Exception as e:
            print(f"Date parsing error: {e}")

    report_win = Toplevel()
    report_win.title("Report Summary")
    report_win.geometry("600x600")

    text = Text(report_win, wrap="word")
    text.pack(expand=True, fill="both")

    text.insert("end", "\n==== Yearly Summary ====")
    for year, total in sorted(yearly_summary.items()):
        text.insert("end", f"\n{year}: ₹{total:.2f}")

    text.insert("end", "\n\n==== Monthly Summary ====")
    for month, total in sorted(monthly_summary.items()):
        count = customer_count[month]
        text.insert("end", f"\n{month}: ₹{total:.2f} | Customers: {count}")

    text.insert("end", "\n\n==== Payment Type Breakdown ====")
    for method, total in payment_summary.items():
        text.insert("end", f"\n{method}: ₹{total:.2f}")

    text.config(state="disabled")

def generate_monthly_report():
    # Calls generate_report for now
    generate_report()

def generate_annual_report():
    # Calls generate_report for now
    generate_report()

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

menu_category = ["Tea & Coffee", "Beverages", "Fast Food", "Starters", "Main Course", "Dessert"]

menu_category_dict = {
    "Tea & Coffee": "1 Tea & Coffee.txt",
    "Beverages": "2 Beverages.txt",
    "Fast Food": "3 Fast Food.txt",
    "Starters": "4 Starters.txt",
    "Main Course": "5 Main Course.txt",
    "Dessert": "6 Dessert.txt"
}

order_dict = {category: {} for category in menu_category}

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def load_menu():
    menuCategory.set("")
    menu_tabel.delete(*menu_tabel.get_children())
    menu_file_list = os.listdir("Menu")
    for file in menu_file_list:
        with open(os.path.join("Menu", file), "r") as f:
            category = ""
            while True:
                line = f.readline()
                if line == "":
                    menu_tabel.insert('', END, values=["", "", ""])
                    break
                elif line == "\n":
                    continue
                elif line[0] == '#':
                    category = line[1:-1]
                    name = "\t\t" + line[:-1]
                    price = ""
                elif line[0] == '*':
                    name = line[:-1]
                    price = ""
                else:
                    name = line[:line.rfind(" ")]
                    price = line[line.rfind(" ") + 1:-3]

                menu_tabel.insert('', END, values=[name, price, category])

def load_order():
    order_tabel.delete(*order_tabel.get_children())
    for category in order_dict.keys():
        if order_dict[category]:
            for lis in order_dict[category].values():
                order_tabel.insert('', END, values=lis)
    update_total_price()

def add_button_operation():
    name = itemName.get()
    rate = itemRate.get()
    category = itemCategory.get()
    quantity = itemQuantity.get()

    if category == "":
        tmsg.showinfo("Error", "Please select a category")
        return
    if name in order_dict[category].keys():
        tmsg.showinfo("Error", "Item already exists in your order")
        return
    if not quantity.isdigit() or int(quantity) <= 0:
        tmsg.showinfo("Error", "Please Enter Valid Quantity")
        return
    lis = [name, rate, quantity, str(int(rate) * int(quantity)), category]
    order_dict[category][name] = lis
    load_order()
    
def load_item_from_menu(event):
    cursor_row = menu_tabel.focus()
    contents = menu_tabel.item(cursor_row)
    row = contents["values"]

    itemName.set(row[0])
    itemRate.set(row[1])
    itemCategory.set(row[2])
    itemQuantity.set("1")

def load_item_from_order(event):
    cursor_row = order_tabel.focus()
    contents = order_tabel.item(cursor_row)
    row = contents["values"]

    if not row or len(row) < 5:
        return

    itemName.set(row[0])
    itemRate.set(row[1])
    itemQuantity.set(row[2])
    itemCategory.set(row[4])

def show_button_operation():
    category = menuCategory.get()
    if category not in menu_category:
        tmsg.showinfo("Error", "Please select a valid Choice")
    else:
        menu_tabel.delete(*menu_tabel.get_children())
        with open(os.path.join("Menu", menu_category_dict[category]), "r") as f:
            while True:
                line = f.readline()
                if line == "":
                    break
                if line[0] == '#' or line == "\n":
                    continue
                if line[0] == '*':
                    name = "\t" + line[:-1]
                    menu_tabel.insert('', END, values=[name, "", ""])
                else:
                    name = line[:line.rfind(" ")]
                    price = line[line.rfind(" ") + 1:-3]
                    menu_tabel.insert('', END, values=[name, price, category])

def clear_button_operation():
    itemName.set("")
    itemRate.set("")
    itemQuantity.set("")
    itemCategory.set("")

def cancel_button_operation():
    names = []
    for i in menu_category:
        names.extend(list(order_dict[i].keys()))
    if len(names) == 0:
        tmsg.showinfo("Error", "Your order list is Empty")
        return
    ans = tmsg.askquestion("Cancel Order", "Are You Sure to Cancel Order?")
    if ans == "no":
        return
    order_tabel.delete(*order_tabel.get_children())
    for i in menu_category:
        order_dict[i] = {}
    clear_button_operation()
    update_total_price()

def update_button_operation():
    name = itemName.get()
    rate = itemRate.get()
    category = itemCategory.get()
    quantity = itemQuantity.get()

    if category == "":
        tmsg.showinfo("Error", "Please select an item from your order to update")
        return
    if name not in order_dict[category].keys():
        tmsg.showinfo("Error", "Item is not in your order list")
        return
    if not quantity.isdigit() or int(quantity) <= 0:
        tmsg.showinfo("Error", "Please enter a valid quantity")
        return
    if order_dict[category][name][2] == quantity:
        tmsg.showinfo("Error", "No changes in Quantity")
        return
    order_dict[category][name][2] = quantity
    order_dict[category][name][3] = str(int(rate) * int(quantity))
    load_order()

def remove_button_operation():
    name = itemName.get()
    category = itemCategory.get()

    if category == "":
        tmsg.showinfo("Error", "Please select an item from your order to remove")
        return
    if name not in order_dict[category].keys():
        tmsg.showinfo("Error", "Item is not in your order list")
        return
    del order_dict[category][name]
    load_order()

def update_total_price():
    price = 0
    for i in menu_category:
        for j in order_dict[i].keys():
            price += int(order_dict[i][j][3])
    if price == 0:
        totalPrice.set("")
    else:
        totalPrice.set("₹ " + str(price) + "  /-")

def close_window():
    tmsg.showinfo("Thanks", "Thanks for using our service")
    root.destroy()

def bill_button_operation():
    customer_name = customerName.get().strip()
    customer_contact = customerContact.get().strip()

    # Buttons already created in GUI setup - do not recreate here

    names = []
    for i in menu_category:
        names.extend(list(order_dict[i].keys()))
    if len(names) == 0:
        tmsg.showinfo("Error", "Your order list is Empty")
        return
    if customer_name == "" or customer_contact == "":
        tmsg.showinfo("Error", "Customer Details Required")
        return
    if not customer_contact.isdigit():
        tmsg.showinfo("Error", "Invalid Customer Contact")
        return
    if paymentMethod.get() == "":
        tmsg.showinfo("Error", "Please select a Payment Method")
        return

    ans = tmsg.askquestion("Generate Bill", "Are You Sure to Generate Bill?")
    if ans == "no":
        return

    bill = Toplevel()
    bill.title("Bill")
    bill.geometry("700x700+300+100")
    bill_text_area = Text(bill, font=("Courier New", 12))

    # Bill text creation
    t = time.localtime(time.time())
    week_day_dict = {0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday", 4: "Friday", 5: "Saturday", 6: "Sunday"}

    st = ""
    st += "=" * 80 + "\n"
    st += "{:^80}\n".format("MUMBAI CAFE")
    st += "=" * 80 + "\n"
    st += f"Date: {t.tm_mday}/{t.tm_mon}/{t.tm_year} ({week_day_dict[t.tm_wday]})"
    st += f"\tTime: {t.tm_hour:02}:{t.tm_min:02}:{t.tm_sec:02}\n"
    st += f"Customer Name : {customer_name}\n"
    st += f"Customer Contact : {customer_contact}\n"
    st += f"Payment Method : {paymentMethod.get()}\n"
    # Removed card holder name line as per request
    # if paymentMethod.get() == "Card":
    #     st += f"Card Holder Name : {cardHolderName.get()}\n"
    st += "-" * 80 + "\n"
    st += f"{'Item':<30}{'Rate (₹)':>15}{'Qty':>10}{'Amount (₹)':>15}\n"
    st += "-" * 80 + "\n"

    total_amount = 0
    for i in menu_category:
        for j in order_dict[i].keys():
            lis = order_dict[i][j]
            name = lis[0]
            rate = lis[1]
            quantity = lis[2]
            price = lis[3]
            st += f"{name:<30}{rate:>15}{quantity:>10}{price:>15}\n"
            total_amount += int(price)

    st += "-" * 80 + "\n"
    gst_percentage = 18
    gst_amount = (gst_percentage / 100) * total_amount
    final_total = total_amount + gst_amount

    st += f"\n{'Subtotal:':<55} ₹ {total_amount:.2f}\n"
    st += f"{'GST (18%):':<55} ₹ {gst_amount:.2f}\n"
    st += f"{'Total Amount:':<55} ₹ {final_total:.2f}\n"
    st += "=" * 80

    bill_text_area.insert(1.0, st)
    bill_text_area.pack(expand=True, fill=BOTH)

    # Save bill to file
    folder_path = os.path.join(os.getcwd(), "Bills")
    os.makedirs(folder_path, exist_ok=True)
    file_path = os.path.join(folder_path, f"{customer_name}_{customer_contact}.txt")
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(st)

    # Save to DB
    items = "; ".join([f"{order_dict[i][j][0]} x{order_dict[i][j][2]}"
                       for i in menu_category for j in order_dict[i]])
    try:
        conn = sqlite3.connect("bills.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO bill_records (date, time, customer_name, contact, payment_method, card_holder, total_amount, items) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (f"{t.tm_year}-{t.tm_mon:02}-{t.tm_mday:02}",
             f"{t.tm_hour:02}:{t.tm_min:02}:{t.tm_sec:02}",
             customer_name,
             customer_contact,
             paymentMethod.get(),
             cardHolderName.get() if paymentMethod.get() == "Card" else "",
             final_total,
             items)
        )
        conn.commit()
    except Exception as e:
        tmsg.showerror("Database Error", f"Could not save to database: {str(e)}")
    finally:
        conn.close()

    # Show UPI QR code if payment method is UPI
    if paymentMethod.get() == "UPI":
        try:
            qr_image = Image.open("upi_qr.jpg")
            qr_image = qr_image.resize((200, 200))
            qr_photo = ImageTk.PhotoImage(qr_image)
            qr_label = Label(bill, image=qr_photo)
            qr_label.image = qr_photo
            qr_label.pack(pady=10)

            upi_note = Label(bill, text="Scan and Pay via UPI", font=("arial", 14, "bold"), fg="green")
            upi_note.pack()
        except Exception as e:
            tmsg.showerror("Error", f"QR Code load failed: {str(e)}")

    def print_bill():
        try:
            os.startfile(file_path, "print")
        except Exception:
            tmsg.showinfo("Error", "Printer not found or some problem occurred.")

    print_btn = Button(bill, text="Print Bill", font=("arial", 12, "bold"), bg="#1e3d59", fg="white", command=print_bill)
    print_btn.pack(pady=10)

    # Reset after bill
    order_tabel.delete(*order_tabel.get_children())
    for i in menu_category:
        order_dict[i] = {}
    clear_button_operation()
    update_total_price()
    customerName.set("")
    customerContact.set("")
    paymentMethod.set("")
    cardHolderName.set("")

    bill.focus_set()
    bill.protocol("WM_DELETE_WINDOW", close_window)

root = Tk()
root.configure(bg="#e6f2ff")  # Light Blueish bg
w, h = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{w}x{h}+0+0")
root.title("Hotel Billing System")

style_button = ttk.Style()
style_button.configure("TButton", font=("arial", 10, "bold"), background="#32cd32", foreground="black")

title_frame = Frame(root, bd=8, bg="#1e3d59", relief=GROOVE)
title_frame.pack(side=TOP, fill="x")

title_label = Label(title_frame, text="MUMBAI CAFE",
                    font=("times new roman", 20, "bold"), bg="#1e3d59", fg="white", pady=5)
title_label.pack()

customer_frame = LabelFrame(root, text="Customer Details", font=("times new roman", 15, "bold"),
                            bd=8, bg="#2e8b57", relief=GROOVE)
customer_frame.pack(side=TOP, fill="x")

customer_name_label = Label(customer_frame, text="Name",
                            font=("arial", 15, "bold"), bg="#2e8b57", fg="white")
customer_name_label.grid(row=0, column=0, sticky=W, padx=(0,2))
paymentMethods = ["Cash", "Card", "UPI", "Net Banking"]
paymentMethod = StringVar()
paymentMethod.set("")

customerName = StringVar()
customerName.set("")
customer_name_entry = Entry(customer_frame, width=20, font="arial 15", bd=5,
                            textvariable=customerName)
customer_name_entry.grid(row=0, column=1, sticky=W, padx=(0,2))

customer_contact_label = Label(customer_frame, text="Contact",
                               font=("arial", 15, "bold"), bg="#2e8b57", fg="white")
customer_contact_label.grid(row=0, column=2, sticky=W, padx=(0,5))

customerContact = StringVar()
customerContact.set("")
customer_contact_entry = Entry(customer_frame, width=20, font="arial 15", bd=5,
                               textvariable=customerContact)
customer_contact_entry.grid(row=0, column=3, sticky=W, padx=(0,5))

payment_label = Label(customer_frame, text="Payment Mode",
                      font=("arial", 15, "bold"), bg="#2e8b57", fg="white")
payment_label.grid(row=0, column=4, sticky=W, padx=(0,5))

payment_combo = ttk.Combobox(customer_frame, values=paymentMethods, textvariable=paymentMethod, width=18,
                             font=("arial", 12))
payment_combo.grid(row=0, column=5, sticky=W, padx=(0,5))

# Frame for report buttons inside customer_frame
report_button_frame = Frame(customer_frame, bg="#2e8b57")
report_button_frame.grid(row=0, column=6, columnspan=2, sticky=W, padx=(0,5))

monthly_report_btn = Button(report_button_frame, text="Monthly Report", font=("arial", 10, "bold"),
                            bg="#ff8c00", fg="black", command=generate_monthly_report)
monthly_report_btn.pack(side=LEFT, padx=5)

annual_report_btn = Button(report_button_frame, text="Annual Report", font=("arial", 10, "bold"),
                           bg="#ff8c00", fg="black", command=generate_annual_report)
annual_report_btn.pack(side=LEFT, padx=5)

cardHolderName = StringVar()
cardHolderName.set("")

menu_frame = Frame(root, bd=8, bg="#2e8b57", relief=GROOVE)
menu_frame.place(relx=0.0, rely=0.17, relwidth=0.33, relheight=0.80)



menu_label = Label(menu_frame, text="Menu",
                   font=("times new roman", 20, "bold"), bg="#2e8b57", fg="White", pady=5)
menu_label.pack(side=TOP, fill="x")

menu_category_frame = Frame(menu_frame, bg="#2e8b57", pady=5)
menu_category_frame.pack(fill="x")

combo_lable = Label(menu_category_frame, text="Select Type",
                    font=("arial", 12, "bold"), bg="#2e8b57", fg="white")
combo_lable.grid(row=0, column=0, padx=10)

menuCategory = StringVar()
combo_menu = ttk.Combobox(menu_category_frame, values=menu_category,
                          textvariable=menuCategory)
combo_menu.grid(row=0, column=1, padx=10)

show_button = ttk.Button(menu_category_frame, text="Show", width=8,
                         command=show_button_operation)
show_button.grid(row=0, column=2, padx=10)

show_all_button = ttk.Button(menu_category_frame, text="Show All",
                             width=8, command=load_menu)
show_all_button.grid(row=0, column=3, padx=10)

# Menu Table
menu_tabel_frame = Frame(menu_frame)
menu_tabel_frame.pack(fill=BOTH, expand=1)

scrollbar_menu_x = Scrollbar(menu_tabel_frame, orient=HORIZONTAL)
scrollbar_menu_y = Scrollbar(menu_tabel_frame, orient=VERTICAL)

style = ttk.Style()
style.configure("Treeview.Heading", font=("arial", 13, "bold"))
style.configure("Treeview", font=("arial", 12), rowheight=25)

menu_tabel = ttk.Treeview(menu_tabel_frame, style="Treeview",
                          columns=("name", "price", "category"), xscrollcommand=scrollbar_menu_x.set,
                          yscrollcommand=scrollbar_menu_y.set)

menu_tabel.heading("name", text="Name")
menu_tabel.heading("price", text="Price")
menu_tabel["displaycolumns"] = ("name", "price")
menu_tabel["show"] = "headings"
menu_tabel.column("price", width=50, anchor='center')

scrollbar_menu_x.pack(side=BOTTOM, fill=X)
scrollbar_menu_y.pack(side=RIGHT, fill=Y)

scrollbar_menu_x.configure(command=menu_tabel.xview)
scrollbar_menu_y.configure(command=menu_tabel.yview)

menu_tabel.pack(fill=BOTH, expand=1)

load_menu()
menu_tabel.bind("<ButtonRelease-1>", load_item_from_menu)

item_frame = Frame(root, bd=8, bg="#2e8b57", relief=GROOVE)
item_frame.place(relx=0.33, rely=0.17, relwidth=0.67, relheight=0.37)



item_title_label = Label(item_frame, text="Item",
                         font=("times new roman", 20, "bold"), bg="#2e8b57", fg="white")
item_title_label.pack(side=TOP, fill="x")

item_frame2 = Frame(item_frame, bg="#2e8b57")
item_frame2.pack(fill=X)

item_name_label = Label(item_frame2, text="Name",
                        font=("arial", 12, "bold"), bg="#2e8b57", fg="white")
item_name_label.grid(row=0, column=0)

itemCategory = StringVar()
itemCategory.set("")

itemName = StringVar()
itemName.set("")
item_name = Entry(item_frame2, font="arial 12", textvariable=itemName, state=DISABLED, width=25)
item_name.grid(row=0, column=1, padx=10)

item_rate_label = Label(item_frame2, text="Price",
                        font=("arial", 12, "bold"), bg="#2e8b57", fg="white")
item_rate_label.grid(row=0, column=2, padx=40)

itemRate = StringVar()
itemRate.set("")
item_rate = Entry(item_frame2, font="arial 12", textvariable=itemRate, state=DISABLED, width=10)
item_rate.grid(row=0, column=3, padx=10)

item_quantity_label = Label(item_frame2, text="Quantity",
                            font=("arial", 12, "bold"), bg="#2e8b57", fg="white")
item_quantity_label.grid(row=0, column=4, padx=10, pady=15)

itemQuantity = StringVar()
itemQuantity.set("")
item_quantity = Entry(item_frame2, font="arial 12", textvariable=itemQuantity, width=6)
item_quantity.grid(row=0, column=5, padx=(0,10))

# Item Frame
item_frame3 = Frame(item_frame, bg="#2e8b57")
item_frame3.pack(fill=X, pady=10)  # Add padding to the frame

# Adjust button layout using grid
add_button = ttk.Button(item_frame3, text="Add Item", command=add_button_operation)
add_button.grid(row=0, column=0, padx=15, pady=10)

remove_button = ttk.Button(item_frame3, text="Remove Item", command=remove_button_operation)
remove_button.grid(row=0, column=1, padx=15, pady=10)

update_button = ttk.Button(item_frame3, text="Update Quantity", command=update_button_operation)
update_button.grid(row=0, column=2, padx=15, pady=10)

clear_button = ttk.Button(item_frame3, text="Clear", width=8, command=clear_button_operation)
clear_button.grid(row=0, column=3, padx=15, pady=10)

# Ensure the order frame has enough height
order_frame = Frame(root, bd=8, bg="#2e8b57", relief=GROOVE)
order_frame.place(relx=0.33, rely=0.34, relwidth=0.67, relheight=0.64)


# Adjust the order title label

order_title_label = Label(order_frame, text="Your Order", font=("times new roman", 20, "bold"), bg="#2e8b57", fg="white")
order_title_label.pack(side=TOP, fill="x", pady=10)  # Add padding to the title



# Order Table Frame
order_tabel_frame = Frame(order_frame)
order_tabel_frame.pack(fill=BOTH, expand=1)

scrollbar_order_x = Scrollbar(order_tabel_frame, orient=HORIZONTAL)
scrollbar_order_y = Scrollbar(order_tabel_frame, orient=VERTICAL)

order_tabel = ttk.Treeview(order_tabel_frame, style="Treeview",
                          columns=("name", "price", "quantity", "amount", "category"),
                          xscrollcommand=scrollbar_order_x.set,
                          yscrollcommand=scrollbar_order_y.set)

order_tabel.heading("name", text="Name")
order_tabel.heading("price", text="Price")
order_tabel.heading("quantity", text="Quantity")
order_tabel.heading("amount", text="Amount")
order_tabel["displaycolumns"] = ("name", "price", "quantity", "amount")
order_tabel["show"] = "headings"
order_tabel.column("price", width=50, anchor='center')
order_tabel.column("quantity", width=70, anchor='center')
order_tabel.column("amount", width=70, anchor='center')

scrollbar_order_x.pack(side=BOTTOM, fill=X)
scrollbar_order_y.pack(side=RIGHT, fill=Y)

scrollbar_order_x.configure(command=order_tabel.xview)
scrollbar_order_y.configure(command=order_tabel.yview)

order_tabel.pack(fill=BOTH, expand=1)

order_tabel.bind("<ButtonRelease-1>", load_item_from_order)

# Adjust the total price label and entry
total_price_label = Label(order_frame, text="Total Price", font=("arial", 12, "bold"), bg="#2e8b57", fg="blue")
total_price_label.pack(side=LEFT, anchor=SW, padx=20, pady=10)

totalPrice = StringVar()
totalPrice.set("")
total_price_entry = Entry(order_frame, font="arial 12", textvariable=totalPrice, state=DISABLED, width=10)
total_price_entry.pack(side=LEFT, anchor=SW, padx=0, pady=10)

# Frame for bill and cancel buttons inside order_frame
button_frame = Frame(order_frame, bg="#2e8b57")
button_frame.pack(side=BOTTOM, fill=X, pady=10)

bill_button = ttk.Button(button_frame, text="Bill", width=8, command=bill_button_operation)
bill_button.grid(row=0, column=0, padx=20)

cancel_button = ttk.Button(button_frame, text="Cancel Order", command=cancel_button_operation)
cancel_button.grid(row=0, column=1, padx=20)

# Card Holder Name Label and Entry in customer_frame

root.protocol("WM_DELETE_WINDOW", close_window)
root.mainloop()
