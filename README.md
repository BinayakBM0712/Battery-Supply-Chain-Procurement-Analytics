# Battery Supply Chain & Procurement Analytics

## 🎯 Business Problem
The procurement team at an EV battery manufacturer faces challenges in monitoring supplier performance, procurement costs, lead times, and inventory levels across multiple suppliers and warehouses. This project builds an end-to-end analytics solution to support sourcing decisions, cost optimization, and inventory planning through SQL, Python, and Power BI.

---

## 🏗️ Project Architecture
The project ingests raw supply chain transaction data, runs a Python ETL pipeline to cleanse and map the records into the EV battery component domain, loads them into an SQLite Star Schema database, and builds an interactive Power BI dashboard for executive reporting.

![Data Architecture](images/architecture.png)

---

## 📂 Repository Structure
```text
Battery-Supply-Chain-Procurement-Analytics/
│
├── data/
│   ├── raw/                  # Raw downloaded SCMS dataset (CSV)
│   ├── processed/            # Cleaned fact and dimension tables (CSV)
│   └── sql/                  # SQLite database file (battery_procurement.db)
│
├── notebooks/
│   ├── 01_data_etl.ipynb     # Python ETL Notebook (cleanse, map, generate)
│   └── 02_eda_analysis.ipynb # Python Exploratory Data Analysis & visual plots
│
├── sql/
│   ├── schema.sql            # Star Schema Table Definitions
│   └── queries.sql           # 14 High-Quality Analytical SQL Queries
│
├── dashboard/
│   ├── dax_measures.md       # 15 Core DAX formulas (spend, turnover, YTD)
│   └── dashboard_design.md   # 5-Page Dashboard Page Layout Guide
│
├── reports/
│   ├── executive_report.md   # Answers to key business questions
│   └── business_insights.md  # Sourcing Risk & Capital Efficiency recommendations
│
├── images/
│   ├── architecture.png      # Data Flow Architecture (PNG)
│   ├── star_schema.png       # Data Warehouse Model ERD (PNG)
│   └── dashboard_mockups/    # Matplotlib-generated chart visuals
│
├── README.md                 # Project Overview & Setup Instructions
└── requirements.txt          # Python Dependency list
```

---

## 📊 Data Modeling & Star Schema
The data warehouse is structured as a star schema consisting of **4 Dimension Tables** and **2 Fact Tables** to support high-performance analytical queries.

![Star Schema Design](images/star_schema.png)

