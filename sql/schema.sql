-- schema.sql
-- Star Schema Data Warehouse for Battery Supply Chain & Procurement Analytics

-- Dimension Tables
CREATE TABLE IF NOT EXISTS DimSupplier (
    Supplier_ID VARCHAR(50) PRIMARY KEY,
    Supplier_Name VARCHAR(100) NOT NULL,
    Country VARCHAR(100),
    Region VARCHAR(50),
    Battery_Component VARCHAR(100),
    Certification VARCHAR(50),
    Quality_Rating REAL,
    Preferred_Supplier VARCHAR(3)
);

CREATE TABLE IF NOT EXISTS DimMaterial (
    Material_ID VARCHAR(50) PRIMARY KEY,
    Material_Name VARCHAR(100) NOT NULL,
    Category VARCHAR(50),
    Unit VARCHAR(20),
    Safety_Stock INTEGER,
    Lead_Time INTEGER,
    MOQ INTEGER
);

CREATE TABLE IF NOT EXISTS DimWarehouse (
    Warehouse_ID VARCHAR(50) PRIMARY KEY,
    Warehouse_Name VARCHAR(100) NOT NULL,
    Region VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS DimCalendar (
    Date VARCHAR(20) PRIMARY KEY,
    Year INTEGER,
    Month INTEGER,
    Month_Name VARCHAR(20),
    Quarter INTEGER,
    Day_of_Week INTEGER,
    Day_Name VARCHAR(20),
    Is_Weekend INTEGER
);

-- Fact Tables
CREATE TABLE IF NOT EXISTS Fact_Procurement (
    Purchase_Order_ID VARCHAR(50) PRIMARY KEY,
    Supplier_ID VARCHAR(50),
    Material_ID VARCHAR(50),
    Order_Date VARCHAR(20),
    Delivery_Date VARCHAR(20),
    Ordered_Qty INTEGER,
    Received_Qty INTEGER,
    Unit_Cost REAL,
    Freight_Cost REAL,
    Total_Cost REAL,
    Payment_Status VARCHAR(20),
    Lead_Time INTEGER,
    Delivery_Delay INTEGER,
    Late_Delivery_Flag INTEGER,
    Supplier_Performance_Score REAL,
    Warehouse_ID VARCHAR(50),
    FOREIGN KEY (Supplier_ID) REFERENCES DimSupplier(Supplier_ID),
    FOREIGN KEY (Material_ID) REFERENCES DimMaterial(Material_ID),
    FOREIGN KEY (Order_Date) REFERENCES DimCalendar(Date),
    FOREIGN KEY (Warehouse_ID) REFERENCES DimWarehouse(Warehouse_ID)
);

CREATE TABLE IF NOT EXISTS Fact_Inventory (
    Warehouse_ID VARCHAR(50),
    Material_ID VARCHAR(50),
    Date VARCHAR(20),
    Current_Stock INTEGER,
    Reorder_Level INTEGER,
    Safety_Stock INTEGER,
    Inventory_Value REAL,
    Inventory_Turnover REAL,
    PRIMARY KEY (Warehouse_ID, Material_ID, Date),
    FOREIGN KEY (Warehouse_ID) REFERENCES DimWarehouse(Warehouse_ID),
    FOREIGN KEY (Material_ID) REFERENCES DimMaterial(Material_ID),
    FOREIGN KEY (Date) REFERENCES DimCalendar(Date)
);
