# Power BI DAX Measures

This document defines the 15 core DAX (Data Analysis Expressions) measures used to build the **Battery Supply Chain & Procurement Analytics** dashboard. These formulas should be created within a dedicated measures table (e.g., `_Measures`) or directly in the fact tables.

---

### 1. Total Spend (USD)
Calculates the absolute procurement spend across all transactions, incorporating unit and freight costs.
```dax
Total Spend = SUM(Fact_Procurement[Total_Cost])
```

### 2. Total Purchase Orders (POs)
Counts the unique number of purchase orders executed.
```dax
Total POs = DISTINCTCOUNT(Fact_Procurement[Purchase_Order_ID])
```

### 3. Average Lead Time (Days)
Computes the mean sourcing duration from order placement to final delivery.
```dax
Avg Lead Time = AVERAGE(Fact_Procurement[Lead_Time])
```

### 4. On-Time Delivery (OTD) %
Calculates the proportion of shipments delivered on or before the scheduled delivery date.
```dax
OTD % = 
DIVIDE(
    CALCULATE(
        COUNTROWS(Fact_Procurement), 
        Fact_Procurement[Late_Delivery_Flag] = 0
    ), 
    COUNTROWS(Fact_Procurement), 
    0
)
```

### 5. Supplier Count
Counts unique suppliers currently active in the sourcing roster.
```dax
Supplier Count = DISTINCTCOUNT(Fact_Procurement[Supplier_ID])
```

### 6. Inventory Value (USD)
Computes the capital value locked in warehouses based on current stock and unit costs.
```dax
Inventory Value = SUM(Fact_Inventory[Inventory_Value])
```

### 7. Late Delivery %
Identifies the proportion of late deliveries.
```dax
Late Delivery % = 1 - [OTD %]
```

### 8. Average Delay Days
Measures the average number of days deliveries were delayed past their schedules.
```dax
Avg Delay Days = AVERAGE(Fact_Procurement[Delivery_Delay])
```

### 9. Spend YTD (Year-to-Date)
Aggregates total spend from the start of the current year.
```dax
Spend YTD = TOTALYTD([Total Spend], DimCalendar[Date])
```

### 10. Inventory Turnover Ratio
Evaluates the efficiency of working capital by comparing the annual cost of goods sourced to the average inventory value.
```dax
Inventory Turnover = 
DIVIDE(
    [Total Spend], 
    AVERAGE(Fact_Inventory[Inventory_Value]), 
    0
)
```

### 11. Month-over-Month (MoM) Spend % Change
Calculates the percentage change in spend compared to the previous month.
```dax
MoM Spend % = 
VAR CurrentMonthSpend = [Total Spend]
VAR PriorMonthSpend = 
    CALCULATE(
        [Total Spend], 
        DATEADD(DimCalendar[Date], -1, MONTH)
    )
RETURN
DIVIDE(CurrentMonthSpend - PriorMonthSpend, PriorMonthSpend, 0)
```

### 12. Year-over-Year (YoY) Spend % Change
Calculates the percentage change in spend compared to the same period in the previous year.
```dax
YoY Spend % = 
VAR CurrentYearSpend = [Total Spend]
VAR PriorYearSpend = 
    CALCULATE(
        [Total Spend], 
        DATEADD(DimCalendar[Date], -1, YEAR)
    )
RETURN
DIVIDE(CurrentYearSpend - PriorYearSpend, PriorYearSpend, 0)
```

### 13. Cost Variance
Tracks unit cost deviations of individual purchase orders from the overall average unit cost for that specific material.
```dax
Cost Variance = 
VAR TotalCost = SUM(Fact_Procurement[Total_Cost])
VAR AvgCostForMaterial = 
    CALCULATE(
        AVERAGE(Fact_Procurement[Total_Cost]), 
        ALLEXCEPT(Fact_Procurement, DimMaterial[Material_ID])
    )
RETURN
TotalCost - AvgCostForMaterial
```

### 14. Sourcing Quantity Fill Rate % (On-Time In-Full / OTIF)
Measures the percentage of orders that were delivered completely on time and in full (with zero defects/damages).
```dax
OTIF % = 
DIVIDE(
    CALCULATE(
        COUNTROWS(Fact_Procurement), 
        Fact_Procurement[Late_Delivery_Flag] = 0 && 
        Fact_Procurement[Received_Qty] = Fact_Procurement[Ordered_Qty]
    ), 
    COUNTROWS(Fact_Procurement), 
    0
)
```

### 15. Reorder Alerts Count
Counts the active material-warehouse combinations currently requiring restocking (Current Stock <= Reorder Level) on the latest snapshot date.
```dax
Reorder Alerts = 
VAR LatestDate = MAX(Fact_Inventory[Date])
RETURN
CALCULATE(
    COUNTROWS(Fact_Inventory), 
    Fact_Inventory[Current_Stock] <= Fact_Inventory[Reorder_Level],
    Fact_Inventory[Date] = LatestDate
)
```
