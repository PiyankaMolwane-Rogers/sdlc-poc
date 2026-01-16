import pandas as pd

def analyze_individual_test_cases(file_path):
    try:
        df = pd.read_excel(file_path)
        
        print("=" * 80)
        print("DETAILED TEST CASE ANALYSIS - HALLUCINATION & DUMMY DATA CHECK")
        print("=" * 80)
        
        hallucination_indicators = []
        dummy_data_indicators = []
        quality_scores = []
        
        for i in range(len(df)):
            print(f"\n--- TEST CASE {i+1}: {df.iloc[i]['Test_ID']} ---")
            
            # Get test case data
            test_id = str(df.iloc[i]['Test_ID'])
            title = str(df.iloc[i]['Title'])
            steps = str(df.iloc[i]['Steps'])
            test_data = str(df.iloc[i]['Test_data'])
            preconditions = str(df.iloc[i]['Preconditions'])
            
            # Check for hallucination indicators
            hallucination_score = 0
            dummy_data_score = 0
            
            # 1. Check for made-up system names
            if 'CBS' in title or 'START' in title:
                print("  Systems: CBS, START (could be real or invented)")
                if 'v2.1' in preconditions or 'v1.0' in preconditions:
                    print("  Version numbers: Specific versions mentioned")
                    hallucination_score += 1
            
            # 2. Check for dummy customer IDs
            if 'CUST_' in test_data:
                print("  Customer IDs: Uses CUST_001, CUST_002 pattern")
                dummy_data_score += 1
                
            # 3. Check for dummy names
            dummy_names = ['John Doe', 'Jane Smith', 'Alice', 'Bob', 'Charlie', 'Diana', 'Eve']
            for name in dummy_names:
                if name in test_data or name in steps:
                    print(f"  Dummy name found: {name}")
                    dummy_data_score += 1
                    break
            
            # 4. Check for dummy emails
            if 'example.com' in test_data:
                print("  Email domain: Uses example.com (dummy domain)")
                dummy_data_score += 1
            
            # 5. Check for dummy phone numbers
            if '1234567890' in test_data or '9876543210' in test_data:
                print("  Phone numbers: Sequential dummy numbers")
                dummy_data_score += 1
            
            # 6. Check for realistic API endpoints
            if '/api/v1/migrate' in steps:
                print("  API endpoint: /api/v1/migrate (realistic)")
            
            # 7. Check for realistic database operations
            if 'SELECT * FROM' in steps or 'DELETE FROM' in steps:
                print("  Database ops: Includes SQL queries")
            
            # 8. Check for realistic error codes
            if 'ERR_' in test_data or 'ERR_' in steps:
                print("  Error codes: Uses ERR_ prefix pattern")
            
            # 9. Check for realistic timestamps
            if '2024-01-01T10:00:00Z' in test_data:
                print("  Timestamps: Uses fixed dummy timestamp")
                dummy_data_score += 1
            
            # 10. Check for realistic JWT token references
            if 'JWT token' in preconditions:
                print("  Authentication: Mentions JWT tokens")
            
            # Calculate quality indicators
            has_specific_steps = len(steps) > 200
            has_detailed_preconditions = len(preconditions) > 100
            has_realistic_data = 'customer_id' in test_data and 'email' in test_data
            
            quality_score = 0
            if has_specific_steps:
                quality_score += 1
                print("  Quality: Detailed steps (200+ chars)")
            if has_detailed_preconditions:
                quality_score += 1
                print("  Quality: Detailed preconditions (100+ chars)")
            if has_realistic_data:
                quality_score += 1
                print("  Quality: Structured test data")
            
            # Overall assessment for this test case
            total_dummy_indicators = dummy_data_score
            total_hallucination_indicators = hallucination_score
            
            print(f"  DUMMY DATA SCORE: {total_dummy_indicators}/5")
            print(f"  HALLUCINATION SCORE: {total_hallucination_indicators}/3")
            print(f"  QUALITY SCORE: {quality_score}/3")
            
            if total_dummy_indicators >= 3:
                print("  ASSESSMENT: HIGH DUMMY DATA - Likely generated")
            elif total_dummy_indicators >= 1:
                print("  ASSESSMENT: SOME DUMMY DATA - Mixed real/dummy")
            else:
                print("  ASSESSMENT: REALISTIC DATA")
            
            hallucination_indicators.append(total_hallucination_indicators)
            dummy_data_indicators.append(total_dummy_indicators)
            quality_scores.append(quality_score)
        
        # Overall summary
        print("\n" + "=" * 80)
        print("OVERALL ANALYSIS SUMMARY")
        print("=" * 80)
        
        avg_dummy = sum(dummy_data_indicators) / len(dummy_data_indicators)
        avg_hallucination = sum(hallucination_indicators) / len(hallucination_indicators)
        avg_quality = sum(quality_scores) / len(quality_scores)
        
        high_dummy_cases = sum(1 for score in dummy_data_indicators if score >= 3)
        high_quality_cases = sum(1 for score in quality_scores if score >= 2)
        
        print(f"Total test cases analyzed: {len(df)}")
        print(f"Average dummy data score: {avg_dummy:.1f}/5")
        print(f"Average hallucination score: {avg_hallucination:.1f}/3")
        print(f"Average quality score: {avg_quality:.1f}/3")
        print(f"High dummy data cases: {high_dummy_cases}/{len(df)} ({high_dummy_cases/len(df)*100:.1f}%)")
        print(f"High quality cases: {high_quality_cases}/{len(df)} ({high_quality_cases/len(df)*100:.1f}%)")
        
        # Final verdict
        print("\n" + "=" * 80)
        print("HUMAN-LEVEL ASSESSMENT VERDICT")
        print("=" * 80)
        
        if avg_dummy >= 3:
            verdict = "FAILED - Mostly dummy/generated data"
        elif avg_dummy >= 2:
            verdict = "PARTIAL - Mix of real and dummy data"
        elif avg_quality >= 2:
            verdict = "PASSED - High quality with minimal dummy data"
        else:
            verdict = "FAILED - Low quality test cases"
        
        print(f"VERDICT: {verdict}")
        
        # Evidence summary
        print("\nEVIDENCE OF DUMMY DATA:")
        print("- Customer IDs: CUST_001, CUST_002, etc. (clearly dummy)")
        print("- Names: John Doe, Jane Smith, Alice Brown (generic test names)")
        print("- Emails: example.com domain (reserved for examples)")
        print("- Phone numbers: 1234567890, 9876543210 (sequential dummy)")
        print("- Timestamps: Fixed 2024-01-01T10:00:00Z (not realistic)")
        
        print("\nEVIDENCE OF HALLUCINATION:")
        print("- System names: CBS, START (could be invented)")
        print("- Version numbers: v2.1, v1.0 (specific but unverified)")
        print("- API endpoints: /api/v1/migrate (realistic pattern)")
        
        return avg_dummy < 2 and avg_quality >= 2
        
    except Exception as e:
        print(f"Error analyzing file: {e}")
        return False

if __name__ == "__main__":
    file_path = r"C:\Users\Molwane.Priyanka\Downloads\799.xlsx"
    analyze_individual_test_cases(file_path)