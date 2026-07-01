import os
import sqlite3
import pandas as pd

# Define paths
BASE_DIR = r"c:\Users\binay\OneDrive\Desktop\Data Analytics Projects\Battery Supply Chain & Procurement Analytics"
DB_PATH = os.path.join(BASE_DIR, "data", "sql", "battery_procurement.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "sql", "schema.sql")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

# Connect to SQLite
print(f"Connecting to database at: {DB_PATH}")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Run schema.sql
print(f"Reading schema from: {SCHEMA_PATH}")
with open(SCHEMA_PATH, 'r') as f:
    schema_sql = f.read()

print("Creating tables in database...")
cursor.executescript(schema_sql)
conn.commit()

# Load processed CSVs
tables = [
    "DimSupplier",
    "DimMaterial",
    "DimWarehouse",
    "DimCalendar",
    "Fact_Procurement",
    "Fact_Inventory"
]

for table in tables:
    csv_file = os.path.join(PROCESSED_DIR, f"{table}.csv" if table != "Fact_Procurement" and table != "Fact_Inventory" else f"{table}.csv")
    print(f"Loading {table} from: {csv_file}")
    df = pd.read_csv(csv_file)
    
    # Write to SQL
    # Clean tables first to avoid duplicates if rerun
    cursor.execute(f"DELETE FROM {table}")
    df.to_sql(table, conn, if_exists='append', index=False)
    conn.commit()
    
    # Verify count
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"Successfully loaded {count} rows into {table}.")

conn.close()
print("Database loading completed successfully!")
