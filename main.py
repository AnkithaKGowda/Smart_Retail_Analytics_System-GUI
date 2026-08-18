import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from datetime import datetime

# ================= DATABASE ================= #

conn = sqlite3.connect("retail_analytics.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT,
    category TEXT,
    store_name TEXT,
    price REAL,
    quantity INTEGER,
    sales_date TEXT,
    cost_price REAL,
    stock INTEGER
)
""")

# Add columns if they don't exist (for existing databases)
try:
    cursor.execute("ALTER TABLE sales ADD COLUMN cost_price REAL")
except sqlite3.OperationalError:
    pass  # Column already exists

try:
    cursor.execute("ALTER TABLE sales ADD COLUMN stock INTEGER")
except sqlite3.OperationalError:
    pass  # Column already exists

cursor.execute("""
CREATE TABLE IF NOT EXISTS inventory (
    product_name TEXT,
    category TEXT,
    store_name TEXT,
    cost_price REAL,
    available_stock INTEGER,
    PRIMARY KEY (product_name, store_name)
)
""")

conn.commit()

# ================= MAIN WINDOW ================= #

root = tk.Tk()
root.title("Smart Retail Analytics System")
root.geometry("1200x900")
root.configure(bg="#f4f4f4")
root.withdraw()

title = tk.Label(
    root,
    text="SMART RETAIL ANALYTICS SYSTEM",
    font=("Arial", 22, "bold"),
    bg="#f4f4f4",
    fg="darkblue"
)
title.pack(pady=15)
# ================= DATE & TIME ================= #

def update_time():
    current_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    time_label.config(text=current_time)
    root.after(1000, update_time)

time_label = tk.Label(
    root,
    font=("Arial", 11, "bold"),
    bg="#f4f4f4",
    fg="darkgreen"
)

time_label.pack()

update_time()

summary_frame = tk.Frame(root, bg="#ffffff", bd=2, relief=tk.RIDGE)
summary_frame.pack(padx=20, pady=(0, 10), fill="x")

total_sales_label = tk.Label(summary_frame, text="Total Sales: 0", font=("Arial", 12, "bold"), bg="#ffffff", fg="blue")
total_sales_label.grid(row=0, column=0, padx=20, pady=10)

total_revenue_label = tk.Label(summary_frame, text="Total Revenue: ₹0", font=("Arial", 12, "bold"), bg="#ffffff", fg="blue")
total_revenue_label.grid(row=0, column=1, padx=20, pady=10)

best_product_label = tk.Label(summary_frame, text="Best Product: N/A", font=("Arial", 12, "bold"), bg="#ffffff", fg="blue")
best_product_label.grid(row=0, column=2, padx=20, pady=10)

top_store_label = tk.Label(summary_frame, text="Top Store: N/A", font=("Arial", 12, "bold"), bg="#ffffff", fg="blue")
top_store_label.grid(row=0, column=3, padx=20, pady=10)

recommendation_label = tk.Label(summary_frame, text="AI Recommendation: Add more sales to see recommendations.", font=("Arial", 10), bg="#ffffff", fg="#555555")
recommendation_label.grid(row=1, column=0, columnspan=4, pady=(0, 10))

low_stock_label = tk.Label(root, text="", font=("Arial", 11, "bold"), bg="#f4f4f4", fg="#d9534f")
low_stock_label.pack(pady=(0, 5))

search_frame = tk.Frame(root, bg="#f4f4f4")
search_frame.pack(pady=5, padx=20, fill="x")

search_label = tk.Label(search_frame, text="Search:", font=("Arial", 11, "bold"), bg="#f4f4f4")
search_label.pack(side=tk.LEFT, padx=(0, 10))

search_entry = tk.Entry(search_frame, width=30)
search_entry.pack(side=tk.LEFT, padx=(0, 10))

search_button = tk.Button(search_frame, text="Search", bg="blue", fg="white", font=("Arial", 10, "bold"), command=lambda: search_sales())
search_button.pack(side=tk.LEFT, padx=(0, 5))

reset_search_button = tk.Button(search_frame, text="Reset", bg="#6c757d", fg="white", font=("Arial", 10, "bold"), command=lambda: display_data())
reset_search_button.pack(side=tk.LEFT, padx=(0, 5))

# ================= INPUT FRAME ================= #

frame = tk.Frame(root, bg="white", bd=3, relief=tk.RIDGE)
frame.pack(pady=10, padx=20, fill="x")

# Product Name
tk.Label(frame, text="Product Name", bg="white",
         font=("Arial", 11, "bold")).grid(row=0, column=0, padx=10, pady=10)

product_entry = tk.Entry(frame, width=25)
product_entry.grid(row=0, column=1)

# Category
tk.Label(frame, text="Category", bg="white",
         font=("Arial", 11, "bold")).grid(row=0, column=2)

category_entry = tk.Entry(frame, width=25)
category_entry.grid(row=0, column=3)

# Store Name
tk.Label(frame, text="Store Name", bg="white",
         font=("Arial", 11, "bold")).grid(row=1, column=0)

store_entry = tk.Entry(frame, width=25)
store_entry.grid(row=1, column=1)

# Price
tk.Label(frame, text="Price", bg="white",
         font=("Arial", 11, "bold")).grid(row=1, column=2)

price_entry = tk.Entry(frame, width=25)
price_entry.grid(row=1, column=3)

# Quantity
tk.Label(frame, text="Quantity", bg="white",
         font=("Arial", 11, "bold")).grid(row=2, column=0)

quantity_entry = tk.Entry(frame, width=25)
quantity_entry.grid(row=2, column=1)

# Date
tk.Label(frame, text="Sales Date (YYYY-MM-DD)", bg="white",
         font=("Arial", 11, "bold")).grid(row=2, column=2)

date_entry = tk.Entry(frame, width=25)
date_entry.grid(row=2, column=3)

# Cost Price
tk.Label(frame, text="Cost Price", bg="white",
         font=("Arial", 11, "bold")).grid(row=3, column=0)

cost_entry = tk.Entry(frame, width=25)
cost_entry.grid(row=3, column=1)

# Available Stock
tk.Label(frame, text="Available Stock", bg="white",
         font=("Arial", 11, "bold")).grid(row=3, column=2)

stock_entry = tk.Entry(frame, width=25)
stock_entry.grid(row=3, column=3)

# ================= FUNCTIONS ================= #

def add_sale():
    product = product_entry.get().strip()
    category = category_entry.get().strip()
    store = store_entry.get().strip()

    try:
        price = float(price_entry.get())
        quantity = int(quantity_entry.get())
    except:
        messagebox.showerror("Error", "Invalid price or quantity")
        return

    date = date_entry.get().strip()
    cost_text = cost_entry.get().strip()
    stock_text = stock_entry.get().strip()

    if not product or not category or not store or not date:
        messagebox.showerror("Error", "Fill all fields")
        return
    
    # Date validation
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        messagebox.showerror("Error", "Date must be YYYY-MM-DD format")
        return

    # Negative value validation
    if price <= 0 or quantity <= 0:
        messagebox.showerror("Error", "Price and Quantity must be positive")
        return
    
    cost_price = None
    available_stock = None

    if cost_text:
        try:
            cost_price = float(cost_text)
            if cost_price < 0:
                messagebox.showerror("Error", "Cost price cannot be negative")
                return
        except:
            messagebox.showerror("Error", "Invalid cost price")
            return

    if stock_text:
        try:
            available_stock = int(stock_text)
            if available_stock < 0:
                messagebox.showerror("Error", "Stock cannot be negative")
                return
        except:
            messagebox.showerror("Error", "Invalid stock")
            return

    cursor.execute("""
    INSERT INTO sales(product_name, category, store_name, price, quantity, sales_date, cost_price, stock)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (product, category, store, price, quantity, date, cost_price, available_stock))

    if available_stock is not None or cost_price is not None:
        cursor.execute("SELECT cost_price, available_stock FROM inventory WHERE product_name=? AND store_name=?",
                       (product, store))
        existing = cursor.fetchone()

        if existing:
            existing_cost, existing_stock = existing
            new_cost = cost_price if cost_price is not None else existing_cost
            if available_stock is not None:
                updated_stock = max(available_stock - quantity, 0)
            elif existing_stock is not None:
                updated_stock = max(existing_stock - quantity, 0)
            else:
                updated_stock = None

            cursor.execute("""
            UPDATE inventory
            SET cost_price=?, available_stock=?
            WHERE product_name=? AND store_name=?
            """, (new_cost, updated_stock, product, store))
        else:
            updated_stock = max(available_stock - quantity, 0) if available_stock is not None else None
            cursor.execute("""
            INSERT OR REPLACE INTO inventory(product_name, category, store_name, cost_price, available_stock)
            VALUES (?, ?, ?, ?, ?)
            """, (product, category, store, cost_price, updated_stock))

    conn.commit()

    messagebox.showinfo("Success", "Sale Added Successfully")

    clear_fields()
    display_data()


