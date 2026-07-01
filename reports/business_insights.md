# Procurement Risk Analysis & Sourcing Insights

## 🔍 Supply Chain Vulnerabilities & Mitigation Strategy
Based on the data extracted from the warehouse inventory models and purchasing records, we have identified four major risk categories impacting the EV battery manufacturing pipeline.

---

## ⚡ 1. Sourcing Concentration & Supplier Dependency Risk
A single-source dependency exposes the assembly line to sudden stoppages if the supplier experiences shutdowns or logistical issues.
*   **Copper Foil Sourcing Concentration:** **Supplier 35** controls **55.34% of our entire Copper Foil spend** ($3.12M out of $5.63M total).
*   **Electrolyte Sourcing Concentration:** **Supplier 35** also controls **46.13% of our Electrolyte spend** ($2.60M out of $5.64M total).
*   **Business Impact:** Supplier 35 represents a critical bottleneck. If their operations are disrupted, our cell component manufacturing line will halt within 15 days.
*   **Recommendation:** Actively qualify a secondary supplier for Copper Foil and Electrolyte to split the volume (e.g., 60/40 ratio) and mitigate systemic risk.

---

## 📦 2. Warehouse Stockout & Safety Stock Breaches
Our latest inventory snapshot (June 30, 2026) highlights critical shortages in key cathode active materials:
*   **Cobalt Shortage (WH-South):** Current stock has dropped to **106 MT**, breaching the **Safety Stock of 200 MT** and the **Reorder Level of 210 MT**. Status is flagged as `HIGH RISK: SAFETY STOCK BREACH`.
*   **Cobalt Shortage (WH-Central):** Current stock is at **207 MT**, which is below the **Reorder Level of 210 MT**. Status is flagged as `WARN: REORDER NEEDED`.
*   **Business Impact:** Cobalt is a primary cathode material. WH-South is our main manufacturing hub; breaching safety stocks risks immediate production halt if the next shipment is delayed by even 2 days.
*   **Recommendation:** Trigger immediate reorder and expedite transit for Cobalt to WH-South. Implement an automated Power Automate alert inside Power BI to notify sourcing managers when stock levels drop below reorder levels.

---

## ⏳ 3. Sourcing Lead Time Deviations
Actual lead times deviate significantly from parameters defined in the material master, leading to planning inaccuracies:
*   **Lithium Carbonate:** Target lead time is **30 days**, but the actual average lead time is **115.0 days**, with a maximum observed delay of 581 days.
*   **Electrolyte:** Target lead time is **15 days**, but actual average is **88.0 days**.
*   **Copper Foil:** Target lead time is **20 days**, but actual average is **85.3 days**.
*   **Business Impact:** Sourcing planners are using outdated lead times, leading to late orders and constant safety stock breaches.
*   **Recommendation:** Update the ERP material parameters to reflect actual transit times (e.g. increase Lithium planning lead time to 90 days).

---

## 💰 4. Working Capital & Inventory Turnover Inefficiencies
Slow-moving materials tie up cash and increase warehousing holding costs.
*   **Cathode Over-stocking:** Cobalt and Lithium Carbonate show an annualized inventory turnover ratio of only **0.45**, resulting in **811 to 815 Days in Inventory (DII)**.
*   **Electrolyte Expiration Risk:** Electrolyte shows a turnover ratio of **0.37**, leading to **986 Days in Inventory**. Unlike metals, electrolyte has a limited chemical shelf-life.
*   **Business Impact:** We are holding nearly 2.5 years worth of electrolyte and cathode inventory, tying up **over $900M in working capital** across our warehouses.
*   **Recommendation:** Transition from a "Just-in-Case" to a "Just-in-Time" (JIT) model for electrolyte. Reduce safety stocks for Lithium Carbonate by 20% to free up cash flow.
