import pandas as pd
import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.join(os.getcwd(), 'app'))

# Import the fixed function
from TestCaseGeneration.test_case.views import excel_read_extract

print("=== TESTING THE FIX ===")
file_path = r'C:\Users\MA001091293\Downloads\TMTB-55960_USs With AC.xlsx'

print("1. BEFORE FIX (fix_headers=False):")
df_before = excel_read_extract(file_path, fix_headers=False)
print(f"   Columns: {list(df_before.columns)}")
print(f"   Shape: {df_before.shape}")
print()

print("2. AFTER FIX (fix_headers=True):")
df_after = excel_read_extract(file_path, fix_headers=True)
print(f"   Columns: {list(df_after.columns)}")
print(f"   Shape: {df_after.shape}")
print()

print("3. SAMPLE DATA AFTER FIX:")
if 'User Story' in df_after.columns:
    print("✅ SUCCESS: Found 'User Story' column")
    
    # Check if we can find description column
    desc_col = None
    for col in df_after.columns:
        if col and isinstance(col, str) and ('story' in col.lower() or 'user' in col.lower()):
            desc_col = col
            break
    
    if desc_col:
        print(f"✅ SUCCESS: Will use '{desc_col}' as description column")
        
        print("\nSample user stories that LLM will receive:")
        for i in range(min(2, len(df_after))):
            user_story = df_after.iloc[i][desc_col]
            if pd.notna(user_story):
                print(f"\nUser Story {i+1}:")
                print(f"  Content: {str(user_story)[:100]}...")
                
                # Show what gets sent to LLM
                llm_input = f"User Story: {user_story}"
                if 'Acceptance Criteria' in df_after.columns:
                    criteria = df_after.iloc[i]['Acceptance Criteria']
                    if pd.notna(criteria):
                        llm_input += f"\nAcceptance Criteria: {criteria}"
                
                print(f"  LLM Input Length: {len(llm_input)} chars")
                print(f"  Contains 'Brand Manager': {'Brand Manager' in str(user_story)}")
                print(f"  Contains 'Self-Care': {'Self-Care' in str(user_story)}")
    else:
        print("❌ ERROR: No suitable description column found")
else:
    print("❌ ERROR: 'User Story' column not found after fix")
    print(f"Available columns: {list(df_after.columns)}")