def clear_fields():
    product_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    store_entry.delete(0, tk.END)
    price_entry.delete(0, tk.END)
    quantity_entry.delete(0, tk.END)
    date_entry.delete(0, tk.END)
    cost_entry.delete(0, tk.END)
    stock_entry.delete(0, tk.END)


def display_data(search_query=None):
    for row in tree.get_children():
        tree.delete(row)

    if search_query:
        query = """
        SELECT * FROM sales
        WHERE product_name LIKE ? OR category LIKE ? OR store_name LIKE ?
        """
        wildcard = f"%{search_query}%"
        cursor.execute(query, (wildcard, wildcard, wildcard))
    else:
        cursor.execute("""
SELECT
id,
product_name,
category,
store_name,
price,
quantity,
sales_date,
cost_price,
stock
FROM sales
""")

    rows = cursor.fetchall()

    for row in rows:
        tree.insert("", tk.END, values=row)

    update_dashboard(search_query)


def search_sales():
    query_text = search_entry.get().strip()
    display_data(query_text)


def update_dashboard(search_query=None):
    if search_query:
        query = """
        SELECT product_name, category, store_name, price, quantity, cost_price
        FROM sales
        WHERE product_name LIKE ? OR category LIKE ? OR store_name LIKE ?
        """
        wildcard = f"%{search_query}%"
        df = pd.read_sql_query(query, conn, params=(wildcard, wildcard, wildcard))
    else:
        df = pd.read_sql_query("SELECT product_name, category, store_name, price, quantity, cost_price FROM sales", conn)

    if df.empty:
        total_sales_label.config(text="Total Sales: 0")
        total_revenue_label.config(text="Total Revenue: ₹0")
        best_product_label.config(text="Best Product: N/A")
        top_store_label.config(text="Top Store: N/A")
        low_stock_label.config(text="No low stock alerts")
        recommendation_label.config(text="AI Recommendation: Add more sales to see recommendations.")
        return

    df['revenue'] = df['price'] * df['quantity']

    total_sales = int(df['quantity'].sum())
    total_revenue = float(df['revenue'].sum())
    best_product = df.groupby('product_name')['quantity'].sum().idxmax()
    top_store = df.groupby('store_name')['revenue'].sum().idxmax()

    total_sales_label.config(text=f"Total Sales: {total_sales}")
    total_revenue_label.config(text=f"Total Revenue: ₹{total_revenue:,.2f}")
    best_product_label.config(text=f"Best Product: {best_product}")
    top_store_label.config(text=f"Top Store: {top_store}")

    low_stock_items = []
    stock_df = pd.read_sql_query("SELECT product_name, store_name, available_stock FROM inventory", conn)
    if not stock_df.empty:
        low_stock_df = stock_df[stock_df['available_stock'].notnull() & (stock_df['available_stock'] <= 10)]
        low_stock_items = [f"{row['product_name']} ({row['store_name']})" for _, row in low_stock_df.iterrows()]

    if low_stock_items:
        low_stock_label.config(text=f"⚠ Low Stock: {', '.join(low_stock_items)}")
    else:
        low_stock_label.config(text="No low stock alerts")

    recommendation_label.config(text=get_recommendation())


