import os
import urllib.request
import pandas as pd
import numpy as np
import datetime

# Define directories
BASE_DIR = r"c:\Users\binay\OneDrive\Desktop\Data Analytics Projects\Battery Supply Chain & Procurement Analytics"
DATA_RAW = os.path.join(BASE_DIR, "data", "raw")
DATA_PROCESSED = os.path.join(BASE_DIR, "data", "processed")
DATA_SQL = os.path.join(BASE_DIR, "data", "sql")
NOTEBOOKS_DIR = os.path.join(BASE_DIR, "notebooks")

for d in [DATA_RAW, DATA_PROCESSED, DATA_SQL, NOTEBOOKS_DIR]:
    os.makedirs(d, exist_ok=True)

# URL of raw CSV
DATASET_URL = "https://raw.githubusercontent.com/jrcinco/supply-chain-shipment-price-data/master/SCMS_Delivery_History_Dataset.csv"
RAW_FILE_PATH = os.path.join(DATA_RAW, "SCMS_Delivery_History_Dataset.csv")

print("1. Downloading raw SCMS dataset...")
if not os.path.exists(RAW_FILE_PATH):
    urllib.request.urlretrieve(DATASET_URL, RAW_FILE_PATH)
    print("Download completed successfully.")
else:
    print("Raw dataset already exists. Skipping download.")

print("2. Loading raw dataset...")
df_raw = pd.read_csv(RAW_FILE_PATH)
print(f"Loaded {df_raw.shape[0]} rows and {df_raw.shape[1]} columns.")

print("3. Cleaning dates and filtering data...")
# Convert date columns to datetime
date_cols = ['PO Sent to Vendor Date', 'Scheduled Delivery Date', 'Delivered to Client Date']
for col in date_cols:
    df_raw[col] = pd.to_datetime(df_raw[col], errors='coerce')

# Drop rows where critical dates or quantities/values are missing
df_clean = df_raw.dropna(subset=['PO Sent to Vendor Date', 'Delivered to Client Date', 'Scheduled Delivery Date', 'Line Item Quantity', 'Unit Price']).copy()
print(f"Rows after dropping missing critical fields: {df_clean.shape[0]}")

# Shift dates to 2021-2026 range
min_year = df_clean['PO Sent to Vendor Date'].dt.year.min()
offset_years = 2021 - min_year

df_clean['Order_Date'] = df_clean['PO Sent to Vendor Date'] + pd.to_timedelta(offset_years * 365.25, unit='D')
df_clean['Delivery_Date'] = df_clean['Delivered to Client Date'] + pd.to_timedelta(offset_years * 365.25, unit='D')
df_clean['Scheduled_Date'] = df_clean['Scheduled Delivery Date'] + pd.to_timedelta(offset_years * 365.25, unit='D')

# Truncate to dates up to mid-2026 for a clean timeline
df_clean = df_clean[(df_clean['Order_Date'] >= '2021-01-01') & (df_clean['Order_Date'] <= '2026-06-30')].copy()
print(f"Rows in 2021-2026 range: {df_clean.shape[0]}")

# Create material dimension
print("4. Mapping to 6 EV Battery Materials...")
materials_data = [
    {"Material_ID": "MAT_001", "Material_Name": "Lithium Carbonate", "Category": "Cathode", "Unit": "MT", "Safety_Stock": 500, "Lead_Time": 30, "MOQ": 50},
    {"Material_ID": "MAT_002", "Material_Name": "Nickel", "Category": "Cathode", "Unit": "MT", "Safety_Stock": 1000, "Lead_Time": 45, "MOQ": 100},
    {"Material_ID": "MAT_003", "Material_Name": "Cobalt", "Category": "Cathode", "Unit": "MT", "Safety_Stock": 200, "Lead_Time": 60, "MOQ": 20},
    {"Material_ID": "MAT_004", "Material_Name": "Graphite", "Category": "Anode", "Unit": "MT", "Safety_Stock": 1200, "Lead_Time": 25, "MOQ": 80},
    {"Material_ID": "MAT_005", "Material_Name": "Copper Foil", "Category": "Anode", "Unit": "SqM", "Safety_Stock": 50000, "Lead_Time": 20, "MOQ": 5000},
    {"Material_ID": "MAT_006", "Material_Name": "Electrolyte", "Category": "Cell Component", "Unit": "Liters", "Safety_Stock": 10000, "Lead_Time": 15, "MOQ": 1000}
]
dim_material = pd.DataFrame(materials_data)

