#!/usr/bin/env python3
"""
Script to read Excel file and extract column structure
"""

import pandas as pd
import sys

def read_excel_columns(file_path):
    """Read Excel file and extract column structure"""
    try:
        # Read the Excel file
        df = pd.read_excel(file_path, engine='openpyxl')
        
        print("Excel File Analysis")
        print("=" * 50)
        print(f"File: {file_path}")
        print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
        
        print(f"\nColumn Names:")
        for i, col in enumerate(df.columns, 1):
            print(f"{i:2d}. {col}")
        
        print(f"\nSample Data (first 3 rows):")
        print(df.head(3).to_string())
        
        # Return column list for code generation
        return list(df.columns)
        
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return None

if __name__ == "__main__":
    file_path = r"C:\Users\MA001091293\Downloads\569.xlsx"
    columns = read_excel_columns(file_path)
    
    if columns:
        print(f"\nColumn List for Code:")
        print(f"columns = {columns}")
        
        print(f"\nJavaScript Array:")
        js_array = "[" + ", ".join([f"'{col}'" for col in columns]) + "]"
        print(js_array)