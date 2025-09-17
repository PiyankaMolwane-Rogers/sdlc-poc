import pandas as pd
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from TestCaseGeneration.test_case.test_case_formatter import create_formatted_excel_output

# Read the current output
df = pd.read_excel(r"C:\Users\MA001091293\Downloads\563.xlsx")

# Convert to expected format
test_case_data = []
for _, row in df.iterrows():
    test_case_data.append({
        'User Story': row['User Story'],
        'description': row['description'],
        'subject': row['subject']
    })

output_json = {'output_response': {'test_case_generation': test_case_data}}

# Generate formatted output
formatted_file = create_formatted_excel_output(output_json, "Business Requirement")
print(f"Formatted file created: {formatted_file}")

# Verify structure
df_new = pd.read_excel(formatted_file)
print(f"New format columns: {list(df_new.columns)}")
print(f"Shape: {df_new.shape}")