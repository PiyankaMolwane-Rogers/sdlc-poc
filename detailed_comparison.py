import pandas as pd
from difflib import SequenceMatcher

def detailed_field_comparison(file1_path, file2_path):
    """Show detailed differences between Excel files"""
    
    df1 = pd.read_excel(file1_path)
    df2 = pd.read_excel(file2_path)
    
    print("DETAILED FIELD-BY-FIELD COMPARISON")
    print("=" * 60)
    
    # Focus on fields with lower similarity
    low_similarity_fields = ['Steps', 'Expected_Result', 'Preconditions']
    
    for field in low_similarity_fields:
        if field in df1.columns and field in df2.columns:
            print(f"\n{field.upper()} FIELD ANALYSIS:")
            print("-" * 40)
            
            series1 = df1[field].fillna('').astype(str)
            series2 = df2[field].fillna('').astype(str)
            
            differences_found = 0
            
            for i in range(min(len(series1), len(series2))):
                similarity = SequenceMatcher(None, series1.iloc[i], series2.iloc[i]).ratio()
                
                if similarity < 0.9:  # Show rows with <90% similarity
                    differences_found += 1
                    print(f"\nRow {i+1} (Similarity: {similarity:.1%}):")
                    print(f"File 1096: {series1.iloc[i][:100]}...")
                    print(f"File 1095: {series2.iloc[i][:100]}...")
                    
                    if differences_found >= 3:  # Limit to first 3 differences
                        print("... (showing first 3 differences)")
                        break
            
            if differences_found == 0:
                print("No significant differences found in this field")

if __name__ == "__main__":
    file1 = r"C:\Users\MA001091293\Downloads\1096.xlsx"
    file2 = r"C:\Users\MA001091293\Downloads\1095.xlsx"
    
    detailed_field_comparison(file1, file2)