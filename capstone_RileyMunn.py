# Module 13 - Capstone (Inspection)

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/capstone_retail (1).csv")
print(df.shape)
print(df.head())
print("\nInfo:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDescriptive Statistics:")
print(df.describe())

print("\nProduct Categories:")
print(df["Product Category"].value_counts())

print("Duplicate Rows:")
print(df.duplicated().sum())

print(df["Unit Price"].str.contains("-", na=False).sum())

#  Module 13 Inspection Notes

#  1. 17 missing Order Date values

#  2. 134 missing Region values

#  3. 107 missing Quantity Sold values

#  4. Order Date stored as text

#  5. Unit Price stored as text

#  6. Negative Unit Price values present

#  7. Quantity Sold contains impossible values such as 9999

#  8. Product Category contains capitalization inconsistencies

#  9. Product Category contains extra spaces

#  10. Product Category contains misspellings:
#      - Electronix
#      - furnitu re

#  11. Dataset contains 40 duplicate rows

# Module 14 - Capstone (Data Cleaning)

# Standardize column names - just so that they are easier to reference in my code.
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Remove rows missing order_date - sales trends cant be analyzed without knowing when the transaction actually occurred.
df = df.dropna(subset=["order_date"])

# Convert order_date to datetime - done so that dates can be analyzed.
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# Remove rows where date conversion failed - invalid dates arent able to be used in my time-based analysis.
df = df.dropna(subset=["order_date"])

# Clean unit_price - remove the dollar signs and commas so unit_price can be converted into a number.
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False)

# Convert unit_price to numeric for my revenue calculations.
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

# Save returns for Question 4 - one of my business questions focuses on product returns
returns_df = df[df["unit_price"] < 0].copy()

returns_df["product_category"] = (
    returns_df["product_category"]
    .str.strip()
    .str.title()
)

returns_df["product_category"] = (
    returns_df["product_category"]
    .replace({
        "Electronix": "Electronics",
        "Furnitu Re": "Furniture"
    })
)

# Remove returns from the main sales dataset - done so my revenue analysis reflects completed sales and not refunded transactions.
df = df[df["unit_price"] >= 0]

# Remove impossible quantity values - 9999 is most certainly a data-entry error which would mess up sales analysis.
df = df[df["quantity_sold"] != 9999]

# Fill missing quantities with median - done because only a small part of records are missing and the median is resistent to extreme values.
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].median())

# Clean category names - remove the extra spaces and standardize the capitalization to make sure the categories are grouped correctly.
df["product_category"] = df["product_category"].str.strip().str.title()

# Fix misspellings - fix the known misspellings I found during the inspection stage in module 13.
df["product_category"] = df["product_category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

# Remove duplicates - so that transactions are not counted more than once, preventing inaccurate sales info.
df = df.drop_duplicates()

# Save cleaned data
df.to_csv("data/clean_data.csv", index=False)

print("Cleaning complete.")
print(df.shape)
print(df.isnull().sum())

# Derived columns
df["revenue"] = df["unit_price"] * df["quantity_sold"]
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter

# Descriptive summary
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))

# Business Question 1
# Are there times of the year when sales are noticeably higher or lower? If so, which season generates the most revenue?
# Analysis code:
monthly_revenue = df.groupby("month")["revenue"].sum()
print("\nMonthly Revenue:")
print(monthly_revenue)

# Chart code:
plt.figure(figsize=(10, 5))
monthly_revenue.plot(kind="bar")
plt.title("Revenue by Month")
plt.xlabel("Month")
plt.ylabel("Revenue ($)")
plt.tight_layout()
plt.savefig(
    "charts/revenue_by_month.png",
    dpi=150,
    bbox_inches="tight"
)

plt.show()

# Finding: Revenue seemed to increase as the year progressed, November generated the most revenue at $214,346.35, January the lowest at $122,282.72.
# Sales were strongest during the Holiday season and were weakest during the beginning of the year.

# Business Question 2
# Are a few large purchases responsible for a big share of the total revenue?
# Analysis code: 
threshold = df["revenue"].quantile(0.90)

top_orders = df[df["revenue"] >= threshold]

top_revenue = top_orders["revenue"].sum()
total_revenue = df["revenue"].sum()

revenue_share = (top_revenue / total_revenue) * 100

print("\nQuestion 2 Results:")
print(f"Top 10% Revenue Share: {revenue_share:.2f}%")

# Chart code: 
plt.figure(figsize=(6, 6))

share_data = [
    top_revenue,
    total_revenue - top_revenue
]

labels = [
    "Top 10% Orders",
    "Other Orders"
]

plt.pie(
    share_data,
    labels=labels,
    autopct="%1.1f%%"
)

plt.title("Share of Revenue from Top 10% of Orders")

plt.savefig(
    "charts/revenue_concentration.png",
    dpi=150,
    bbox_inches="tight"
)

plt.show()

# Finding: The top 10% of orders generated 50.45% of total revenue, while the other 90% only generated 49.55%
# Shows that a relativley small number of large purchases contribute a disproportionate share of the overall sales revenue.

# Business Question 3
# Are the more frequently purchased categories also the most profitable?
# Analysis code: 
category_frequency = df.groupby(
    "product_category"
)["quantity_sold"].sum()

category_revenue = df.groupby(
    "product_category"
)["revenue"].sum()

comparison = pd.DataFrame({
    "Quantity Sold": category_frequency,
    "Revenue": category_revenue
})

print("\nQuestion 3 Results:")
print(comparison.sort_values("Revenue", ascending=False))

# Chart code:
plt.figure(figsize=(10, 5))

category_revenue.sort_values(
ascending=False
).plot(kind="bar")

plt.title("Revenue by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Revenue ($)")

plt.tight_layout()

plt.savefig(
"charts/revenue_by_category.png",
dpi=150,
bbox_inches="tight"
)

plt.show()

# Finding: The most frequently purchased category was office supplies with 6800 units, but Electronics made the most revenue at $814,954.27.
# ANswers my question in which the answer is no, most purchased items arent the most profitable.

# Business Question 4
# Are returned products spread evenly across categories, or are they concentrated in a few specific areas?
# Analysis code: 
returns_by_category = returns_df.groupby(
    "product_category"
).size()

print("\nQuestion 4 Results:")
print(
    returns_by_category.sort_values(
        ascending=False
    )
)

# Chart code:
plt.figure(figsize=(10,5))

returns_by_category.sort_values(
    ascending=False
).plot(kind="bar")

plt.title("Returns by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Number of Returns")

plt.tight_layout()

plt.savefig(
    "charts/returns_by_category.png",
    dpi=150,
    bbox_inches="tight"
)

plt.show()

# Finding: Returns are not spread evenly across different categories. Furniture ha dthe highest amount at 50 returns, while the next highest (office supplies) only had 17.
# Returns were heavily concentrated in one category.
