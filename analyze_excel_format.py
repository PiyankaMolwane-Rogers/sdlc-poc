import pandas as pd
import sys

def analyze_excel_file(file_path):
    """Analyze Excel file structure and content"""
    print(f"\n=== Analyzing: {file_path} ===")
    
    try:
        # Read all sheets
        excel_file = pd.ExcelFile(file_path)
        print(f"Sheets: {excel_file.sheet_names}")
        
        for sheet_name in excel_file.sheet_names:
            print(f"\n--- Sheet: {sheet_name} ---")
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            print(f"Shape: {df.shape}")
            print(f"Columns: {list(df.columns)}")
            
            # Show first few rows
            print("\nFirst 3 rows:")
            print(df.head(3).to_string())
            
            # Check for empty rows/columns
            print(f"\nEmpty rows: {df.isnull().all(axis=1).sum()}")
            print(f"Empty columns: {df.isnull().all(axis=0).sum()}")
            
    except Exception as e:
        print(f"Error reading {file_path}: {e}")

if __name__ == "__main__":
    # Analyze both files
    current_output = r"C:\Users\MA001091293\Downloads\563.xlsx"
    desired_format = r"C:\Users\MA001091293\Downloads\parsed_test_cases (2) 1.xlsx"
    
    analyze_excel_file(current_output)
    analyze_excel_file(desired_format)