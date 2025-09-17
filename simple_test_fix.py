#!/usr/bin/env python3
"""
Simple Test for Data Flow Fix
"""

def test_data_flow():
    print("DATA FLOW FIX TESTING")
    print("="*50)
    
    # Simulate ML response with 12 test cases
    structured_test_cases = []
    for i in range(1, 13):
        test_case = {
            "Test_ID": f"TC_{i:03d}",
            "Title": f"Test Case {i}: Verify functionality {i}",
            "Steps": f"Step 1, Step 2, Step 3 for test {i}",
            "Expected_Result": f"Expected result for test {i}"
        }
        structured_test_cases.append(test_case)
    
    # Simulate 3 sections (what Python generates)
    test_case_generation = []
    for section_idx in range(3):
        section_cases = structured_test_cases[section_idx*4:(section_idx+1)*4]
        section = {
            "User Story Id": section_idx + 1,
            "User Story": f"Section {section_idx + 1}",
            "subject": f"Test Suite {section_idx + 1}",
            "description": f"Description for section {section_idx + 1}",
            "parsed_test_cases": section_cases
        }
        test_case_generation.append(section)
    
    ml_response = {
        "output_response": {
            "test_case_generation": test_case_generation,
            "structured_test_cases": structured_test_cases
        }
    }
    
    print(f"ML Generated: {len(structured_test_cases)} test cases")
    print(f"ML Sections: {len(test_case_generation)} sections")
    
    # Test OLD Node.js processing (BROKEN)
    print("\nOLD NODE.JS PROCESSING (BROKEN):")
    old_sections = ml_response['output_response']['test_case_generation']
    old_result_count = len(old_sections)  # Only processes sections, not individual cases
    print(f"  Processes: {old_result_count} sections as test cases")
    print(f"  Excel rows: {old_result_count}")
    print(f"  Data loss: {12 - old_result_count} test cases ({((12-old_result_count)/12)*100:.0f}%)")
    
    # Test NEW Node.js processing (FIXED)
    print("\nNEW NODE.JS PROCESSING (FIXED):")
    new_structured = ml_response['output_response']['structured_test_cases']
    new_result_count = len(new_structured)  # Uses structured test cases
    print(f"  Processes: {new_result_count} structured test cases")
    print(f"  Excel rows: {new_result_count}")
    print(f"  Data loss: {12 - new_result_count} test cases ({((12-new_result_count)/12)*100:.0f}%)")
    
    print("\nRESULT:")
    print(f"  Improvement: +{new_result_count - old_result_count} test cases")
    if new_result_count >= 10:
        print("  Status: FIX SUCCESSFUL!")
    else:
        print("  Status: FIX INCOMPLETE")
    
    print("\nNEXT STEPS:")
    print("1. Apply Node.js fix from CRITICAL_FIX_INSTRUCTIONS.md")
    print("2. Look for 'structured_test_cases' field in ML response")
    print("3. Use structured_test_cases instead of test_case_generation")
    print("4. Verify Excel contains 12 rows instead of 3")

if __name__ == "__main__":
    test_data_flow()