def get_recommendation():
    df = pd.read_sql_query("SELECT sales_date, store_name, product_name FROM sales", conn)
    if df.empty or len(df) < 2:
        return "AI Recommendation: Add more sales to see recommendations."

    df['group_key'] = df['sales_date'].astype(str) + "|" + df['store_name'].astype(str)
    pairs = {}

    for products in df.groupby('group_key')['product_name']:
        items = list(products[1].unique())
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                pair = tuple(sorted((items[i], items[j])))
                pairs[pair] = pairs.get(pair, 0) + 1

    if not pairs:
        return "AI Recommendation: More combos help generate insights."

    best_pair = max(pairs, key=pairs.get)
    return f"Customers buying {best_pair[0]} also buy {best_pair[1]}"


# ================= PRICE TREND ================= #

def price_trend():
    query = """
    SELECT sales_date, AVG(price)
    FROM sales
    GROUP BY sales_date
    ORDER BY sales_date
    """

    df = pd.read_sql_query(query, conn)

    if df.empty:
        messagebox.showerror("Error", "No data available")
        return

    plt.figure(figsize=(10, 5))
    plt.plot(df['sales_date'], df['AVG(price)'], marker='o')

    plt.title("Price Trend Analysis")
    plt.xlabel("Timeline")
    plt.ylabel("Average Price")
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.show()


