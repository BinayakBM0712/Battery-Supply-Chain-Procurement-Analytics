# Power BI Dashboard Design Guide

This guide details the styling, layout, visuals, and structure for the 5-page **Battery Supply Chain & Procurement Analytics** Power BI dashboard. 

---

## 🎨 Theme & Visual Style
To achieve a premium, executive-ready look (representing Ather Energy or Tesla sourcing benchmarks), implement the following design guidelines:
*   **Palette:**
    *   **Primary (Dark Slate):** `#1A2530` (used for header panels, sidebars, and strong text)
    *   **Accent (Electric Teal/Ice Blue):** `#007BFF` or `#2A9D8F` (KPI counts, data indicators, selected items)
    *   **Alert (Amber/Coral):** `#E63946` or `#F4A261` (Late flags, reorders, anomalies)
    *   **Background:** `#F8F9FA` (canvas background)
*   **Typography:** Use **Segoe UI** or **Trebuchet MS** for standard clean sans-serif layouts. Title text should be semi-bold.
*   **Containers:** Set borders to a 4px corner radius with a light gray edge (`#E0E0E0`) and a subtle drop shadow to provide card depth.

---

## 📄 Dashboard Layout (5 Pages)

### Page 1: Executive Overview
*   **Purpose:** Provide high-level dashboard summaries of global sourcing spend, logistics, and inventory metrics.
*   **Visuals:**
    1.  **KPI Card Row:**
        *   Total Spend (`[Total Spend]`) -> Formatted in Millions
        *   Total Purchase Orders (`[Total POs]`)
        *   Avg Sourcing Lead Time (`[Avg Lead Time]`)
        *   On-Time Sourcing (OTD %) (`[OTD %]`)
        *   Active Suppliers (`[Supplier Count]`)
        *   Total Inventory Value (`[Inventory Value]`)
    2.  **Monthly Spend Trend:** Line chart showing spend by Month-Year. *(Refer to python-generated visual: [monthly_spend_trend.png](../images/dashboard_mockups/monthly_spend_trend.png))*
    3.  **Category Spend Distribution:** Donut chart of spend by material Category (Cathode, Anode, Cell Component). *(Refer to python-generated visual: [category_wise_spend.png](../images/dashboard_mockups/category_wise_spend.png))*
    4.  **Top Sourcing Countries:** Horizontal bar chart of spend by country. *(Refer to python-generated visual: [country_wise_spend.png](../images/dashboard_mockups/country_wise_spend.png))*

### Page 2: Supplier Performance
*   **Purpose:** Provide a vendor scorecard to identify underperforming or reliable partners.
*   **Visuals:**
    1.  **Supplier Evaluation Grid:** Matrix visual showing:
        *   `Supplier_Name`
        *   `Country`
        *   `Total Spend`
        *   `OTD %`
        *   `Avg Delay Days`
        *   `Average Supplier Performance Score`
    2.  **Supplier Performance Rankings:** Sorted bar chart of top suppliers. *(Refer to python-generated visual: [supplier_performance_scorecard.png](../images/dashboard_mockups/supplier_performance_scorecard.png))*
    3.  **Sourcing Fill Rate Scatter:** Plot `OTD %` (X-axis) vs `Average Quality Score` (Y-axis) to segment suppliers into four quadrants: "Reliable Sourcing Partners", "Quality Leaders", "Unreliable Sourcing", and "High Delay Vendors".

### Page 3: Inventory Analytics
*   **Purpose:** Monitor safety stock levels, reorder points, and working capital efficiency.
*   **Visuals:**
    1.  **Inventory Stock Levels vs Safety Stock:** Grouped bar chart showing actual stock vs safety parameters across warehouses. *(Refer to python-generated visual: [inventory_warehouse_distribution.png](../images/dashboard_mockups/inventory_warehouse_distribution.png))*
    2.  **Inventory Turnover & DII Table:** Matrix showing average inventory turnover ratio and Days in Inventory by Material.
    3.  **Reorder Alerts Ledger:** Table card listing current material-warehouse pairs where `Current_Stock <= Reorder_Level`. Highlight items where `Current_Stock = 0` in light red color formatting.

### Page 4: Sourcing & Cost Trends
*   **Purpose:** Analyze pricing behaviors, freight impacts, and lead times over time.
*   **Visuals:**
    1.  **Actual vs Target Lead Times:** Dual-bar chart mapping actual lead times against target lead times. *(Refer to python-generated visual: [lead_time_distribution.png](../images/dashboard_mockups/lead_time_distribution.png))*
    2.  **Unit Sourcing Cost Trends:** Multi-line chart showing unit costs for each of the 6 battery materials over the 2021-2026 timeline.
    3.  **Freight Sourcing Cost Ratios:** Vertical bar chart showing freight costs as a percentage of total spend by Supplier Region (Asia, Africa, Americas, Europe).

### Page 5: Procurement Risk Analysis
*   **Purpose:** Flag critical supply chain vulnerabilities (single-source dependency, stockouts, late deliveries).
*   **Visuals:**
    1.  **Supplier Sourcing Concentration Matrix:** Treemap or matrix representing what percentage of material sourcing spend is concentrated on a single supplier. Highlights dependencies over 40%.
    2.  **Top Delay Suppliers:** Table showing suppliers with the highest accumulated delivery delays.
    3.  **Stockout and Safety Stock Breaches:** KPI cards showing:
        *   `Total Stockout Alerts` (Current Stock = 0)
        *   `Safety Stock Breaches` (Current Stock <= Safety Stock)
        *   `Reorder Alerts Count` (Current Stock <= Reorder Level)
