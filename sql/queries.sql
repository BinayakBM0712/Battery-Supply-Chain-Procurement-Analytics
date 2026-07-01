-- queries.sql
-- 14 High-Quality Analytical SQL Queries for Battery Supply Chain & Procurement Analytics
-- Database: SQLite

--------------------------------------------------------------------------------
-- Query 1: Total Sourcing Spend, Freight Cost, and Orders by Supplier Country
-- Goal: Analyze the geographical spend footprint and logistics cost ratio.
--------------------------------------------------------------------------------
SELECT 
    s.Country AS Supplier_Country,
    COUNT(f.Purchase_Order_ID) AS Total_POs,
    ROUND(SUM(f.Total_Cost), 2) AS Total_Spend_USD,
    ROUND(SUM(f.Freight_Cost), 2) AS Total_Freight_USD,
    ROUND((SUM(f.Freight_Cost) / SUM(f.Total_Cost)) * 100, 2) AS Freight_Cost_Percentage
FROM Fact_Procurement f
JOIN DimSupplier s ON f.Supplier_ID = s.Supplier_ID
GROUP BY s.Country
ORDER BY Total_Spend_USD DESC;


--------------------------------------------------------------------------------
-- Query 2: Monthly Sourcing Spend and Order Volume Trends
-- Goal: Identify seasonal procurement peaks and historical trends.
--------------------------------------------------------------------------------
SELECT 
    c.Year,
    c.Month_Name,
    COUNT(f.Purchase_Order_ID) AS Total_POs,
    ROUND(SUM(f.Total_Cost), 2) AS Monthly_Spend_USD
FROM Fact_Procurement f
JOIN DimCalendar c ON f.Order_Date = c.Date
GROUP BY c.Year, c.Month
ORDER BY c.Year ASC, c.Month ASC;


--------------------------------------------------------------------------------
-- Query 3: Supplier Performance Scorecard & Quality Rankings
-- Goal: Identify the top-performing suppliers within each material category using Window Functions.
--------------------------------------------------------------------------------
WITH Supplier_Averages AS (
    SELECT 
        s.Supplier_ID,
        s.Supplier_Name,
        s.Battery_Component AS Material_Supplied,
        ROUND(AVG(f.Supplier_Performance_Score), 1) AS Avg_Performance_Score,
        ROUND(AVG(f.Delivery_Delay), 1) AS Avg_Delay_Days,
        s.Quality_Rating AS Quality_Audit_Score
    FROM Fact_Procurement f
    JOIN DimSupplier s ON f.Supplier_ID = s.Supplier_ID
    GROUP BY s.Supplier_ID
)
SELECT 
    Material_Supplied,
    Supplier_Name,
    Avg_Performance_Score,
    Quality_Audit_Score,
    DENSE_RANK() OVER (PARTITION BY Material_Supplied ORDER BY Avg_Performance_Score DESC) AS Sourcing_Rank
FROM Supplier_Averages
ORDER BY Material_Supplied, Sourcing_Rank;


--------------------------------------------------------------------------------
-- Query 4: Sourcing Concentration & Supplier Dependency Risk
-- Goal: Highlight materials with concentrated supply risk (sourcing heavily from a single supplier).
--------------------------------------------------------------------------------
WITH Material_Total_Spend AS (
    SELECT 
        Material_ID,
        SUM(Total_Cost) AS Material_Spend
    FROM Fact_Procurement
    GROUP BY Material_ID
),
Supplier_Material_Spend AS (
    SELECT 
        f.Material_ID,
        m.Material_Name,
        f.Supplier_ID,
        s.Supplier_Name,
        SUM(f.Total_Cost) AS Supplier_Spend
    FROM Fact_Procurement f
    JOIN DimMaterial m ON f.Material_ID = m.Material_ID
    JOIN DimSupplier s ON f.Supplier_ID = s.Supplier_ID
    GROUP BY f.Material_ID, f.Supplier_ID
)
SELECT 
    sms.Material_Name,
    sms.Supplier_Name,
    ROUND(sms.Supplier_Spend, 2) AS Spend_With_Supplier,
    ROUND(mts.Material_Spend, 2) AS Total_Material_Spend,
    ROUND((sms.Supplier_Spend / mts.Material_Spend) * 100, 2) AS Spend_Concentration_Percentage
FROM Supplier_Material_Spend sms
JOIN Material_Total_Spend mts ON sms.Material_ID = mts.Material_ID
WHERE Spend_Concentration_Percentage > 40.0 -- Flag dependencies higher than 40%
ORDER BY sms.Material_Name, Spend_Concentration_Percentage DESC;


