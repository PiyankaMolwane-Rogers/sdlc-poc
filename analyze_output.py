import pandas as pd
import sys

def analyze_excel_output(file_path):
    try:
        # Read the Excel file
        df = pd.read_excel(file_path)
        
        print("=" * 80)
        print("EXCEL OUTPUT ANALYSIS")
        print("=" * 80)
        
        # Basic info
        print(f"File: {file_path}")
        print(f"Dimensions: {df.shape[0]} rows x {df.shape[1]} columns")
        print(f"Columns: {list(df.columns)}")
        
        print("\n" + "=" * 80)
        print("QUALITY ASSESSMENT")
        print("=" * 80)
        
        # Check for required columns
        required_columns = ['Test_ID', 'Title', 'Category', 'Steps', 'Expected_Result']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"X Missing required columns: {missing_columns}")
        else:
            print("✓ All required columns present")
        
        # Check data quality
        total_rows = len(df)
        empty_test_ids = df['Test_ID'].isna().sum() if 'Test_ID' in df.columns else 0
        empty_titles = df['Title'].isna().sum() if 'Title' in df.columns else 0
        empty_steps = df['Steps'].isna().sum() if 'Steps' in df.columns else 0
        
        print(f"Total test cases: {total_rows}")
        print(f"Empty Test IDs: {empty_test_ids}")
        print(f"Empty Titles: {empty_titles}")
        print(f"Empty Steps: {empty_steps}")
        
        # Quality score calculation
        completeness_score = ((total_rows - empty_test_ids - empty_titles - empty_steps) / (total_rows * 3)) * 100 if total_rows > 0 else 0
        
        print(f"\nCOMPLETENESS SCORE: {completeness_score:.1f}%")
        
        # Check test case quality
        print("\n" + "=" * 80)
        print("TEST CASE QUALITY ANALYSIS")
        print("=" * 80)
        
        if 'Steps' in df.columns:
            # Analyze steps quality
            detailed_steps = 0
            for idx, steps in df['Steps'].items():
                if pd.notna(steps) and len(str(steps)) > 50:  # Detailed steps
                    detailed_steps += 1
            
            steps_quality = (detailed_steps / total_rows) * 100 if total_rows > 0 else 0
            print(f"📝 Detailed steps: {detailed_steps}/{total_rows} ({steps_quality:.1f}%)")
        
        if 'Expected_Result' in df.columns:
            # Analyze expected results quality
            detailed_results = 0
            for idx, result in df['Expected_Result'].items():
                if pd.notna(result) and len(str(result)) > 30:  # Detailed results
                    detailed_results += 1
            
            results_quality = (detailed_results / total_rows) * 100 if total_rows > 0 else 0
            print(f"🎯 Detailed expected results: {detailed_results}/{total_rows} ({results_quality:.1f}%)")
        
        # Check for human-level quality indicators
        print("\n" + "=" * 80)
        print("🤖 HUMAN-LEVEL QUALITY INDICATORS")
        print("=" * 80)
        
        human_indicators = 0
        total_indicators = 0
        
        # Check for specific test data
        if 'Test_data' in df.columns:
            specific_test_data = df['Test_data'].str.contains('CUST_', na=False).sum()
            total_indicators += 1
            if specific_test_data > 0:
                human_indicators += 1
                print(f"✅ Specific test data (CUST_ IDs): {specific_test_data} cases")
            else:
                print(f"❌ Generic test data")
        
        # Check for detailed preconditions
        if 'Preconditions' in df.columns:
            detailed_preconditions = df['Preconditions'].str.len().fillna(0).mean()
            total_indicators += 1
            if detailed_preconditions > 100:
                human_indicators += 1
                print(f"✅ Detailed preconditions (avg {detailed_preconditions:.0f} chars)")
            else:
                print(f"❌ Basic preconditions (avg {detailed_preconditions:.0f} chars)")
        
        # Check for system integration
        if 'Impacted_Systems' in df.columns:
            system_integration = df['Impacted_Systems'].str.contains('v\\d+\\.\\d+', na=False).sum()
            total_indicators += 1
            if system_integration > 0:
                human_indicators += 1
                print(f"✅ System version details: {system_integration} cases")
            else:
                print(f"❌ Generic system references")
        
        # Check for API-specific details
        if 'Steps' in df.columns:
            api_details = df['Steps'].str.contains('/api/', na=False).sum()
            total_indicators += 1
            if api_details > 0:
                human_indicators += 1
                print(f"✅ API endpoint details: {api_details} cases")
            else:
                print(f"❌ Generic test steps")
        
        # Calculate human-level score
        human_level_score = (human_indicators / total_indicators) * 100 if total_indicators > 0 else 0
        
        print(f"\n🤖 HUMAN-LEVEL SCORE: {human_level_score:.1f}%")
        
        # Overall assessment
        print("\n" + "=" * 80)
        print("📋 OVERALL ASSESSMENT")
        print("=" * 80)
        
        overall_score = (completeness_score + human_level_score) / 2
        
        if overall_score >= 90:
            assessment = "🌟 EXCELLENT - Human-level quality achieved!"
        elif overall_score >= 75:
            assessment = "✅ GOOD - High quality test cases"
        elif overall_score >= 60:
            assessment = "⚠️ FAIR - Acceptable but needs improvement"
        else:
            assessment = "❌ POOR - Significant improvements needed"
        
        print(f"🎯 OVERALL SCORE: {overall_score:.1f}%")
        print(f"📊 ASSESSMENT: {assessment}")
        
        # Show sample test cases
        print("\n" + "=" * 80)
        print("📝 SAMPLE TEST CASES (First 3)")
        print("=" * 80)
        
        for i in range(min(3, len(df))):
            print(f"\n--- Test Case {i+1} ---")
            if 'Test_ID' in df.columns:
                print(f"ID: {df.iloc[i]['Test_ID']}")
            if 'Title' in df.columns:
                print(f"Title: {str(df.iloc[i]['Title'])[:100]}...")
            if 'Category' in df.columns:
                print(f"Category: {df.iloc[i]['Category']}")
            if 'Steps' in df.columns:
                steps = str(df.iloc[i]['Steps'])[:200] + "..." if len(str(df.iloc[i]['Steps'])) > 200 else str(df.iloc[i]['Steps'])
                print(f"Steps: {steps}")
        
        return overall_score >= 75  # Return True if quality is good
        
    except Exception as e:
        print(f"❌ Error analyzing file: {e}")
        return False

if __name__ == "__main__":
    file_path = r"C:\Users\Molwane.Priyanka\Downloads\799.xlsx"
    analyze_excel_output(file_path)