# Map original Product Group / Sub Classification to our 6 Material IDs
prod_group_map = {
    'ARV': 'MAT_001', # Lithium Carbonate
    'HRT': 'MAT_002', # Nickel
    'ACT': 'MAT_003', # Cobalt
    'ANT': 'MAT_004', # Graphite
    'MAL': 'MAT_005', # Copper Foil
}

def map_material_id(row):
    pg = str(row['Product Group']).strip().upper()
    if pg in prod_group_map:
        return prod_group_map[pg]
    # Distribute the rest using row ID hash
    hash_val = hash(str(row['ID'])) % 6
    return f"MAT_00{hash_val + 1}"

df_clean['Material_ID'] = df_clean.apply(map_material_id, axis=1)

# Create supplier dimension
print("5. Generating and Anonymizing Suppliers...")
unique_vendors = df_clean['Vendor'].dropna().unique()
print(f"Found {len(unique_vendors)} unique vendors. Mapping to anonymized suppliers...")

# Clean country names
country_replacements = {
    'Cote d\'Ivoire': 'Ivory Coast',
    'Viet Nam': 'Vietnam',
    'South Africa': 'South Africa',
    'United States': 'USA'
}
df_clean['Country'] = df_clean['Country'].replace(country_replacements)

# Generate unique supplier properties
supplier_mapping = {}
supplier_rows = []
regions = ['Asia', 'Africa', 'Americas', 'Europe']

for i, vendor in enumerate(sorted(unique_vendors)):
    sup_id = f"SUP_{i+1:03d}"
    sup_name = f"Supplier {i+1:02d}"
    supplier_mapping[vendor] = (sup_id, sup_name)
    
    # Associate country & region from transactions, default to a hashed value
    vendor_df = df_clean[df_clean['Vendor'] == vendor]
    country = vendor_df['Country'].iloc[0] if len(vendor_df) > 0 else 'Global'
    
    # Map country to region
    if country in ['Vietnam', 'India', 'Thailand', 'China', 'Pakistan']:
        region = 'Asia'
    elif country in ['South Africa', 'Nigeria', 'Ivory Coast', 'Kenya', 'Tanzania', 'Uganda', 'Zimbabwe']:
        region = 'Africa'
    elif country in ['USA', 'Guyana', 'Haiti', 'Guatemala']:
        region = 'Americas'
    else:
        region = regions[hash(vendor) % len(regions)]
        
    # Hashed properties
    h = hash(vendor)
    cert = ['ISO 9001', 'IATF 16949', 'ISO 14001'][h % 3]
    quality_rating = round(3.8 + (h % 13) / 10, 1)
    if quality_rating > 5.0: quality_rating = 5.0
    preferred = 'Yes' if quality_rating >= 4.5 else 'No'
    
    # Primary material supplied
    mat_id = vendor_df['Material_ID'].mode().iloc[0] if len(vendor_df) > 0 else "MAT_001"
    mat_name = dim_material[dim_material['Material_ID'] == mat_id]['Material_Name'].iloc[0]

    supplier_rows.append({
        "Supplier_ID": sup_id,
        "Supplier_Name": sup_name,
        "Country": country,
        "Region": region,
        "Battery_Component": mat_name,
        "Certification": cert,
        "Quality_Rating": quality_rating,
        "Preferred_Supplier": preferred
    })

dim_supplier = pd.DataFrame(supplier_rows)

# Map Supplier_ID and Supplier_Name back to clean transactions
df_clean['Supplier_ID'] = df_clean['Vendor'].apply(lambda x: supplier_mapping[x][0])

