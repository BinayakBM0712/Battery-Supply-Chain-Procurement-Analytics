import os
import json

BASE_DIR = r"c:\Users\binay\OneDrive\Desktop\Data Analytics Projects\Battery Supply Chain & Procurement Analytics"
NOTEBOOKS_DIR = os.path.join(BASE_DIR, "notebooks")

def py_to_ipynb(py_filename, ipynb_filename, title, description):
    py_filepath = os.path.join(NOTEBOOKS_DIR, py_filename)
    ipynb_filepath = os.path.join(NOTEBOOKS_DIR, ipynb_filename)
    
    if not os.path.exists(py_filepath):
        print(f"Error: {py_filepath} does not exist.")
        return
        
    print(f"Converting {py_filename} to {ipynb_filename}...")
    
    # Read the python script lines
    with open(py_filepath, 'r') as f:
        lines = f.readlines()
        
    # Split code by blocks. We can use comments starting with "#" followed by " " as Markdown boundaries,
    # or just treat sections of print statements or specific blocks as separate cells.
    # For a clean notebook, let's group lines into cells.
    cells = []
    
    # Add title card
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            f"# {title}\n",
            f"**Description:** {description}\n"
        ]
    })
    
    current_cell_lines = []
    
    for line in lines:
        if line.strip().startswith('#') and len(line.strip()) > 3 and line.strip().startswith('# '):
            # If we have collected code lines, add them as a code cell first
            if current_cell_lines:
                cells.append({
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": current_cell_lines
                })
                current_cell_lines = []
            
            # Add this comment as a markdown cell
            cells.append({
                "cell_type": "markdown",
                "metadata": {},
                "source": [line.replace('# ', '').strip() + "\n"]
            })
        else:
            current_cell_lines.append(line)
            
    # Add final code cell if any lines remain
    if current_cell_lines:
        cells.append({
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": current_cell_lines
        })

    # Assemble notebook dictionary
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    
    with open(ipynb_filepath, 'w') as f:
        json.dump(notebook, f, indent=1)
        
    print(f"Created notebook: {ipynb_filepath}")

if __name__ == "__main__":
    py_to_ipynb(
        "data_etl.py", 
        "01_data_etl.ipynb", 
        "01. Data ETL Pipeline", 
        "Downloads USAID SCMS raw procurement shipment dataset, cleans dates and null values, maps categories into EV battery metals, and structures the output as clean Star Schema dimensions and facts."
    )
    py_to_ipynb(
        "eda_analysis.py", 
        "02_eda_analysis.ipynb", 
        "02. Exploratory Data Analysis & Visualizations", 
        "Ingests the SQLite database and uses Matplotlib to run monthly procurement trend analyses, country-wise and category-wise spendings, supplier scorecard metrics, lead times, and inventory distribution visualizations."
    )
