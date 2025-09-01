# ==========================
# export_csv.py
# ==========================
# This helper script exports the contents of our SQLite database (data/kpi.sqlite) into a CSV file (data/kpi_monthly.csv).
# A CSV file is easier to open in Excel or share with others.
# ==========================

import sqlite3          # built-in library for SQLite databases
import pandas as pd     # for working with tabular data and saving CSVs

# Connect to the existing SQLite database
con = sqlite3.connect("data/kpi.sqlite")

# Read the full kpi_monthly table into a pandas DataFrame
df = pd.read_sql_query("SELECT * FROM kpi_monthly ORDER BY period;", con)

# Save the DataFrame as a CSV file (no index column, UTF-8 encoding)
df.to_csv("data/kpi_monthly.csv", index=False, encoding="utf-8")

# Confirmation message
print("Saved -> data/kpi_monthly.csv")

# Close the database connection
con.close()