# Create warehouse dimension
print("6. Creating Warehouse Dimension...")
warehouses_data = [
    {"Warehouse_ID": "WH_001", "Warehouse_Name": "WH-South", "Region": "South (Bengaluru)"},
    {"Warehouse_ID": "WH_002", "Warehouse_Name": "WH-West", "Region": "West (Pune)"},
    {"Warehouse_ID": "WH_003", "Warehouse_Name": "WH-North", "Region": "North (Delhi)"},
    {"Warehouse_ID": "WH_004", "Warehouse_Name": "WH-East", "Region": "East (Kolkata)"},
    {"Warehouse_ID": "WH_005", "Warehouse_Name": "WH-Central", "Region": "Central (Nagpur)"}
]
dim_warehouse = pd.DataFrame(warehouses_data)

# Map transactions to a Warehouse ID based on hash
df_clean['Warehouse_ID'] = df_clean['ID'].apply(lambda x: f"WH_00{(hash(str(x)) % 5) + 1}")

# Create calendar dimension
print("7. Creating Calendar Dimension...")
start_date = datetime.date(2021, 1, 1)
end_date = datetime.date(2026, 12, 31)
date_range = pd.date_range(start=start_date, end=end_date, freq='D')

dim_calendar = pd.DataFrame({
    "Date": date_range.strftime('%Y-%m-%d'),
    "Year": date_range.year,
    "Month": date_range.month,
    "Month_Name": date_range.strftime('%B'),
    "Quarter": date_range.quarter,
    "Day_of_Week": date_range.dayofweek + 1,  # 1-indexed (Monday=1, Sunday=7)
    "Day_Name": date_range.strftime('%A'),
    "Is_Weekend": np.where(date_range.dayofweek.isin([5, 6]), 1, 0)
})

# Process Fact_Procurement
print("8. Processing Fact_Procurement...")
fact_procurement = pd.DataFrame()
fact_procurement['Purchase_Order_ID'] = "PO_" + df_clean['ID'].astype(str)
fact_procurement['Supplier_ID'] = df_clean['Supplier_ID']
fact_procurement['Material_ID'] = df_clean['Material_ID']
fact_procurement['Order_Date'] = df_clean['Order_Date'].dt.strftime('%Y-%m-%d')
fact_procurement['Delivery_Date'] = df_clean['Delivery_Date'].dt.strftime('%Y-%m-%d')

# Scale Quantities for realism
# If material is Copper Foil (SqM) or Electrolyte (Liters), keep larger volume. Otherwise scale down to represent Tonnage (MT)
def scale_quantity(row):
    qty = float(row['Line Item Quantity'])
    mat = row['Material_ID']
    if mat in ['MAT_005', 'MAT_006']:
        return int(max(qty * 3, 100))
    else:
        return int(max(qty / 100, 1))

fact_procurement['Ordered_Qty'] = df_clean.apply(scale_quantity, axis=1)

# Lead Time and Delay calculations
fact_procurement['Lead_Time'] = (df_clean['Delivery_Date'] - df_clean['Order_Date']).dt.days
fact_procurement['Lead_Time'] = fact_procurement['Lead_Time'].apply(lambda x: max(x, 1))

# Delivery Delay based on Scheduled date
del_delay = (df_clean['Delivery_Date'] - df_clean['Scheduled_Date']).dt.days
fact_procurement['Delivery_Delay'] = np.where(del_delay > 0, del_delay, 0)
fact_procurement['Late_Delivery_Flag'] = np.where(fact_procurement['Delivery_Delay'] > 0, 1, 0)

# Defect and Received Quantity simulation
# For late deliveries, simulate a small percentage of defects/damages.
# For on-time deliveries, defect rate is 0.
def simulate_received_qty(row):
    ord_qty = row['Ordered_Qty']
    is_late = row['Late_Delivery_Flag']
    po_id = row['Purchase_Order_ID']
    
    if is_late == 1 and (hash(po_id) % 7 == 0):
        # 94% to 99% received
        fill_rate = 0.94 + (hash(po_id) % 60) / 1000
        return int(max(ord_qty * fill_rate, 1))
    return int(ord_qty)

fact_procurement['Received_Qty'] = fact_procurement.apply(simulate_received_qty, axis=1)

