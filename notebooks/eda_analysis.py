import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Define paths
BASE_DIR = r"c:\Users\binay\OneDrive\Desktop\Data Analytics Projects\Battery Supply Chain & Procurement Analytics"
DB_PATH = os.path.join(BASE_DIR, "data", "sql", "battery_procurement.db")
MOCKUPS_DIR = os.path.join(BASE_DIR, "images", "dashboard_mockups")
os.makedirs(MOCKUPS_DIR, exist_ok=True)

# Connect to database
print("Connecting to database for EDA...")
conn = sqlite3.connect(DB_PATH)

# Set global matplotlib styles for professional look
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.edgecolor'] = '#CCCCCC'
plt.rcParams['axes.linewidth'] = 0.8

# 1. Monthly Sourcing Spend Trend
print("Generating Monthly Spend Trend chart...")
query_monthly = """
SELECT 
    c.Year || '-' || SUBSTR('0' || c.Month, -2, 2) AS YearMonth,
    SUM(f.Total_Cost) / 1000000.0 AS Spend_Millions
FROM Fact_Procurement f
JOIN DimCalendar c ON f.Order_Date = c.Date
GROUP BY c.Year, c.Month
ORDER BY c.Year, c.Month;
"""
df_monthly = pd.read_sql_query(query_monthly, conn)

fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
ax.plot(df_monthly['YearMonth'], df_monthly['Spend_Millions'], color='#007BFF', marker='o', linewidth=2, markersize=4)
ax.set_title("Monthly Procurement Spend Trend (2021 - 2026)", fontsize=12, fontweight='bold', pad=15)
ax.set_xlabel("Timeline (Year-Month)")
ax.set_ylabel("Spend (USD Millions)")
# Thin grid lines
ax.grid(True, linestyle='--', alpha=0.5, color='#E0E0E0')
# Rotate labels
plt.xticks(rotation=45, ha='right')
# Select every 3rd label for readability
ticks = ax.get_xticks()
ax.set_xticks(ticks[::3])
plt.tight_layout()
plt.savefig(os.path.join(MOCKUPS_DIR, "monthly_spend_trend.png"), bbox_inches='tight')
plt.close()


# 2. Country-wise Sourcing Spend
print("Generating Country Spend chart...")
query_country = """
SELECT 
    s.Country,
    SUM(f.Total_Cost) / 1000000.0 AS Spend_Millions
FROM Fact_Procurement f
JOIN DimSupplier s ON f.Supplier_ID = s.Supplier_ID
GROUP BY s.Country
ORDER BY Spend_Millions DESC
LIMIT 8;
"""
df_country = pd.read_sql_query(query_country, conn)

fig, ax = plt.subplots(figsize=(8, 4), dpi=300)
colors = ['#1D3557', '#457B9D', '#A8DADC', '#F1FAEE', '#E63946', '#2A9D8F', '#E9C46A', '#F4A261']
ax.bar(df_country['Country'], df_country['Spend_Millions'], color=colors[:len(df_country)], edgecolor='#CED4DA')
ax.set_title("Top 8 Sourcing Countries by Spend", fontsize=12, fontweight='bold', pad=15)
ax.set_xlabel("Country")
ax.set_ylabel("Spend (USD Millions)")
ax.grid(axis='y', linestyle='--', alpha=0.5, color='#E0E0E0')
plt.tight_layout()
plt.savefig(os.path.join(MOCKUPS_DIR, "country_wise_spend.png"), bbox_inches='tight')
plt.close()


# 3. Category-wise Sourcing Spend
print("Generating Category Spend chart...")
query_category = """
SELECT 
    m.Category,
    SUM(f.Total_Cost) / 1000000.0 AS Spend_Millions
FROM Fact_Procurement f
JOIN DimMaterial m ON f.Material_ID = m.Material_ID
GROUP BY m.Category;
"""
df_category = pd.read_sql_query(query_category, conn)

fig, ax = plt.subplots(figsize=(6, 6), dpi=300)
pie_colors = ['#4361EE', '#3F37C9', '#4CC9F0']
ax.pie(df_category['Spend_Millions'], labels=df_category['Category'], autopct='%1.1f%%', 
       startangle=90, colors=pie_colors, textprops={'fontsize': 10, 'weight': 'bold'}, 
       wedgeprops={'edgecolor': 'white', 'linewidth': 1.5})
