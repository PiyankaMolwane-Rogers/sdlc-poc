#!/usr/bin/env python3
"""
Verify Python ML Output - Ensure 12 test cases are being generated
Run this script to verify Python is generating the correct data structure
"""

import json
import os
from datetime import datetime

def verify_python_ml_output():
    """Verify that Python ML is generating all 12 test cases correctly"""
    
    print("🔍 VERIFYING PYTHON ML OUTPUT STRUCTURE")
    print("="*60)
    
    # This function should be called from your test_case_generation_view
    # Add this at the end of test_case_generation_view before returning output_json:
    
    verification_code = '''
    # ADD THIS CODE AT THE END OF test_case_generation_view() BEFORE RETURN
    
    # Verify output structure
    print("\\n🔍 VERIFYING OUTPUT STRUCTURE FOR NODE.JS")
    print("="*60)
    
    # Check structured_test_cases
    if 'output_response' in output_json and 'structured_test_cases' in output_json['output_response']:
        structured_cases = output_json['output_response']['structured_test_cases']
        print(f"✅ structured_test_cases: {len(structured_cases)} cases")
        
        # Show sample case structure
        if structured_cases:
            sample_case = structured_cases[0]
            print(f"   Sample case fields: {list(sample_case.keys())}")
            print(f"   Sample Test_ID: {sample_case.get('Test_ID', 'Missing')}")
            print(f"   Sample Title: {sample_case.get('Title', 'Missing')[:50]}...")
    else:
        print("❌ structured_test_cases: NOT FOUND")
    
    # Check test_case_generation with parsed_test_cases
    if 'output_response' in output_json and 'test_case_generation' in output_json['output_response']:
        raw_sections = output_json['output_response']['test_case_generation']
        print(f"✅ test_case_generation sections: {len(raw_sections)}")
        
        total_parsed = 0
        for i, section in enumerate(raw_sections):
            if 'parsed_test_cases' in section:
                parsed_count = len(section['parsed_test_cases'])
                total_parsed += parsed_count
                print(f"   Section {i+1}: {parsed_count} parsed cases")
            else:
                print(f"   Section {i+1}: NO parsed_test_cases")
        
        print(f"   Total parsed cases: {total_parsed}")
    else:
        print("❌ test_case_generation: NOT FOUND")
    
    # Recommendation for Node.js
    print(f"\\n🎯 NODE.JS PROCESSING RECOMMENDATION:")
    if 'output_response' in output_json and 'structured_test_cases' in output_json['output_response']:
        structured_count = len(output_json['output_response']['structured_test_cases'])
        if structured_count >= 10:
            print(f"✅ Use 'structured_test_cases' - contains {structured_count} cases")
        else:
            print(f"⚠️ 'structured_test_cases' only has {structured_count} cases")
    
    # Save debug output
    debug_file = f"python_output_debug_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    try:
        with open(debug_file, 'w', encoding='utf-8') as f:
            json.dump(output_json, f, indent=2, ensure_ascii=False)
        print(f"✅ Debug output saved to: {debug_file}")
    except Exception as e:
        print(f"❌ Error saving debug output: {e}")
    
    print("="*60)
    '''
    
    print("VERIFICATION CODE TO ADD TO PYTHON:")
    print(verification_code)
    
    return verification_code

def analyze_existing_output_file(file_path):
    """Analyze an existing Python output file"""
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            output_json = json.load(f)
        
        print(f"🔍 ANALYZING: {file_path}")
        print("="*60)
        
        # Check structured_test_cases
        if 'output_response' in output_json and 'structured_test_cases' in output_json['output_response']:
            structured_cases = output_json['output_response']['structured_test_cases']
            print(f"✅ structured_test_cases: {len(structured_cases)} cases")
            
            # Analyze field completeness
            if structured_cases:
                sample_case = structured_cases[0]
                required_fields = ['Test_ID', 'Title', 'Steps', 'Expected_Result']
                missing_fields = [field for field in required_fields if not sample_case.get(field, '').strip()]
                
                if not missing_fields:
                    print(f"✅ All required fields present")
                else:
                    print(f"⚠️ Missing fields: {missing_fields}")
                
                print(f"   Available fields: {list(sample_case.keys())}")
        else:
            print("❌ structured_test_cases: NOT FOUND")
        
        # Check raw sections
        if 'output_response' in output_json and 'test_case_generation' in output_json['output_response']:
            raw_sections = output_json['output_response']['test_case_generation']
            print(f"✅ test_case_generation sections: {len(raw_sections)}")
            
            total_parsed = 0
            for i, section in enumerate(raw_sections):
                if 'parsed_test_cases' in section:
                    parsed_count = len(section['parsed_test_cases'])
                    total_parsed += parsed_count
                    print(f"   Section {i+1}: {parsed_count} parsed cases")
        
        # Final recommendation
        print(f"\\n🎯 RECOMMENDATION:")
        structured_count = len(output_json.get('output_response', {}).get('structured_test_cases', []))
        if structured_count >= 10:
            print(f"✅ Node.js should use 'structured_test_cases' ({structured_count} cases)")
        else:
            print(f"⚠️ Need to investigate why only {structured_count} structured cases")
        
    except Exception as e:
        print(f"❌ Error analyzing file: {e}")

if __name__ == "__main__":
    print("PYTHON ML OUTPUT VERIFICATION TOOL")
    print("="*50)
    
    # Option 1: Get verification code to add to Python
    verify_python_ml_output()
    
    print("\\n" + "="*50)
    print("USAGE OPTIONS:")
    print("1. Add the verification code above to test_case_generation_view()")
    print("2. Or analyze existing output file:")
    print("   python verify_python_output.py <path_to_output_file.json>")
    
    # Option 2: Analyze existing file if provided
    import sys
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        print(f"\\nAnalyzing existing file: {file_path}")
        analyze_existing_output_file(file_path)