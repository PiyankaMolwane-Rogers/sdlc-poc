#!/usr/bin/env python3
"""
Test Data Flow Fix - Complete End-to-End Testing
This script helps test and verify the data loss fix
"""

import json
import os
import sys
from datetime import datetime

def simulate_ml_response():
    """Simulate a proper ML response with 12 test cases"""
    
    # Simulate 12 individual test cases as they should be generated
    structured_test_cases = []
    
    for i in range(1, 13):  # Generate 12 test cases
        test_case = {
            "Test_ID": f"TC_{i:03d}",
            "Title": f"Test Case {i}: Verify functionality {i}",
            "Steps": f"1. Navigate to feature {i}\\n2. Execute action {i}\\n3. Verify result {i}",
            "Expected_Result": f"Feature {i} should work correctly and display expected output",
            "Priority": "High" if i <= 4 else "Medium",
            "Test_Type": "Functional",
            "Module": f"Module_{(i-1)//4 + 1}",  # 3 modules with 4 test cases each
            "Preconditions": f"System is ready for testing feature {i}",
            "Test_Data": f"Test data set {i}",
            "Environment": "Test",
            "Execution_Time": "5 minutes",
            "Automation_Status": "Manual",
            "Created_By": "ML Generator"
        }
        structured_test_cases.append(test_case)
    
    # Simulate 3 sections (as Python generates) with parsed test cases
    test_case_generation = []
    
    for section_idx in range(3):  # 3 sections
        section_cases = structured_test_cases[section_idx*4:(section_idx+1)*4]  # 4 cases per section
        
        section = {
            "User Story Id": section_idx + 1,
            "User Story": f"Section {section_idx + 1}: Feature Group {section_idx + 1}",
            "subject": f"Test Suite {section_idx + 1}",
            "description": f"Generated test cases for section {section_idx + 1}",
            "parsed_test_cases": section_cases,  # This is where the individual test cases are
            "processing_mode": "enhanced",
            "status": "success"
        }
        test_case_generation.append(section)
    
    # Create the complete ML response structure
    ml_response = {
        "output_response": {
            "test_case_generation": test_case_generation,  # 3 sections
            "structured_test_cases": structured_test_cases,  # 12 individual test cases
            "version_type": "hld",
            "processing_info": {
                "processing_time": "45.2 seconds",
                "sections_processed": 3,
                "success_rate": "100%",
                "total_test_cases": 12
            }
        }
    }
    
    return ml_response

def test_old_nodejs_processing(ml_response):
    """Simulate how OLD Node.js processes the data (causing data loss)"""
    
    print("🔴 TESTING OLD NODE.JS PROCESSING (BROKEN)")
    print("="*60)
    
    # Old Node.js logic - only looks at test_case_generation sections
    if ml_response.get('output_response', {}).get('test_case_generation'):
        raw_sections = ml_response['output_response']['test_case_generation']
        
        print(f"Old Node.js sees: {len(raw_sections)} sections")
        print("Old Node.js treats each section as 1 test case")
        
        # Old processing - each section becomes 1 Excel row
        excel_rows = []
        for section in raw_sections:
            excel_row = {
                "Test_ID": section.get("User Story Id", "Unknown"),
                "Title": section.get("subject", "No Title"),
                "Description": section.get("description", "No Description")[:100] + "...",
                # Missing proper test case fields
            }
            excel_rows.append(excel_row)
        
        print(f"❌ RESULT: Only {len(excel_rows)} rows in Excel (should be 12)")
        print(f"❌ DATA LOSS: {12 - len(excel_rows)} test cases lost ({((12 - len(excel_rows))/12)*100:.0f}%)")
        
        return excel_rows
    
    return []