# ================= MOVING AVERAGE ================= #

def moving_average():
    query = """
    SELECT sales_date, SUM(price * quantity) as total_sales
    FROM sales
    GROUP BY sales_date
    ORDER BY sales_date
    """

    df = pd.read_sql_query(query, conn)

    if len(df) < 3:
        messagebox.showerror("Error", "Need at least 3 records")
        return

    df['Moving_Avg'] = df['total_sales'].rolling(window=3).mean()

    plt.figure(figsize=(10, 5))

    plt.plot(df['sales_date'], df['total_sales'],
             label="Actual Sales", marker='o')

    plt.plot(df['sales_date'], df['Moving_Avg'],
             label="Moving Average", linewidth=3)

    plt.title("Moving Average Sales Trend")
    plt.xlabel("Date")
    plt.ylabel("Sales")
    plt.legend()

    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.show()


# ================= PRICE COMPARISON ================= #

def price_comparison():
    query = """
    SELECT product_name, store_name, price
    FROM sales
    """

    df = pd.read_sql_query(query, conn)

    if df.empty:
        messagebox.showerror("Error", "No data found")
        return

    products = df['product_name'].unique()

    plt.figure(figsize=(12, 6))

    for product in products:
        product_df = df[df['product_name'] == product]

        plt.plot(
            product_df['store_name'],
            product_df['price'],
            marker='o',
            label=product
        )

    plt.title("Price Comparison Across Stores")
    plt.xlabel("Store")
    plt.ylabel("Price")
    plt.legend()

    plt.tight_layout()
    plt.show()


# ================= RISK VS RETURN ================= #

def risk_vs_return():
    query = """
    SELECT sales_date, SUM(price * quantity) as revenue
    FROM sales
    GROUP BY sales_date
    ORDER BY sales_date
    """

    df = pd.read_sql_query(query, conn)

    if len(df) < 2:
        messagebox.showerror("Error", "Not enough data")
        return

    returns = df['revenue'].pct_change().dropna()

    avg_return = np.mean(returns)
    risk = np.std(returns)

    plt.figure(figsize=(6, 6))

    plt.scatter(risk, avg_return, s=200)

    plt.title("Risk vs Return Analysis")
    plt.xlabel("Risk (Std Deviation)")
    plt.ylabel("Average Return")

    plt.grid(True)

    plt.show()

    messagebox.showinfo(
        "Risk Analysis",
        f"Average Return: {avg_return:.2f}\nRisk: {risk:.2f}"
    )


def export_report():
    df = pd.read_sql_query(
        "SELECT s.*, i.available_stock, i.cost_price AS inventory_cost FROM sales s LEFT JOIN inventory i ON s.product_name = i.product_name AND s.store_name = i.store_name",
        conn
    )
    if df.empty:
        messagebox.showerror("Error", "No data available to export")
        return

    filename = f"sales_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(filename, index=False)
    messagebox.showinfo("Export Complete", f"Report exported to {filename}")


def top_selling_products():
    query = "SELECT product_name, SUM(quantity) AS total_quantity FROM sales GROUP BY product_name ORDER BY total_quantity DESC"
    df = pd.read_sql_query(query, conn)
    if df.empty:
        sample_products = {'Milk': 120, 'Rice': 95, 'Chips': 140}
        df = pd.DataFrame(list(sample_products.items()), columns=['product_name', 'total_quantity'])

    plt.figure(figsize=(10, 6))
    plt.bar(df['product_name'], df['total_quantity'])
    plt.title('Top Selling Products')
    plt.xlabel('Product')
    plt.ylabel('Units Sold')
    plt.tight_layout()
    plt.show()


def category_revenue_pie():
    query = "SELECT category, SUM(price * quantity) AS revenue FROM sales GROUP BY category"
    df = pd.read_sql_query(query, conn)
    if df.empty:
        sample_categories = {'Dairy': 35, 'Grocery': 30, 'Snacks': 20, 'Beverages': 15}
        df = pd.DataFrame(list(sample_categories.items()), columns=['category', 'revenue'])

    plt.figure(figsize=(8, 8))
    plt.pie(df['revenue'], labels=df['category'], autopct='%1.1f%%', startangle=140)
    plt.title('Category-wise Revenue Distribution')
    plt.axis('equal')
    plt.tight_layout()
    plt.show()