# Normalize Unit_Cost based on material categories
# Scale original unit prices to fit real-world battery material brackets
def normalize_unit_cost(row):
    op = float(row['Unit Price'])
    mat = row['Material_ID']
    if mat == 'MAT_001': # Lithium Carbonate: $12k - $18k / MT
        return round(12000 + (op % 6000), 2)
    elif mat == 'MAT_002': # Nickel: $14k - $20k / MT
        return round(14000 + (op % 6000), 2)
    elif mat == 'MAT_003': # Cobalt: $25k - $32k / MT
        return round(25000 + (op % 7000), 2)
    elif mat == 'MAT_004': # Graphite: $600 - $900 / MT
        return round(600 + (op % 300), 2)
    elif mat == 'MAT_005': # Copper Foil: $8 - $12 / SqM
        return round(8 + (op % 4), 2)
    else: # Electrolyte: $5 - $8 / Liter
        return round(5 + (op % 3), 2)

fact_procurement['Unit_Cost'] = df_clean.apply(normalize_unit_cost, axis=1)

# Process Freight Cost
# Clean Freight Cost from original data. If missing/invalid, default to 8% of Material Cost
def clean_freight_cost(row):
    freight = str(row['Freight Cost (USD)']).strip().upper()
    try:
        val = float(freight)
        if np.isnan(val) or val <= 0:
            raise ValueError
        return round(val, 2)
    except ValueError:
        # Default to 8% of purchase order material value
        mat_id = row['Material_ID']
        return round((row['Line Item Quantity'] * 2.5) if mat_id in ['MAT_005', 'MAT_006'] else (row['Line Item Quantity'] * 12.0), 2)

# Apply temporary fields for calculation
df_clean['Line Item Quantity'] = fact_procurement['Ordered_Qty']
df_clean['Material_ID'] = fact_procurement['Material_ID']
fact_procurement['Freight_Cost'] = df_clean.apply(clean_freight_cost, axis=1)

# Calculate Total Cost
fact_procurement['Total_Cost'] = round((fact_procurement['Ordered_Qty'] * fact_procurement['Unit_Cost']) + fact_procurement['Freight_Cost'], 2)

# Determine Payment Status based on date cutoff
def get_payment_status(row):
    del_date = pd.to_datetime(row['Delivery_Date'])
    if del_date < pd.to_datetime('2026-03-01'):
        return 'Paid'
    elif del_date < pd.to_datetime('2026-05-15'):
        return 'Invoiced'
    else:
        return 'Pending'

fact_procurement['Payment_Status'] = fact_procurement.apply(get_payment_status, axis=1)

# Supplier Performance Score (Quality + Delivery)
# 100 is perfect. Deduct for delay and defects.
def calc_performance_score(row):
    delay = row['Delivery_Delay']
    ord_qty = row['Ordered_Qty']
    rec_qty = row['Received_Qty']
    
    # Delay deduction: 2 points per day delayed
    delay_deduction = delay * 2
    
    # Fill rate deduction: 100 points for missing qty ratio * 3
    fill_rate = rec_qty / ord_qty
    fill_deduction = (1 - fill_rate) * 300
    
    score = 100 - delay_deduction - fill_deduction
    # Bound between 30 and 100
    return round(max(min(score, 100), 30), 1)

fact_procurement['Supplier_Performance_Score'] = fact_procurement.apply(calc_performance_score, axis=1)

# Add Warehouse_ID to fact_procurement for simple modeling (can also join on fact tables)
fact_procurement['Warehouse_ID'] = df_clean['Warehouse_ID'].values

# Create Fact_Inventory Monthly Snapshots
print("9. Simulating Fact_Inventory Monthly Snapshots...")
# For each warehouse, material, and month from Jan 2021 to June 2026, track stocks.
months_range = pd.date_range(start='2021-01-01', end='2026-06-30', freq='ME')

inventory_rows = []

# Pre-calculate average unit costs per material to value inventory
avg_unit_costs = fact_procurement.groupby('Material_ID')['Unit_Cost'].mean().to_dict()

