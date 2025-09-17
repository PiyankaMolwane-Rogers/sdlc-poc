import pandas as pd
import numpy as np
from difflib import SequenceMatcher

def analyze_excel_files(file1_path, file2_path):
    """Compare two Excel files for similarity and consistency"""
    
    print("EXCEL FILE COMPARISON ANALYSIS")
    print("=" * 50)
    
    try:
        # Read both Excel files
        df1 = pd.read_excel(file1_path)
        df2 = pd.read_excel(file2_path)
        
        print(f"File 1: {file1_path}")
        print(f"   Rows: {len(df1)}, Columns: {len(df1.columns)}")
        print(f"File 2: {file2_path}")
        print(f"   Rows: {len(df2)}, Columns: {len(df2.columns)}")
        print()
        
        # 1. STRUCTURE COMPARISON
        print("STRUCTURE ANALYSIS:")
        print("-" * 30)
        
        # Column comparison
        cols1 = set(df1.columns)
        cols2 = set(df2.columns)
        
        common_cols = cols1.intersection(cols2)
        unique_to_1 = cols1 - cols2
        unique_to_2 = cols2 - cols1
        
        print(f"Common columns: {len(common_cols)}")
        if common_cols:
            print(f"   {list(common_cols)}")
        
        if unique_to_1:
            print(f"Only in File 1: {list(unique_to_1)}")
        if unique_to_2:
            print(f"Only in File 2: {list(unique_to_2)}")
        
        structure_similarity = len(common_cols) / max(len(cols1), len(cols2)) * 100
        print(f"Structure Similarity: {structure_similarity:.1f}%")
        print()
        
        # 2. CONTENT COMPARISON (for common columns)
        print("CONTENT ANALYSIS:")
        print("-" * 30)
        
        content_similarities = {}
        
        for col in common_cols:
            if col in df1.columns and col in df2.columns:
                # Convert to string and handle NaN
                series1 = df1[col].fillna('').astype(str)
                series2 = df2[col].fillna('').astype(str)
                
                # Calculate similarity for each row pair
                similarities = []
                max_rows = min(len(series1), len(series2))
                
                for i in range(max_rows):
                    sim = SequenceMatcher(None, series1.iloc[i], series2.iloc[i]).ratio()
                    similarities.append(sim)
                
                if similarities:
                    avg_similarity = np.mean(similarities) * 100
                    content_similarities[col] = avg_similarity
                    print(f"   {col}: {avg_similarity:.1f}% similar")
        
        overall_content_similarity = np.mean(list(content_similarities.values())) if content_similarities else 0
        print(f"Overall Content Similarity: {overall_content_similarity:.1f}%")
        print()
        
        # 3. DATA QUALITY COMPARISON
        print("DATA QUALITY ANALYSIS:")
        print("-" * 30)
        
        # Check for empty cells
        empty1 = df1.isnull().sum().sum()
        empty2 = df2.isnull().sum().sum()
        
        total_cells1 = len(df1) * len(df1.columns)
        total_cells2 = len(df2) * len(df2.columns)
        
        completeness1 = (1 - empty1/total_cells1) * 100 if total_cells1 > 0 else 0
        completeness2 = (1 - empty2/total_cells2) * 100 if total_cells2 > 0 else 0
        
        print(f"File 1 Completeness: {completeness1:.1f}% ({empty1} empty cells)")
        print(f"File 2 Completeness: {completeness2:.1f}% ({empty2} empty cells)")
        print()
        
        # 4. SAMPLE DATA PREVIEW
        print("SAMPLE DATA PREVIEW:")
        print("-" * 30)
        
        print("File 1 - First 3 rows:")
        print(df1.head(3).to_string(max_cols=5, max_colwidth=30))
        print()
        
        print("File 2 - First 3 rows:")
        print(df2.head(3).to_string(max_cols=5, max_colwidth=30))
        print()
        
        # 5. FINAL CONSISTENCY ASSESSMENT
        print("CONSISTENCY ASSESSMENT:")
        print("-" * 30)
        
        # Calculate overall consistency score
        consistency_factors = {
            'Structure': structure_similarity,
            'Content': overall_content_similarity,
            'Completeness': min(completeness1, completeness2)
        }
        
        overall_consistency = np.mean(list(consistency_factors.values()))
        
        print(f"Structure Consistency: {structure_similarity:.1f}%")
        print(f"Content Consistency: {overall_content_similarity:.1f}%")
        print(f"Data Quality Consistency: {min(completeness1, completeness2):.1f}%")
        print()
        print(f"OVERALL CONSISTENCY: {overall_consistency:.1f}%")
        
        # Consistency verdict
        if overall_consistency >= 90:
            verdict = "HIGHLY CONSISTENT"
        elif overall_consistency >= 70:
            verdict = "MODERATELY CONSISTENT"
        elif overall_consistency >= 50:
            verdict = "SOMEWHAT CONSISTENT"
        else:
            verdict = "INCONSISTENT"
        
        print(f"VERDICT: {verdict}")
        
        return {
            'structure_similarity': structure_similarity,
            'content_similarity': overall_content_similarity,
            'overall_consistency': overall_consistency,
            'verdict': verdict
        }
        
    except Exception as e:
        print(f"Error analyzing files: {str(e)}")
        return None

if __name__ == "__main__":
    file1 = r"C:\Users\MA001091293\Downloads\1096.xlsx"
    file2 = r"C:\Users\MA001091293\Downloads\1095.xlsx"
    
    result = analyze_excel_files(file1, file2)