### Dimension Tables
*   [DimSupplier](sql/schema.sql#L5-L14): 48 anonymized suppliers (`Supplier 01` to `Supplier 48`) with geography, components supplied, internal quality ratings, preferred flags, and quality certifications.
*   [DimMaterial](sql/schema.sql#L16-L24): 6 key EV battery materials:
    *   *Lithium Carbonate* (Category: Cathode)
    *   *Nickel* (Category: Cathode)
    *   *Cobalt* (Category: Cathode)
    *   *Graphite* (Category: Anode)
    *   *Copper Foil* (Category: Anode)
    *   *Electrolyte* (Category: Cell Component)
*   [DimWarehouse](sql/schema.sql#L26-L30): 5 strategic logistics warehouses: WH-South (Bengaluru), WH-West (Pune), WH-North (Delhi), WH-East (Kolkata), WH-Central (Nagpur).
*   [DimCalendar](sql/schema.sql#L32-L41): Daily calendar records from 2021-01-01 to 2026-12-31.

### Fact Tables
*   [Fact_Procurement](sql/schema.sql#L44-L63): Transactional purchase records containing quantities, unit prices, freight, actual lead times, late flags, and supplier performance metrics.
*   [Fact_Inventory](sql/schema.sql#L65-L78): Monthly inventory snapshot tracking stock levels, safety stock breach indicators, and inventory turnover.

---

## ⚡ ETL Pipeline & Data Cleaning
The Python ETL pipeline in [01_data_etl.ipynb](notebooks/01_data_etl.ipynb) performs the following operations:
1.  **Ingestion:** Pulls ~10,300 raw logistics rows from a public USAID SCMS shipment history dataset.
2.  **Cleansing:** Standardizes dates, handles null values in logistics/freight costs, and removes duplicate transactions.
3.  **Domain Mapping:** Re-classifies pharmaceutical categories to the **6 core EV battery materials** and maps manufacturers to **anonymized vendors** to maintain professional formatting.
4.  **Date Shifting:** Adjusts the historical timeline to **2021–2026** to fit modern manufacturing horizons.
5.  **Cost Normalization:** Directs unit prices to realistic commercial brackets for lithium, cobalt, and active components without introducing artificial market deviations.
6.  **Inventory Simulation:** Builds a self-consistent inventory ledger tracking receipts and simulated plant consumption over 66 months.
7.  **Exports:** Generates structured CSVs and database files.

---

## 💻 SQL Analysis (14 Queries)
The project defines 14 business-critical SQL queries in [queries.sql](sql/queries.sql) to query the SQLite database. These cover:
*   **Joins & Aggregations:** Sourcing spend by country, monthly spend.
*   **Window Functions:** Supplier rankings by performance score, cost variance.
*   **CTEs:** Supply concentration risk (identifying vendor dependencies >40%), YoY spend growth.
*   **Database Views:**
    *   `V_Supplier_Performance_Summary`: Vendor scorecards and OTD rates.
    *   `V_Active_Inventory_Alerts`: Instant warehouse stock shortage checks.

---

## 📊 Power BI Dashboard Specifications
The dashboard design details 15 core DAX measures and a 5-page interface:
*   **DAX Measures:** Full implementations for `Spend YTD`, `OTD %`, `Inventory Turnover`, `Cost Variance`, and `OTIF %` are documented in [dax_measures.md](dashboard/dax_measures.md).
*   **Layout Guide:** The visual mockup outlines in [dashboard_design.md](dashboard/dashboard_design.md) detail the page hierarchies:
    *   *Page 1: Executive Overview* (Spend, PO count, overall OTD %, trends)
    *   *Page 2: Supplier Performance* (Scorecards, delays, ratings)
    *   *Page 3: Inventory Analytics* (Warehouses stock levels, reorder alerts, turnover)
    *   *Page 4: Sourcing & Cost Trends* (Lead time deviations, material cost trends)
    *   *Page 5: Procurement Risk Analysis* (Supplier dependency risk, stockout risk)

---

## 📈 Business Insights & Strategic Recommendations
Key findings and business answers are documented in the [Executive Procurement Report](reports/executive_report.md) and [Procurement Risk Analysis](reports/business_insights.md):
*   **Supplier Risk:** Supplier 17 was flagged for an average delay of 8.9 days. Sourcing recommends a Performance Improvement Plan (PIP) or supplier replacement.
*   **Supply Concentration:** Supplier 35 controls **55.34% of Copper Foil spend** and **46.13% of Electrolyte spend**, representing a significant single-point failure bottleneck. Sourcing should qualify secondary suppliers.
*   **Inventory Breaches:** Cobalt stock levels in WH-South breached safety thresholds, dropping to **106 MT** (safety limit is 200 MT). Immediate reordering was initiated.
*   **Working Capital:** Low inventory turnover (0.45 for Cobalt/Lithium) shows excess cathode stock holding. Recommends JIT policies to free up **$18M+ annually**.

---

## 🚀 Setup & Execution Guide

### Prerequisites
*   Python 3.8 or higher installed on your system.

### Step 1: Install Dependencies
Run the following command at the root of the project to install the required libraries:
```bash
pip install -r requirements.txt
```

### Step 2: Run the ETL Pipeline
Run the ETL script to download the raw dataset, clean and map it, and generate the CSV files:
```bash
python notebooks/data_etl.py
```

### Step 3: Populate the SQL Database
Run the database loader to execute `schema.sql` and import the processed CSVs into the SQLite database:
```bash
python notebooks/db_load.py
```

### Step 4: Verify SQL Queries
Run the query verification script to execute the 14 analytical queries against your database and verify results:
```bash
python notebooks/verify_queries.py
```

### Step 5: Generate Mock Visuals (EDA)
Generate the analytical charts for verification and documentation:
```bash
python notebooks/eda_analysis.py
```

---

## 🎓 Expected Interview Skills Demonstrated
*   **Data Pipeline Construction:** Executed data ingestion, cleansing, date shifting, and dimensional mapping in Python.
*   **Data Warehousing:** Created a Star Schema model with clear Fact-Dimension partitioning, primary/foreign key integrity, and views.
*   **Analytical SQL:** Wrote advanced SQL leveraging CTEs, subqueries, conditional logic, window functions (ranking), and views.
*   **Business Intelligence:** Created complex DAX measures (time intelligence, financial metrics) and structured multi-page dashboards.
*   **Supply Chain Domain Expertise:** Demonstrated understanding of safety stocks, reorder points, inventory turnover ratio, single-source risk, and lead time deviations.