def profit_analysis():
    query = "SELECT product_name, sales_date, price, cost_price, quantity FROM sales"
    df = pd.read_sql_query(query, conn)

    if df.empty:
        messagebox.showerror("Error", "No profit data available")
        return

    if 'cost_price' not in df.columns or df['cost_price'].isnull().all():
        messagebox.showerror("Error", "Add cost price data to calculate profit")
        return

    df = df[df['cost_price'].notnull()]
    if df.empty:
        messagebox.showerror("Error", "Add cost price values to sales entries")
        return

    df['profit'] = (df['price'] - df['cost_price']) * df['quantity']
    profit_by_date = df.groupby('sales_date')['profit'].sum().reset_index()
    profit_by_product = df.groupby('product_name')['profit'].sum().reset_index().sort_values('profit', ascending=False)

    plt.figure(figsize=(10, 5))
    plt.plot(profit_by_date['sales_date'], profit_by_date['profit'], marker='o', color='#28a745')
    plt.title('Profit Trend')
    plt.xlabel('Sales Date')
    plt.ylabel('Profit')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(10, 6))
    plt.bar(profit_by_product['product_name'], profit_by_product['profit'], color='#ffc107')
    plt.title('Most Profitable Products')
    plt.xlabel('Product')
    plt.ylabel('Profit')
    plt.tight_layout()
    plt.show()

    if not profit_by_product.empty:
        best = profit_by_product.iloc[0]
        messagebox.showinfo("Profit Analysis", f"Most profitable product: {best['product_name']} (₹{best['profit']:.2f})")


# ================= SALES PREDICTION ================= #

def prediction_model():

    query = """
    SELECT sales_date, SUM(price * quantity) as revenue
    FROM sales
    GROUP BY sales_date
    ORDER BY sales_date
    """

    df = pd.read_sql_query(query, conn)

    if len(df) < 5:
        messagebox.showerror("Error", "Need at least 5 records")
        return

    df['Day'] = np.arange(len(df))

    X = df[['Day']]
    y = df['revenue']

    model = LinearRegression()
    model.fit(X, y)

    future_days = np.array(range(len(df), len(df) + 5)).reshape(-1, 1)

    predictions = model.predict(future_days)

    plt.figure(figsize=(10, 5))

    plt.plot(df['Day'], y, marker='o', label="Actual Revenue")

    plt.plot(
        range(len(df), len(df) + 5),
        predictions,
        marker='o',
        linestyle='--',
        label="Predicted Revenue"
    )

    plt.title("Future Sales Prediction")
    plt.xlabel("Days")
    plt.ylabel("Revenue")

    plt.legend()

    plt.tight_layout()
    plt.show()

def update_sale():
    selected = tree.selection()

    if not selected:
        messagebox.showerror("Error", "Select a record")
        return

    item = tree.item(selected[0])

    sale_id = item['values'][0]

    product = product_entry.get()
    category = category_entry.get()
    store = store_entry.get()
    price = price_entry.get()
    quantity = quantity_entry.get()
    date = date_entry.get()
    cost_price = cost_entry.get()
    stock = stock_entry.get()

    cursor.execute("""
    UPDATE sales
    SET product_name=?,
        category=?,
        store_name=?,
        price=?,
        quantity=?,
        sales_date=?,
        cost_price=?,
        stock=?
    WHERE id=?
    """, (
        product,
        category,
        store,
        price,
        quantity,
        date,
        cost_price,
        stock,
        sale_id
    ))

    conn.commit()

    messagebox.showinfo("Updated", "Sale updated successfully")

    display_data()

# ================= BUTTONS ================= #

def delete_sale():
    selected = tree.selection()

    if not selected:
        messagebox.showerror("Error", "Select a record")
        return

    item = tree.item(selected[0])

    sale_id = item['values'][0]

    cursor.execute("DELETE FROM sales WHERE id=?", (sale_id,))
    conn.commit()

    messagebox.showinfo("Deleted", "Sale deleted successfully")

    display_data()
button_frame = tk.Frame(root, bg="#f4f4f4")
button_frame.pack(pady=8)

