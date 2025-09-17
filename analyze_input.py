import pandas as pd

# Analyze the input Excel file
file_path = r'C:\Users\MA001091293\Downloads\TMTB-55960_USs With AC.xlsx'

print("=== ANALYZING INPUT EXCEL FILE ===")
print(f"File: {file_path}")
print()

try:
    # Read the Excel file as pandas normally would
    df = pd.read_excel(file_path)
    print("=== RAW PANDAS READING ===")
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print()
    
    print("=== FIRST 5 ROWS (RAW) ===")
    for i in range(min(5, len(df))):
        print(f"Row {i}:")
        for col in df.columns:
            val = df.iloc[i][col]
            if pd.notna(val):
                print(f"  {col}: {str(val)[:80]}...")
        print()
    
    # Apply the header fix logic
    print("=== APPLYING HEADER FIX ===")
    if len(df) > 0:
        # Check both row 0 and row 1 for headers
        for row_idx in [0, 1]:
            if row_idx < len(df):
                check_row = df.iloc[row_idx]
                check_row_values = [str(val).lower() for val in check_row if pd.notna(val)]
                header_keywords = ['user story', 'acceptance criteria', 'description', 'story', 'criteria']
                
                print(f"Row {row_idx} values: {check_row_values}")
                
                # Check if any row value contains header keywords
                has_headers = any(any(keyword in val for keyword in header_keywords) for val in check_row_values)
                print(f"Row {row_idx} has headers: {has_headers}")
                
                if has_headers:
                    first_row = check_row
                    header_row_idx = row_idx
                    break
        else:
            has_headers = False
            header_row_idx = 0
        
        if has_headers:
            print(f"FIXING HEADERS using row {header_row_idx}...")
            # Apply the fix
            df_fixed = df.copy()
            df_fixed.columns = df.iloc[header_row_idx]
            df_fixed = df_fixed.drop(df_fixed.index[header_row_idx]).reset_index(drop=True)
            # Also drop row 0 if it was empty and we used row 1
            if header_row_idx == 1 and df.iloc[0].isna().all():
                df_fixed = df_fixed.drop(df_fixed.index[0]).reset_index(drop=True)
            
            print(f"Fixed columns: {list(df_fixed.columns)}")
            print(f"Fixed shape: {df_fixed.shape}")
            print()
            
            print("=== WHAT LLM SHOULD RECEIVE ===")
            print("Each user story will be sent to LLM as:")
            print()
            
            for i in range(min(3, len(df_fixed))):
                print(f"USER STORY {i+1}:")
                for col in df_fixed.columns:
                    val = df_fixed.iloc[i][col]
                    if pd.notna(val) and str(val).strip():
                        print(f"  {col}: {str(val)}")
                print()
                print("LLM INPUT WOULD BE:")
                user_story_text = ""
                for col in df_fixed.columns:
                    val = df_fixed.iloc[i][col]
                    if pd.notna(val) and str(val).strip():
                        user_story_text += f"{col}: {val}\n"
                
                print(f"PROMPT + CONTEXT + '{user_story_text.strip()}'")
                print("=" * 80)
                print()

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()