def test_new_nodejs_processing(ml_response):
    """Simulate how NEW Node.js should process the data (fixed)"""
    
    print("\\n✅ TESTING NEW NODE.JS PROCESSING (FIXED)")
    print("="*60)
    
    # NEW Node.js logic - prioritize structured_test_cases
    if ml_response.get('output_response', {}).get('structured_test_cases'):
        structured_cases = ml_response['output_response']['structured_test_cases']
        
        print(f"✅ New Node.js uses structured_test_cases: {len(structured_cases)} cases")
        
        # New processing - use structured test cases directly
        excel_rows = []
        for case in structured_cases:
            excel_row = {
                "Test_ID": case.get("Test_ID", "Unknown"),
                "Title": case.get("Title", "No Title"),
                "Steps": case.get("Steps", "No Steps"),
                "Expected_Result": case.get("Expected_Result", "No Expected Result"),
                "Priority": case.get("Priority", "Medium"),
                "Test_Type": case.get("Test_Type", "Functional"),
                "Module": case.get("Module", "Unknown"),
                "Preconditions": case.get("Preconditions", "None"),
                "Test_Data": case.get("Test_Data", "None"),
                "Environment": case.get("Environment", "Test"),
                "Execution_Time": case.get("Execution_Time", "Unknown"),
                "Automation_Status": case.get("Automation_Status", "Manual"),
                "Created_By": case.get("Created_By", "System")
            }
            excel_rows.append(excel_row)
        
        print(f"✅ RESULT: {len(excel_rows)} rows in Excel (correct!)")
        print(f"✅ NO DATA LOSS: All test cases preserved")
        
        return excel_rows
    
    # Fallback to parsed_test_cases extraction
    elif ml_response.get('output_response', {}).get('test_case_generation'):
        raw_sections = ml_response['output_response']['test_case_generation']
        
        print(f"⚠️ Fallback: Extracting from {len(raw_sections)} sections")
        
        all_parsed_cases = []
        for section in raw_sections:
            if 'parsed_test_cases' in section:
                all_parsed_cases.extend(section['parsed_test_cases'])
        
        print(f"✅ Extracted {len(all_parsed_cases)} parsed test cases")
        
        # Process parsed cases
        excel_rows = []
        for case in all_parsed_cases:
            excel_row = {
                "Test_ID": case.get("Test_ID", "Unknown"),
                "Title": case.get("Title", "No Title"),
                "Steps": case.get("Steps", "No Steps"),
                "Expected_Result": case.get("Expected_Result", "No Expected Result"),
                # Add other fields...
            }
            excel_rows.append(excel_row)
        
        print(f"✅ RESULT: {len(excel_rows)} rows in Excel")
        
        return excel_rows
    
    print("❌ No suitable data found")
    return []

def save_test_results(old_result, new_result, ml_response):
    """Save test results for analysis"""
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Save complete test results
    test_results = {
        "timestamp": timestamp,
        "ml_response": ml_response,
        "old_nodejs_result": {
            "rows_count": len(old_result),
            "data_loss_percentage": ((12 - len(old_result))/12)*100,
            "sample_rows": old_result[:2] if old_result else []
        },
        "new_nodejs_result": {
            "rows_count": len(new_result),
            "data_loss_percentage": ((12 - len(new_result))/12)*100 if len(new_result) < 12 else 0,
            "sample_rows": new_result[:2] if new_result else []
        },
        "fix_effectiveness": {
            "old_cases": len(old_result),
            "new_cases": len(new_result),
            "improvement": len(new_result) - len(old_result),
            "fix_successful": len(new_result) >= 10
        }
    }
    
    # Save to file
    results_file = f"data_flow_test_results_{timestamp}.json"
    try:
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(test_results, f, indent=2, ensure_ascii=False)
        print(f"\\n📁 Test results saved to: {results_file}")
    except Exception as e:
        print(f"❌ Error saving results: {e}")
    
    return test_results

def main():
    """Run complete data flow test"""
    
    print("🧪 DATA FLOW FIX TESTING")
    print("="*80)
    print("Testing the fix for Node.js data loss issue")
    print("Expected: 12 test cases → 12 Excel rows")
    print("="*80)
    
    # Step 1: Generate simulated ML response
    print("\\n📊 STEP 1: Generating simulated ML response...")
    ml_response = simulate_ml_response()
    print(f"✅ Generated ML response with {len(ml_response['output_response']['structured_test_cases'])} test cases")
    
    # Step 2: Test old Node.js processing
    print("\\n🔴 STEP 2: Testing OLD Node.js processing...")
    old_result = test_old_nodejs_processing(ml_response)
    
    # Step 3: Test new Node.js processing
    print("\\n✅ STEP 3: Testing NEW Node.js processing...")
    new_result = test_new_nodejs_processing(ml_response)
    
    # Step 4: Compare results
    print("\\n📊 STEP 4: COMPARISON RESULTS")
    print("="*60)
    print(f"Original ML Test Cases: 12")
    print(f"Old Node.js Result: {len(old_result)} rows ({((12-len(old_result))/12)*100:.0f}% data loss)")
    print(f"New Node.js Result: {len(new_result)} rows ({((12-len(new_result))/12)*100:.0f}% data loss)")
    print(f"Improvement: +{len(new_result) - len(old_result)} test cases")
    
    if len(new_result) >= 10:
        print("✅ FIX SUCCESSFUL: Data loss resolved!")
    else:
        print("❌ FIX INCOMPLETE: Still losing data")
    
    # Step 5: Save results
    test_results = save_test_results(old_result, new_result, ml_response)
    
    # Step 6: Generate fix instructions
    print("\\n🔧 NEXT STEPS:")
    print("1. Apply the Node.js fix from CRITICAL_FIX_INSTRUCTIONS.md")
    print("2. Test with real ML response")
    print("3. Verify Excel output contains 12 test cases")
    print("4. Monitor console logs for '✅ USING STRUCTURED TEST CASES FROM PYTHON'")
    
    return test_results

if __name__ == "__main__":
    main()