--------------------------------------------------------------------------------
-- Query 5: On-Time Delivery (OTD) % and Late Rate by Supplier
-- Goal: Assess reliability and delay metrics for supplier evaluation.
--------------------------------------------------------------------------------
SELECT 
    s.Supplier_ID,
    s.Supplier_Name,
    COUNT(f.Purchase_Order_ID) AS Total_POs,
    SUM(CASE WHEN f.Late_Delivery_Flag = 1 THEN 1 ELSE 0 END) AS Late_POs,
    ROUND((1.0 - (SUM(f.Late_Delivery_Flag) * 1.0 / COUNT(f.Purchase_Order_ID))) * 100, 2) AS On_Time_Delivery_Percentage,
    ROUND(AVG(f.Delivery_Delay), 1) AS Avg_Delay_Days
FROM Fact_Procurement f
JOIN DimSupplier s ON f.Supplier_ID = s.Supplier_ID
GROUP BY s.Supplier_ID
ORDER BY On_Time_Delivery_Percentage ASC, Total_POs DESC;


--------------------------------------------------------------------------------
-- Query 6: Inventory Value and Current Stock Levels by Warehouse
-- Goal: Identify where capital is tied up and verify warehouse distributions.
--------------------------------------------------------------------------------
SELECT 
    w.Warehouse_Name,
    w.Region AS Warehouse_Region,
    COUNT(DISTINCT fi.Material_ID) AS Stored_Materials,
    SUM(fi.Current_Stock) AS Total_Stock_Units,
    ROUND(SUM(fi.Inventory_Value), 2) AS Total_Inventory_Value_USD
FROM Fact_Inventory fi
JOIN DimWarehouse w ON fi.Warehouse_ID = w.Warehouse_ID
-- Filter to the latest snapshot date in our database
WHERE fi.Date = '2026-06-30'
GROUP BY fi.Warehouse_ID
ORDER BY Total_Inventory_Value_USD DESC;


--------------------------------------------------------------------------------
-- Query 7: Active Stockout & Reorder Level Alerts
-- Goal: List material-warehouse pairings where stock levels are critically low.
--------------------------------------------------------------------------------
SELECT 
    w.Warehouse_Name,
    m.Material_Name,
    fi.Current_Stock,
    fi.Safety_Stock,
    fi.Reorder_Level,
    CASE 
        WHEN fi.Current_Stock = 0 THEN 'CRITICAL: OUT OF STOCK'
        WHEN fi.Current_Stock <= fi.Safety_Stock THEN 'HIGH RISK: SAFETY STOCK BREACH'
        WHEN fi.Current_Stock <= fi.Reorder_Level THEN 'WARN: REORDER NEEDED'
        ELSE 'OK'
    END AS Stock_Status
FROM Fact_Inventory fi
JOIN DimWarehouse w ON fi.Warehouse_ID = w.Warehouse_ID
JOIN DimMaterial m ON fi.Material_ID = m.Material_ID
WHERE fi.Date = '2026-06-30' AND fi.Current_Stock <= fi.Reorder_Level
ORDER BY fi.Current_Stock ASC;


--------------------------------------------------------------------------------
-- Query 8: Material Lead Time Sourcing Performance
-- Goal: Evaluate lead times against targets established in Material Master.
--------------------------------------------------------------------------------
SELECT 
    m.Material_Name,
    m.Lead_Time AS Target_Lead_Time_Days,
    ROUND(AVG(f.Lead_Time), 1) AS Actual_Avg_Lead_Time,
    ROUND(AVG(f.Delivery_Delay), 1) AS Actual_Avg_Delay,
    MAX(f.Lead_Time) AS Max_Observed_Lead_Time,
    MIN(f.Lead_Time) AS Min_Observed_Lead_Time
FROM Fact_Procurement f
JOIN DimMaterial m ON f.Material_ID = m.Material_ID
GROUP BY m.Material_ID
ORDER BY Actual_Avg_Delay DESC;


--------------------------------------------------------------------------------
-- Query 9: Average Unit Sourcing Cost Variance Analysis
-- Goal: Analyze if purchase costs deviate significantly from running averages.
--------------------------------------------------------------------------------
WITH Material_Cost_Averages AS (
    SELECT 
        Material_ID,
        AVG(Unit_Cost) AS Avg_Unit_Cost
    FROM Fact_Procurement
    GROUP BY Material_ID
)
SELECT 
    f.Purchase_Order_ID,
    m.Material_Name,
    f.Unit_Cost AS Transaction_Unit_Cost,
    ROUND(mca.Avg_Unit_Cost, 2) AS Material_Avg_Cost,
    ROUND(f.Unit_Cost - mca.Avg_Unit_Cost, 2) AS Unit_Cost_Variance,
    ROUND(((f.Unit_Cost - mca.Avg_Unit_Cost) / mca.Avg_Unit_Cost) * 100, 2) AS Variance_Percentage
FROM Fact_Procurement f
JOIN DimMaterial m ON f.Material_ID = m.Material_ID
JOIN Material_Cost_Averages mca ON f.Material_ID = mca.Material_ID
WHERE ABS(((f.Unit_Cost - mca.Avg_Unit_Cost) / mca.Avg_Unit_Cost) * 100) > 15.0 -- Show variances > 15%
ORDER BY ABS(Variance_Percentage) DESC
LIMIT 10;


