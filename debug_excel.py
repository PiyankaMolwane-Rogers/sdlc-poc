import pandas as pd

# Read the new Excel file
df = pd.read_excel(r'C:\Users\MA001091293\Downloads\539.xlsx')

print("=== EXCEL STRUCTURE ANALYSIS ===")
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print()

print("=== FIRST 5 ROWS ===")
for i in range(min(5, len(df))):
    print(f"Row {i}: {dict(df.iloc[i])}")
print()

# Check if first row contains headers
if len(df) > 0:
    first_row_values = [str(val).lower() for val in df.iloc[0] if pd.notna(val)]
    print(f"First row values: {first_row_values}")
    
    header_keywords = ['user story', 'acceptance criteria', 'description', 'story', 'criteria']
    has_headers = any(keyword in ' '.join(first_row_values) for keyword in header_keywords)
    print(f"First row contains header keywords: {has_headers}")
    
    if has_headers:
        print("\n=== APPLYING FIX ===")
        corrected_df = df.copy()
        corrected_df.columns = df.iloc[0]
        corrected_df = corrected_df.drop(corrected_df.index[0]).reset_index(drop=True)
        print(f"Corrected columns: {list(corrected_df.columns)}")
        print(f"Corrected shape: {corrected_df.shape}")
        
        print("\n=== SAMPLE CORRECTED DATA ===")
        for i in range(min(3, len(corrected_df))):
            print(f"User Story {i+1}:")
            for col in corrected_df.columns:
                val = corrected_df.iloc[i][col]
                if pd.notna(val) and str(val).strip():
                    print(f"  {col}: {str(val)[:100]}...")
            print("-" * 50)