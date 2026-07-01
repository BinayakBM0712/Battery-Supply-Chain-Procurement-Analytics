import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Define base directory
BASE_DIR = r"c:\Users\binay\OneDrive\Desktop\Data Analytics Projects\Battery Supply Chain & Procurement Analytics"
IMAGES_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

def generate_architecture():
    fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    
    # Background color
    fig.patch.set_facecolor('#F8F9FA')
    
    # Title
    ax.text(50, 92, "Battery Supply Chain & Sourcing Analytics - Data Architecture", 
            ha='center', va='center', fontsize=16, fontweight='bold', color='#1A2530')
    
    # Components
    boxes = {
        "Source": {"x": 10, "y": 50, "w": 18, "h": 20, "title": "Data Sourcing", "desc": "USAID Public SCMS\nDataset (CSV)\n~10,300 Records", "color": "#E9ECEF", "text_color": "#212529"},
        "ETL": {"x": 35, "y": 50, "w": 18, "h": 20, "title": "Python ETL Pipeline", "desc": "- Cleansing & Normalization\n- 6 Battery Materials\n- Anonymized Suppliers\n- Inventory Snapshot Gen", "color": "#007BFF", "text_color": "white"},
        "DWH": {"x": 60, "y": 50, "w": 18, "h": 20, "title": "SQLite DWH", "desc": "Star Schema Model\n- Fact_Procurement\n- Fact_Inventory\n- 4 Dimension Tables", "color": "#28A745", "text_color": "white"},
        "PBI": {"x": 85, "y": 50, "w": 18, "h": 20, "title": "Power BI", "desc": "Executive Dashboard\n- 5 Analysis Pages\n- ~15 DAX Measures\n- Risk & Cost Trends", "color": "#FFC107", "text_color": "#212529"}
    }
    
    for key, info in boxes.items():
        rect = patches.FancyBboxPatch(
            (info["x"] - info["w"]/2, info["y"] - info["h"]/2), 
            info["w"], info["h"], 
            boxstyle="round,pad=1.5", 
            facecolor=info["color"], 
            edgecolor='#CED4DA', 
            linewidth=1.5
        )
        ax.add_patch(rect)
        
        # Title text
        ax.text(info["x"], info["y"] + info["h"]/4, info["title"], 
                ha='center', va='center', fontsize=11, fontweight='bold', color=info["text_color"])
        
        # Desc text
        ax.text(info["x"], info["y"] - info["h"]/6, info["desc"], 
                ha='center', va='center', fontsize=8, color=info["text_color"], linespacing=1.3)
        
    # Draw connecting arrows
    arrow_props = dict(facecolor='#495057', edgecolor='#495057', arrowstyle="->", lw=2.5, mutation_scale=15)
    
    ax.annotate("", xy=(26, 50), xytext=(19, 50), arrowprops=arrow_props)
    ax.annotate("", xy=(51, 50), xytext=(44, 50), arrowprops=arrow_props)
    ax.annotate("", xy=(76, 50), xytext=(69, 50), arrowprops=arrow_props)
    
    # Metadata footer
    ax.text(50, 5, "Technologies Used: Python (Pandas/Numpy/Matplotlib) | SQLite Database | Power BI (DAX)", 
            ha='center', va='center', fontsize=9, color='#6C757D', fontstyle='italic')
    
    plt.tight_layout()
    plt.savefig(os.path.join(IMAGES_DIR, "architecture.png"), bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    print("Generated architecture.png")

def generate_star_schema():
    fig, ax = plt.subplots(figsize=(14, 9), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    
    fig.patch.set_facecolor('#F8F9FA')
    
    # Title
    ax.text(50, 96, "Data Warehouse Star Schema Design (EV Battery Sourcing)", 
            ha='center', va='center', fontsize=18, fontweight='bold', color='#1A2530')
    
    # helper for drawing table boxes
    def draw_table(x, y, w, h, title, cols, is_fact=False):
        color = '#D4EDDA' if is_fact else '#CCE5FF'
        border_color = '#28A745' if is_fact else '#0056B3'
        title_color = '#155724' if is_fact else '#004085'
        
        # Table card
        rect = patches.FancyBboxPatch(
            (x - w/2, y - h/2), w, h,
            boxstyle="round,pad=1.0",
            facecolor=color,
            edgecolor=border_color,
            linewidth=1.8
        )
        ax.add_patch(rect)
        
        # Title
        ax.text(x, y + h/2.4, title, ha='center', va='center', 
                fontsize=11, fontweight='bold', color=title_color)
        
        # Columns
        col_text = "\n".join(cols)
        ax.text(x - w/2.2, y - h/12, col_text, ha='left', va='center', 
                fontsize=8.5, color='#212529', linespacing=1.4, family='monospace')

    # Dimensions
    draw_table(15, 75, 20, 20, "DimSupplier", [
        "Supplier_ID [PK]",
        "Supplier_Name",
        "Country",
        "Region",
        "Battery_Component",
        "Certification",
        "Quality_Rating",
        "Preferred_Supplier"
    ])
    
    draw_table(15, 25, 20, 20, "DimMaterial", [
        "Material_ID [PK]",
        "Material_Name",
        "Category",
        "Unit",
        "Safety_Stock",
        "Lead_Time",
        "MOQ"
    ])
    
    draw_table(85, 75, 20, 15, "DimWarehouse", [
        "Warehouse_ID [PK]",
        "Warehouse_Name",
        "Region"
    ])
    
    draw_table(85, 25, 20, 20, "DimCalendar", [
        "Date [PK]",
        "Year",
        "Month",
        "Month_Name",
        "Quarter",
        "Day_of_Week",
        "Day_Name",
        "Is_Weekend"
    ])

    # Facts in the center
    draw_table(50, 65, 24, 30, "Fact_Procurement", [
        "Purchase_Order_ID [PK]",
        "Supplier_ID [FK]",
        "Material_ID [FK]",
        "Warehouse_ID [FK]",
        "Order_Date [FK]",
        "Delivery_Date",
        "Ordered_Qty",
        "Received_Qty",
        "Unit_Cost",
        "Freight_Cost",
        "Total_Cost",
        "Payment_Status",
        "Lead_Time",
        "Delivery_Delay",
        "Late_Delivery_Flag",
        "Supplier_Perf_Score"
    ], is_fact=True)
    
    draw_table(50, 20, 24, 20, "Fact_Inventory", [
        "Warehouse_ID [FK, PK]",
        "Material_ID [FK, PK]",
        "Date [FK, PK]",
        "Current_Stock",
        "Reorder_Level",
        "Safety_Stock",
        "Inventory_Value",
        "Inventory_Turnover"
    ], is_fact=True)

    # Draw lines connecting dimensions to facts
    arrow_style = dict(arrowstyle="-", color='#495057', lw=1.5, ls='--')
    
    # DimSupplier to Fact_Procurement
    ax.annotate("", xy=(37, 65), xytext=(26, 75), arrowprops=arrow_style)
    # DimMaterial to Fact_Procurement & Fact_Inventory
    ax.annotate("", xy=(37, 55), xytext=(26, 25), arrowprops=arrow_style)
    ax.annotate("", xy=(37, 20), xytext=(26, 25), arrowprops=arrow_style)
    # DimWarehouse to Fact_Procurement & Fact_Inventory
    ax.annotate("", xy=(63, 65), xytext=(74, 75), arrowprops=arrow_style)
    ax.annotate("", xy=(63, 20), xytext=(74, 75), arrowprops=arrow_style)
    # DimCalendar to Fact_Procurement & Fact_Inventory
    ax.annotate("", xy=(63, 50), xytext=(74, 25), arrowprops=arrow_style)
    ax.annotate("", xy=(63, 20), xytext=(74, 25), arrowprops=arrow_style)
    
    plt.savefig(os.path.join(IMAGES_DIR, "star_schema.png"), bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    print("Generated star_schema.png")

if __name__ == "__main__":
    generate_architecture()
    generate_star_schema()