--------------------------------------------------------------------------------
-- Query 10: Sourcing Lead Time and Cost Metrics by Shipping Mode
-- Goal: Evaluate freight and transit efficiency by shipping lanes.
--------------------------------------------------------------------------------
SELECT 
    s.Region AS Supplier_Region,
    ROUND(AVG(f.Lead_Time), 1) AS Avg_Lead_Time_Days,
    ROUND(AVG(f.Delivery_Delay), 1) AS Avg_Delay_Days,
    ROUND(SUM(f.Freight_Cost), 2) AS Total_Freight_Cost,
    ROUND(SUM(f.Total_Cost), 2) AS Total_Sourcing_Spend,
    ROUND((SUM(f.Freight_Cost) / SUM(f.Total_Cost)) * 100, 2) AS Freight_Ratio
FROM Fact_Procurement f
JOIN DimSupplier s ON f.Supplier_ID = s.Supplier_ID
GROUP BY s.Region
ORDER BY Avg_Lead_Time_Days DESC;


--------------------------------------------------------------------------------
-- Query 11: Inventory Turnover Ratio and Days In Inventory (DII) by Material
-- Goal: Identify slow-moving materials to optimize working capital.
--------------------------------------------------------------------------------
SELECT 
    m.Material_Name,
    ROUND(AVG(fi.Inventory_Turnover), 2) AS Avg_Turnover_Ratio,
    ROUND(365.0 / AVG(fi.Inventory_Turnover), 1) AS Days_In_Inventory
FROM Fact_Inventory fi
JOIN DimMaterial m ON fi.Material_ID = m.Material_ID
WHERE fi.Date = '2026-06-30'
GROUP BY m.Material_ID
ORDER BY Avg_Turnover_Ratio DESC;


--------------------------------------------------------------------------------
-- Query 12: Year-over-Year Sourcing Spend Growth Analysis
-- Goal: Monitor procurement spend expansion year-over-year.
--------------------------------------------------------------------------------
WITH Yearly_Spend AS (
    SELECT 
        c.Year,
        SUM(f.Total_Cost) AS Annual_Spend
    FROM Fact_Procurement f
    JOIN DimCalendar c ON f.Order_Date = c.Date
    GROUP BY c.Year
)
SELECT 
    y1.Year,
    ROUND(y1.Annual_Spend, 2) AS Current_Year_Spend_USD,
    ROUND(y2.Annual_Spend, 2) AS Prior_Year_Spend_USD,
    ROUND(((y1.Annual_Spend - y2.Annual_Spend) / y2.Annual_Spend) * 100, 2) AS YoY_Spend_Change_Percentage
FROM Yearly_Spend y1
LEFT JOIN Yearly_Spend y2 ON y1.Year = y2.Year + 1
ORDER BY y1.Year ASC;


--------------------------------------------------------------------------------
-- Query 13: CREATE VIEW: Supplier Performance Summary View
-- Goal: Expose an analytical view for Power BI integration or quick audits.
--------------------------------------------------------------------------------
DROP VIEW IF EXISTS V_Supplier_Performance_Summary;

CREATE VIEW V_Supplier_Performance_Summary AS
SELECT 
    s.Supplier_ID,
    s.Supplier_Name,
    s.Country AS Supplier_Country,
    s.Preferred_Supplier,
    COUNT(f.Purchase_Order_ID) AS Total_POs,
    ROUND(SUM(f.Total_Cost), 2) AS Total_Spend_USD,
    ROUND(AVG(f.Supplier_Performance_Score), 1) AS Avg_Performance_Score,
    ROUND((1.0 - (SUM(f.Late_Delivery_Flag) * 1.0 / COUNT(f.Purchase_Order_ID))) * 100, 2) AS On_Time_Delivery_Percentage
FROM DimSupplier s
LEFT JOIN Fact_Procurement f ON s.Supplier_ID = f.Supplier_ID
GROUP BY s.Supplier_ID;

-- Quick check on the view
SELECT * FROM V_Supplier_Performance_Summary LIMIT 5;


--------------------------------------------------------------------------------
-- Query 14: CREATE VIEW: Active Inventory Shortages & Reorders
-- Goal: Facilitate instant dashboard reorder checks.
--------------------------------------------------------------------------------
DROP VIEW IF EXISTS V_Active_Inventory_Alerts;

CREATE VIEW V_Active_Inventory_Alerts AS
SELECT 
    w.Warehouse_Name,
    m.Material_Name,
    fi.Current_Stock,
    fi.Safety_Stock,
    fi.Reorder_Level,
    fi.Inventory_Value
FROM Fact_Inventory fi
JOIN DimWarehouse w ON fi.Warehouse_ID = w.Warehouse_ID
JOIN DimMaterial m ON fi.Material_ID = m.Material_ID
WHERE fi.Date = '2026-06-30' AND fi.Current_Stock <= fi.Reorder_Level;

-- Quick check on the view
SELECT * FROM V_Active_Inventory_Alerts LIMIT 5;
