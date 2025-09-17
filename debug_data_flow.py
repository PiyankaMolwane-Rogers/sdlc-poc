"""
Debug Data Flow: Python → Node.js → Excel
Track where the 9 test cases are being lost
"""

import json
import os
from datetime import datetime

def debug_python_output(output_json):
    """Debug what Python is sending to Node.js"""
    
    print("\n" + "="*80)
    print("🔍 DEBUGGING PYTHON → NODE.JS DATA FLOW")
    print("="*80)
    
    # Save complete output for analysis
    debug_file = f"debug_python_output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    try:
        with open(debug_file, 'w', encoding='utf-8') as f:
            json.dump(output_json, f, indent=2, ensure_ascii=False)
        print(f"✅ Complete output saved to: {debug_file}")
    except Exception as e:
        print(f"❌ Error saving debug file: {e}")
    
    # Analyze output structure
    print(f"\n📊 PYTHON OUTPUT ANALYSIS:")
    
    if 'output_response' in output_json:
        output_response = output_json['output_response']
        
        # Check test_case_generation (original format)
        if 'test_case_generation' in output_response:
            original_cases = output_response['test_case_generation']
            print(f"   Original format cases: {len(original_cases)}")
            
            for i, case in enumerate(original_cases):
                print(f"     Case {i+1}: {case.get('User Story', 'No title')}")
                if 'parsed_test_cases' in case:
                    parsed_count = len(case['parsed_test_cases'])
                    print(f"       Parsed sub-cases: {parsed_count}")
        
        # Check structured_test_cases (new format)
        if 'structured_test_cases' in output_response:
            structured_cases = output_response['structured_test_cases']
            print(f"   Structured format cases: {len(structured_cases)}")
            
            for i, case in enumerate(structured_cases[:3]):  # Show first 3
                test_id = case.get('Test_ID', 'No ID')
                title = case.get('Title', 'No title')
                print(f"     Case {i+1}: {test_id} - {title[:50]}...")
        
        # Check version type
        version_type = output_response.get('version_type', 'unknown')
        print(f"   Version type: {version_type}")
        
        # Check processing info
        if 'processing_info' in output_response:
            proc_info = output_response['processing_info']
            print(f"   Processing time: {proc_info.get('processed_in_seconds', 'unknown')}s")
            print(f"   Structured cases count: {proc_info.get('structured_cases_count', 'unknown')}")
    
    print(f"\n🎯 RECOMMENDATION:")
    
    # Determine which format Node.js should use
    if 'output_response' in output_json and 'structured_test_cases' in output_json['output_response']:
        structured_cases = output_json['output_response']['structured_test_cases']
        if len(structured_cases) >= 10:  # Should have 12, but at least 10
            print(f"✅ Use 'structured_test_cases' - contains {len(structured_cases)} cases")
            return 'structured_test_cases', structured_cases
        else:
            print(f"⚠️ 'structured_test_cases' only has {len(structured_cases)} cases")
    
    # Fallback to original format
    if 'output_response' in output_json and 'test_case_generation' in output_json['output_response']:
        original_cases = output_json['output_response']['test_case_generation']
        total_parsed = 0
        for case in original_cases:
            if 'parsed_test_cases' in case:
                total_parsed += len(case['parsed_test_cases'])
        
        if total_parsed >= 10:
            print(f"✅ Use 'test_case_generation' with parsed_test_cases - contains {total_parsed} total cases")
            return 'test_case_generation', original_cases
        else:
            print(f"⚠️ 'test_case_generation' only has {total_parsed} parsed cases")
    
    print(f"❌ No suitable data format found with sufficient test cases")
    return None, None

def extract_all_test_cases_from_output(output_json):
    """Extract ALL test cases from Python output in correct format for Node.js"""
    
    print(f"\n🔧 EXTRACTING ALL TEST CASES FOR NODE.JS")
    
    all_cases = []
    
    # Method 1: Use structured_test_cases if available
    if 'output_response' in output_json and 'structured_test_cases' in output_json['output_response']:
        structured_cases = output_json['output_response']['structured_test_cases']
        print(f"   Found {len(structured_cases)} structured test cases")
        all_cases.extend(structured_cases)
    
    # Method 2: Extract from test_case_generation with parsed_test_cases
    if 'output_response' in output_json and 'test_case_generation' in output_json['output_response']:
        original_cases = output_json['output_response']['test_case_generation']
        print(f"   Processing {len(original_cases)} original response sections")
        
        for i, case in enumerate(original_cases):
            if 'parsed_test_cases' in case:
                parsed_cases = case['parsed_test_cases']
                print(f"     Section {i+1}: {len(parsed_cases)} parsed cases")
                all_cases.extend(parsed_cases)
            else:
                print(f"     Section {i+1}: No parsed_test_cases found")
    
    # Remove duplicates based on Test_ID
    unique_cases = []
    seen_ids = set()
    
    for case in all_cases:
        test_id = case.get('Test_ID', f'UNKNOWN_{len(unique_cases)}')
        if test_id not in seen_ids:
            seen_ids.add(test_id)
            unique_cases.append(case)
        else:
            print(f"   Duplicate Test_ID found: {test_id}")
    
    print(f"   Total unique test cases: {len(unique_cases)}")
    
    # Validate each test case has required fields
    valid_cases = []
    required_fields = ['Test_ID', 'Title', 'Steps', 'Expected_Result']
    
    for i, case in enumerate(unique_cases):
        missing_fields = [field for field in required_fields if not case.get(field, '').strip()]
        if not missing_fields:
            valid_cases.append(case)
        else:
            print(f"   Case {i+1} missing fields: {missing_fields}")
    
    print(f"   Valid test cases for Node.js: {len(valid_cases)}")
    
    return valid_cases

def create_nodejs_payload(test_cases):
    """Create the exact payload Node.js expects"""
    
    print(f"\n📦 CREATING NODE.JS PAYLOAD")
    
    # Create payload in the format Node.js expects
    nodejs_payload = {
        "test_cases": test_cases,
        "metadata": {
            "total_count": len(test_cases),
            "generated_at": datetime.now().isoformat(),
            "format_version": "1.0"
        }
    }
    
    # Save payload for debugging
    payload_file = f"nodejs_payload_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    try:
        with open(payload_file, 'w', encoding='utf-8') as f:
            json.dump(nodejs_payload, f, indent=2, ensure_ascii=False)
        print(f"✅ Node.js payload saved to: {payload_file}")
    except Exception as e:
        print(f"❌ Error saving payload: {e}")
    
    print(f"   Payload contains {len(test_cases)} test cases")
    print(f"   Sample Test_IDs: {[case.get('Test_ID', 'No ID') for case in test_cases[:3]]}")
    
    return nodejs_payload

if __name__ == "__main__":
    print("Debug script ready. Import and use with your output_json:")
    print("1. debug_python_output(output_json)")
    print("2. test_cases = extract_all_test_cases_from_output(output_json)")
    print("3. payload = create_nodejs_payload(test_cases)")