ax.set_title("Sourcing Spend Distribution by Component Category", fontsize=12, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig(os.path.join(MOCKUPS_DIR, "category_wise_spend.png"), bbox_inches='tight')
plt.close()


# 4. Supplier Performance Rankings (Top 10)
print("Generating Supplier Scorecard chart...")
query_supplier = """
SELECT 
    s.Supplier_Name,
    AVG(f.Supplier_Performance_Score) AS Avg_Score
FROM Fact_Procurement f
JOIN DimSupplier s ON f.Supplier_ID = s.Supplier_ID
GROUP BY s.Supplier_ID
ORDER BY Avg_Score DESC
LIMIT 10;
"""
df_supplier = pd.read_sql_query(query_supplier, conn)

fig, ax = plt.subplots(figsize=(8, 4), dpi=300)
ax.barh(df_supplier['Supplier_Name'], df_supplier['Avg_Score'], color='#2A9D8F', edgecolor='#CED4DA')
ax.set_title("Top 10 Suppliers by Performance Score", fontsize=12, fontweight='bold', pad=15)
ax.set_xlabel("Average Performance Score (Out of 100)")
ax.set_ylabel("Supplier")
ax.set_xlim(85, 101)  # Zoom in on scores to show differences
ax.grid(axis='x', linestyle='--', alpha=0.5, color='#E0E0E0')
# Invert y-axis to list highest first
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(os.path.join(MOCKUPS_DIR, "supplier_performance_scorecard.png"), bbox_inches='tight')
plt.close()


# 5. Lead Time Distribution by Material
print("Generating Lead Time Distribution chart...")
query_leadtime = """
SELECT 
    m.Material_Name,
    AVG(f.Lead_Time) AS Avg_Lead_Time,
    m.Lead_Time AS Target_Lead_Time
FROM Fact_Procurement f
JOIN DimMaterial m ON f.Material_ID = m.Material_ID
GROUP BY m.Material_ID
ORDER BY Avg_Lead_Time DESC;
"""
df_leadtime = pd.read_sql_query(query_leadtime, conn)

fig, ax = plt.subplots(figsize=(9, 4), dpi=300)
x_indexes = range(len(df_leadtime))
width = 0.35

ax.bar([x - width/2 for x in x_indexes], df_leadtime['Avg_Lead_Time'], width=width, label='Actual Average', color='#457B9D')
ax.bar([x + width/2 for x in x_indexes], df_leadtime['Target_Lead_Time'], width=width, label='Target Parameter', color='#E63946')

ax.set_title("Actual vs Target Lead Times by Material (Days)", fontsize=12, fontweight='bold', pad=15)
ax.set_xticks(x_indexes)
ax.set_xticklabels(df_leadtime['Material_Name'])
ax.set_ylabel("Days")
ax.legend()
ax.grid(axis='y', linestyle='--', alpha=0.5, color='#E0E0E0')
plt.tight_layout()
plt.savefig(os.path.join(MOCKUPS_DIR, "lead_time_distribution.png"), bbox_inches='tight')
plt.close()


# 6. Inventory Warehouse Distribution
print("Generating Inventory Stock Levels chart...")
query_inventory = """
SELECT 
    w.Warehouse_Name,
    SUM(fi.Current_Stock) AS Total_Stock,
    SUM(fi.Safety_Stock) AS Total_Safety_Stock
FROM Fact_Inventory fi
JOIN DimWarehouse w ON fi.Warehouse_ID = w.Warehouse_ID
WHERE fi.Date = '2026-06-30'
GROUP BY fi.Warehouse_ID;
"""
df_inventory = pd.read_sql_query(query_inventory, conn)

fig, ax = plt.subplots(figsize=(8, 4), dpi=300)
x_indexes = range(len(df_inventory))
width = 0.35

ax.bar([x - width/2 for x in x_indexes], df_inventory['Total_Stock'], width=width, label='Current Stock', color='#2A9D8F')
ax.bar([x + width/2 for x in x_indexes], df_inventory['Total_Safety_Stock'], width=width, label='Safety Stock Target', color='#F4A261')

ax.set_title("Current Stock Levels vs Safety Stock Targets by Warehouse", fontsize=12, fontweight='bold', pad=15)
ax.set_xticks(x_indexes)
ax.set_xticklabels(df_inventory['Warehouse_Name'])
ax.set_ylabel("Total Units")
ax.legend()
ax.grid(axis='y', linestyle='--', alpha=0.5, color='#E0E0E0')
plt.tight_layout()
plt.savefig(os.path.join(MOCKUPS_DIR, "inventory_warehouse_distribution.png"), bbox_inches='tight')
plt.close()

conn.close()
print("EDA Visualizations created and saved to images/dashboard_mockups/")
