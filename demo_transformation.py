import pandas as pd
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from TestCaseGeneration.test_case.test_case_formatter import create_formatted_excel_output

def transform_excel_format():
    """Transform the current Excel format to the desired format"""
    
    # Input and output files
    input_file = r"C:\Users\MA001091293\Downloads\563.xlsx"
    desired_format_file = r"C:\Users\MA001091293\Downloads\parsed_test_cases (2) 1.xlsx"
    
    print("=== TRANSFORMATION DEMO ===")
    print(f"Input file: {input_file}")
    print(f"Desired format reference: {desired_format_file}")
    
    # Read the current output
    df_current = pd.read_excel(input_file)
    print(f"\nCurrent format:")
    print(f"  Columns: {list(df_current.columns)}")
    print(f"  Shape: {df_current.shape}")
    print(f"  Test cases stored in: 'description' column as long text")
    
    # Read the desired format for comparison
    df_desired = pd.read_excel(desired_format_file, sheet_name=0)
    print(f"\nDesired format:")
    print(f"  Columns: {list(df_desired.columns)}")
    print(f"  Shape: {df_desired.shape}")
    print(f"  Test cases stored in: separate structured columns")
    
    # Transform using our formatter
    test_case_data = []
    for _, row in df_current.iterrows():
        test_case_data.append({
            'User Story': row['User Story'],
            'User Story Id': row['User Story Id'],
            'description': row['description'],
            'subject': row['subject']
        })
    
    output_json = {
        'output_response': {
            'test_case_generation': test_case_data
        }
    }
    
    # Create formatted output
    formatted_file = create_formatted_excel_output(
        output_json, 
        "Eliminate friction for customers who receive a credit or discount by seamlessly applying and presenting the credit/discount on customers next bill (when eligible)."
    )
    
    print(f"\n=== TRANSFORMATION COMPLETE ===")
    print(f"New formatted file: {formatted_file}")
    
    # Read and compare the result
    df_result = pd.read_excel(formatted_file, sheet_name=0)
    print(f"\nTransformed format:")
    print(f"  Columns: {list(df_result.columns)}")
    print(f"  Shape: {df_result.shape}")
    print(f"  Matches desired format: {list(df_result.columns) == list(df_desired.columns)}")
    
    print(f"\n=== SAMPLE OUTPUT ===")
    print("First transformed test case:")
    for col in df_result.columns:
        print(f"  {col}: {df_result[col].iloc[0]}")
    
    return formatted_file

if __name__ == "__main__":
    transform_excel_format()