import numpy as np
import pandas as pd

# --------------------------
# Step 1: Create Sample Data
# --------------------------
orders_data = {
    "OrderID": [101, 102, 103, 104, 105, 106, 107, 108],
    "CustomerID": [1, 2, 3, 1, 4, 2, 3, 4],
    "ProductID": [201, 202, 203, 201, 204, 202, 203, 204],
    "Quantity": [2, 1, 3, 1, 2, 1, 2, 1],
    "Price": [1000, 1200, 2400, 1000, 3000, 1200, 2400, 3000],
    "OrderDate": [
        "2025-01-05", "2025-01-10", "2025-01-15", "2025-02-01",
        "2025-02-10", "2025-02-20", "2025-03-05", "2025-03-10"
    ]
}

products_data = {
    "ProductID": [201, 202, 203, 204],
    "ProductName": ["Laptop", "Mobile", "Headphones", "Keyboard"],
    "Category": ["Electronics", "Electronics", "Accessories", "Accessories"],
    "Cost": [300, 600, 290, 500]
}

customers_data = {
    "CustomerID": [1, 2, 3, 4],
    "Name": ["Ali", "Sara", "Hamza", "Zoya"],
    "City": ["Karachi", "Lahore", "Islamabad", "Karachi"],
    "Phone Number": ["03107599833", "03456789866", "03425678765", "03457229876"]
}

returns_data = {
    "OrderID": [103, 105, 107],
    "ProductID": [203, 204, 203],
    "ReturnQuantity": [1, 1, 1]
}

# --------------------------
# Step 2: Create DataFrames
# --------------------------
orders = pd.DataFrame(orders_data)
products = pd.DataFrame(products_data)
customers = pd.DataFrame(customers_data)
returns = pd.DataFrame(returns_data)

# --------------------------
# Step 3: Merge DataFrames
# --------------------------
df = pd.merge(orders, products, on="ProductID",
              how="left")       # Add product info
df = pd.merge(df, customers, on="CustomerID",
              how="left")        # Add customer info
# Add returns info
df = pd.merge(df, returns, on=["OrderID", "ProductID"], how="left")

# Fill missing ReturnQuantity with 0 (no returns)
df["ReturnQuantity"].fillna(0, inplace=True)

# --------------------------
# Step 4: Clean Data
# --------------------------
df.drop_duplicates(inplace=True)
df.fillna(0, inplace=True)
df = df[df['Quantity'] > 0]   # Remove rows with zero quantity
df = df[df['Price'] > 0]      # Remove rows with zero price

# --------------------------
# Step 5: Add Calculated Columns
# --------------------------
# Total sale per order
df["TotalSale"] = df["Quantity"] * df["Price"]
df["Profit"] = df["Quantity"] * \
    (df["Price"] - df["Cost"])           # Profit per order
df["ReturnAmount"] = df["ReturnQuantity"] * \
    (df["Price"] - df["Cost"])            # Amount lost due to returns
# Net profit after returns
df["NetProfit"] = df["Profit"] - df["ReturnAmount"]
# Convert to datetime
df["OrderDate"] = pd.to_datetime(df["OrderDate"])
df["Month"] = df["OrderDate"].dt.month
df["Year"] = df["OrderDate"].dt.year

# --------------------------
# Step 6: Define Analysis Functions
# --------------------------

# Monthly sales analysis


def monthly_sales_analysis(df):
    result = df.groupby(["Month", "Year"])["NetProfit"].sum().reset_index()
    result.rename(columns={"NetProfit": "MonthlyTotalSale"}, inplace=True)
    return result

# Monthly profit analysis


def monthly_profit_analysis(df):
    result = df.groupby(["Month", "Year"])["NetProfit"].sum().reset_index()
    result.rename(columns={"NetProfit": "Monthly Profit"}, inplace=True)
    return result

# Top selling products


def top_products(df, top_n=4):
    result = df.groupby("ProductName")["TotalSale"].sum(
    ).sort_values(ascending=False).head(top_n)
    return result

