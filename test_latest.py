import pandas as pd
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from TestCaseGeneration.test_case.test_case_formatter import create_formatted_excel_output

# Test with latest file
df = pd.read_excel(r"C:\Users\MA001091293\Downloads\567.xlsx")
print(f"Latest file structure: {list(df.columns)}")
print(f"Shape: {df.shape}")

test_case_data = []
for _, row in df.iterrows():
    test_case_data.append({
        'User Story': row['User Story'],
        'description': row['description'],
        'subject': row['subject']
    })

output_json = {'output_response': {'test_case_generation': test_case_data}}
formatted_file = create_formatted_excel_output(output_json, "Business Requirement")

df_new = pd.read_excel(formatted_file)
print(f"Formatted file: {formatted_file}")
print(f"New columns: {list(df_new.columns)}")
print(f"New shape: {df_new.shape}")