buttons = [
    ("Add Sale", add_sale),
    ("Update Sale", update_sale),
    ("Delete Sale", delete_sale),
    ("Export Report", export_report),
    ("Top Selling Chart", top_selling_products),
    ("Category Revenue Pie", category_revenue_pie),
    ("Profit Analysis", profit_analysis),
    ("Price Trend", price_trend),
    ("Moving Average", moving_average),
    ("Price Comparison", price_comparison),
    ("Risk vs Return", risk_vs_return),
    ("Sales Prediction", prediction_model),
]

row = 0
col = 0

for text, command in buttons:
    btn = tk.Button(
        button_frame,
        text=text,
        width=18,
        height=1,
        bg="darkblue",
        fg="white",
        font=("Arial", 9, "bold"),
        command=command
    )

    btn.grid(row=row, column=col, padx=6, pady=4)

    col += 1

    if col > 3:
        col = 0
        row += 1


# ================= TABLE ================= #

tree_frame = tk.Frame(root)
tree_frame.pack(pady=10, padx=15, fill="both", expand=True)

scroll_y = tk.Scrollbar(tree_frame)
scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
scroll_x = tk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

columns = (
    "ID",
    "Product",
    "Category",
    "Store",
    "Price",
    "Quantity",
    "Date",
    "Cost",
    "Stock"
)

tree = ttk.Treeview(
    tree_frame,
    columns=columns,
    show="headings",
    height=18,
    yscrollcommand=scroll_y.set,
    xscrollcommand=scroll_x.set
)

scroll_y.config(command=tree.yview)
scroll_x.config(command=tree.xview)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=130, anchor="center")

tree.pack(fill="both", expand=True)
def select_record(event):
    selected = tree.focus()
    values = tree.item(selected, 'values')

    if values:
        product_entry.delete(0, tk.END)
        product_entry.insert(0, values[1])

        category_entry.delete(0, tk.END)
        category_entry.insert(0, values[2])

        store_entry.delete(0, tk.END)
        store_entry.insert(0, values[3])

        price_entry.delete(0, tk.END)
        price_entry.insert(0, values[4])

        quantity_entry.delete(0, tk.END)
        quantity_entry.insert(0, values[5])

        date_entry.delete(0, tk.END)
        date_entry.insert(0, values[6])

        cost_entry.delete(0, tk.END)
        cost_entry.insert(0, values[7])

        stock_entry.delete(0, tk.END)
        stock_entry.insert(0, values[8])

tree.bind("<ButtonRelease-1>", select_record)

display_data()


def authenticate_admin():
    username = login_username_entry.get().strip()
    password = login_password_entry.get().strip()

    if username == "admin" and password == "admin123":
        login_window.destroy()
        root.deiconify()
        display_data()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")


login_window = tk.Toplevel(root)
login_window.title("Admin Login")
login_window.geometry("360x280")
login_window.configure(bg="#f4f4f4")
login_window.resizable(True, True)

login_frame = tk.Frame(login_window, bg="#ffffff", bd=2, relief=tk.RIDGE)
login_frame.pack(expand=True, fill="both", padx=20, pady=20)

login_label = tk.Label(login_frame, text="Admin Login", font=("Arial", 16, "bold"), bg="#ffffff", fg="#333333")
login_label.pack(pady=(10, 15))

login_username_label = tk.Label(login_frame, text="Username", font=("Arial", 11), bg="#ffffff")
login_username_label.pack(anchor="w", padx=20)
login_username_entry = tk.Entry(login_frame, width=30)
login_username_entry.pack(padx=20, pady=5)

login_password_label = tk.Label(login_frame, text="Password", font=("Arial", 11), bg="#ffffff")
login_password_label.pack(anchor="w", padx=20)
login_password_entry = tk.Entry(login_frame, show="*", width=30)
login_password_entry.pack(padx=20, pady=5)

login_button = tk.Button(login_frame, text="Login", bg="blue", fg="white", font=("Arial", 11, "bold"), width=20, command=authenticate_admin)
login_button.pack(pady=15)

login_window.protocol("WM_DELETE_WINDOW", root.destroy)
login_window.grab_set()
root.state('zoomed')
footer = tk.Label(
    root,
    text="Smart Retail Analytics System | Developed using Python, SQLite, Pandas & Machine Learning",
    font=("Arial", 9),
    bg="#f4f4f4",
    fg="gray"
)

footer.pack(side=tk.BOTTOM, pady=5)
root.mainloop()