# Top categories by total sales


def top_categories(df):
    result = df.groupby("Category")[
        "TotalSale"].sum().sort_values(ascending=False)
    return result

# Top customers by total purchase


def top_customers(df, top_n=4):
    result = df.groupby("CustomerID")["TotalSale"].sum(
    ).sort_values(ascending=False).head(top_n)
    return result

# Sales by city


def city_sales_analysis(df):
    result = df.groupby("City")["TotalSale"].sum().sort_values(ascending=False)
    return result

# Best month based on total sales


def best_month(df):
    monthly = monthly_sales_analysis(df)
    best = monthly.loc[monthly["MonthlyTotalSale"].idxmax()]
    return best["Year"], best["Month"], best["MonthlyTotalSale"]

# Product return rate analysis


def product_return_rate(df):
    df["ReturnRate"] = df["ReturnQuantity"] / df["Quantity"] * 100
    top_returns = df.groupby("ProductName")[
        "ReturnRate"].mean().sort_values(ascending=False)
    return top_returns

# --------------------------
# Step 7: Perform Analysis
# --------------------------


# Average profit per order
average_profit = np.mean(df["NetProfit"])
print(f"\nAverage Profit per Order: {average_profit:.2f}")

# Products contributing >20% of total sales
total_sales = df["TotalSale"].sum()
df["SalesContribution"] = df["TotalSale"] / total_sales * 100
high_contrib_products = df[df["SalesContribution"]
                           > 20]["ProductName"].unique()
print(
    f"\nProducts contributing more than 20% of sales: {high_contrib_products}")

# Best month
year, month, value = best_month(df)
print(f"\nBest month is {month}/{year} with total sales = {value}")

# Top returned products
returns_rate = product_return_rate(df)
print("\nTop Products by Return Rate:\n", returns_rate)

# --------------------------
# Step 8: Interactive Menu for Analysis
# --------------------------
while True:
    print("\nChoose Analysis Option:")
    print("1. Monthly Sales")
    print("2. Monthly Profit")
    print("3. Top Products")
    print("4. Top Categories")
    print("5. Top Customers")
    print("6. City Sales")
    print("7. Exit")

    choice = input("Enter choice (1-7): ")

    if choice == "1":
        print("\nMonthly Sales:\n", monthly_sales_analysis(df))
    elif choice == "2":
        print("\nMonthly Profit:\n", monthly_profit_analysis(df))
    elif choice == "3":
        print("\nTop Products:\n", top_products(df))
    elif choice == "4":
        print("\nTop Categories:\n", top_categories(df))
    elif choice == "5":
        print("\nTop Customers:\n", top_customers(df))
    elif choice == "6":
        print("\nCity Sales:\n", city_sales_analysis(df))
    elif choice == "7":
        print("Exiting program...")
        break
    else:
        print("Invalid choice! Try again.")

# --------------------------
# Step 9: Export Reports to CSV
# --------------------------
df.to_csv("final_sales_report.csv", index=False)
monthly_sales_analysis(df).to_csv("monthly_sales.csv", index=False)
monthly_profit_analysis(df).to_csv("monthly_profit.csv", index=False)
top_products(df).to_csv("top_products.csv")
top_categories(df).to_csv("top_categories.csv")
top_customers(df).to_csv("top_customers.csv")
city_sales_analysis(df).to_csv("city_sales.csv")

# --------------------------
# Step 10: Summary Report using Python I/O
# --------------------------
with open("summary_report.txt", "w") as file:
    file.write("=== E-commerce Sales Summary ===\n\n")
    file.write(f"Average Profit per Order: {average_profit:.2f}\n")
    file.write(f"Best Month: {month}/{year} with Sales = {value}\n")
    file.write("Products contributing >20% of sales:\n")
    for p in high_contrib_products:
        file.write(f"- {p}\n")
    file.write("\nTop Products by Return Rate:\n")
    for product, rate in returns_rate.items():
        file.write(f"{product}: {rate:.2f}%\n")

print("\nAll reports exported successfully!")
