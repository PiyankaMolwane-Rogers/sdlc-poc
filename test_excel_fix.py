import pandas as pd
import os

# Test the Excel reading fix
def test_excel_reading():
    try:
        # Read the Excel file
        df = pd.read_excel('test_file.xlsx')
        print("=== ORIGINAL READING ===")
        print(f"Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        print(f"First row: {df.iloc[0].to_dict()}")
        
        # Apply the fix from views.py
        if len(df) > 0:
            first_row = df.iloc[0]
            if any(str(val).lower() in ['user story', 'acceptance criteria', 'description'] for val in first_row if pd.notna(val)):
                # First row contains headers, use it
                df.columns = first_row
                df = df.drop(df.index[0]).reset_index(drop=True)
                print("\n=== AFTER FIX ===")
                print(f"Fixed columns: {list(df.columns)}")
                print(f"Fixed shape: {df.shape}")
                
                # Show first few user stories
                for i in range(min(3, len(df))):
                    print(f"\nUser Story {i+1}:")
                    for col in df.columns:
                        val = df.iloc[i][col]
                        if pd.notna(val) and str(val).strip():
                            print(f"  {col}: {str(val)[:100]}...")
                            
                return True
        return False
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    test_excel_reading()