import pandas as pd
import re

def fix_excel_format(file_path):
    # Read the Excel file
    df = pd.read_excel(file_path)
    
    # Split test cases that are combined in single cells
    fixed_rows = []
    
    for _, row in df.iterrows():
        description = str(row['description'])
        
        # Check if description contains multiple test cases
        if '### Test Case' in description or '**Test Case' in description:
            # Split by test case markers
            test_cases = re.split(r'(?=### Test Case|\*\*Test Case)', description)
            
            for i, test_case in enumerate(test_cases):
                if test_case.strip():
                    # Extract title from test case
                    title_match = re.search(r'(?:### |\*\*)?Test Case \d+:?\s*(.+?)(?:\*\*|\n)', test_case)
                    title = title_match.group(1) if title_match else f"Test Case {i+1}"
                    
                    fixed_rows.append({
                        'User Story': row['User Story'],
                        'User Story Id': f"{row['User Story Id']}.{i+1}" if i > 0 else row['User Story Id'],
                        'subject': title.strip(),
                        'description': test_case.strip()
                    })
        else:
            fixed_rows.append({
                'User Story': row['User Story'],
                'User Story Id': row['User Story Id'],
                'subject': row['subject'],
                'description': description
            })
    
    # Create new DataFrame
    fixed_df = pd.DataFrame(fixed_rows)
    
    # Save to new file
    output_path = file_path.replace('.xlsx', '_formatted.xlsx')
    fixed_df.to_excel(output_path, index=False)
    
    print(f"Fixed Excel file saved as: {output_path}")
    print(f"Original rows: {len(df)}, Fixed rows: {len(fixed_df)}")
    
    return output_path

if __name__ == "__main__":
    file_path = r"C:\Users\MA001091293\Downloads\539.xlsx"
    fix_excel_format(file_path)