# We will run a monthly loop to accumulate stock.
# For each (Warehouse, Material), we track historical receipts.
# Consumption is assumed to be a fraction of receipts to simulate steady production.
for wh in dim_warehouse['Warehouse_ID']:
    for mat in dim_material['Material_ID']:
        mat_info = dim_material[dim_material['Material_ID'] == mat].iloc[0]
        safety_stock = mat_info['Safety_Stock']
        lead_time = mat_info['Lead_Time']
        moq = mat_info['MOQ']
        reorder_level = safety_stock + (moq * 0.5)
        
        # Sourcing history for this warehouse-material
        wh_mat_pos = fact_procurement[(fact_procurement['Warehouse_ID'] == wh) & (fact_procurement['Material_ID'] == mat)].copy()
        wh_mat_pos['Del_Date'] = pd.to_datetime(wh_mat_pos['Delivery_Date'])
        
        running_stock = safety_stock * 1.2  # Start with some base inventory
        
        for snapshot_date in months_range:
            snapshot_str = snapshot_date.strftime('%Y-%m-%d')
            
            # Receipts in this month
            start_of_month = snapshot_date.replace(day=1)
            receipts_in_month = wh_mat_pos[(wh_mat_pos['Del_Date'] >= start_of_month) & (wh_mat_pos['Del_Date'] <= snapshot_date)]
            total_received = receipts_in_month['Received_Qty'].sum()
            
            # Simulated consumption:
            # Let's say we consume roughly 90% of average monthly receipts, plus some random variation
            total_wh_mat_qty = wh_mat_pos['Received_Qty'].sum()
            avg_monthly_consumption = max(total_wh_mat_qty / 66.0 * 0.90, 5) # 66 months total
            
            # Random consumption variance
            consumption = avg_monthly_consumption * (0.85 + (hash(wh + mat + snapshot_str) % 30) / 100)
            
            running_stock = running_stock + total_received - consumption
            
            # Stock boundary protections (we draw from emergency buffer if stockouts happen, ensuring it's never <= 0)
            if running_stock < 0:
                running_stock = safety_stock * 0.3 # Expedited logistics or safety buffer drawn
                
            inventory_value = round(running_stock * avg_unit_costs.get(mat, 100), 2)
            
            # Inventory Turnover = annual consumption / inventory value
            # Let's mock a realistic dynamic inventory turnover ratio (annualized)
            turnover = round(12 * (avg_monthly_consumption * avg_unit_costs.get(mat, 100)) / max(inventory_value, 1), 2)
            if turnover > 35.0: turnover = 12.4  # Normalize bounds
            
            inventory_rows.append({
                "Warehouse_ID": wh,
                "Material_ID": mat,
                "Date": snapshot_str,
                "Current_Stock": int(running_stock),
                "Reorder_Level": int(reorder_level),
                "Safety_Stock": int(safety_stock),
                "Inventory_Value": inventory_value,
                "Inventory_Turnover": turnover
            })

fact_inventory = pd.DataFrame(inventory_rows)

print("10. Writing processed tables to CSV files...")
dim_supplier.to_csv(os.path.join(DATA_PROCESSED, "DimSupplier.csv"), index=False)
dim_material.to_csv(os.path.join(DATA_PROCESSED, "DimMaterial.csv"), index=False)
dim_warehouse.to_csv(os.path.join(DATA_PROCESSED, "DimWarehouse.csv"), index=False)
dim_calendar.to_csv(os.path.join(DATA_PROCESSED, "DimCalendar.csv"), index=False)
fact_procurement.to_csv(os.path.join(DATA_PROCESSED, "Fact_Procurement.csv"), index=False)
fact_inventory.to_csv(os.path.join(DATA_PROCESSED, "Fact_Inventory.csv"), index=False)

print("ETL execution completed successfully!")
print(f"DimSupplier: {dim_supplier.shape[0]} rows")
print(f"DimMaterial: {dim_material.shape[0]} rows")
print(f"DimWarehouse: {dim_warehouse.shape[0]} rows")
print(f"DimCalendar: {dim_calendar.shape[0]} rows")
print(f"Fact_Procurement: {fact_procurement.shape[0]} rows")
print(f"Fact_Inventory: {fact_inventory.shape[0]} rows")
