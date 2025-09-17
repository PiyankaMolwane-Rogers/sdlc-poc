import pandas as pd
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from TestCaseGeneration.test_case.test_case_formatter import format_test_cases_to_desired_structure

# Test with latest file
df = pd.read_excel(r"C:\Users\MA001091293\Downloads\567.xlsx")

test_case_data = []
for _, row in df.iterrows():
    test_case_data.append({
        'User Story': row['User Story'],
        'description': row['description'],
        'subject': row['subject']
    })

# Test the structured format
structured_df = format_test_cases_to_desired_structure(test_case_data, "Business Requirement")
structured_records = structured_df.to_dict('records')

print("Structured output for web display:")
print(f"Number of structured test cases: {len(structured_records)}")
print("\nFirst structured test case:")
for key, value in structured_records[0].items():
    print(f"  {key}: {value}")

print(f"\nColumns available: {list(structured_df.columns)}")
print("This structured data can now be displayed in a table format on the web page.")