# Module 13 - Capstone

import pandas as pd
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

