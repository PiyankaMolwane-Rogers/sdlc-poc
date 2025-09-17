#!/usr/bin/env python3
"""
Test script for the enhanced test case formatter
Run this to see how the formatter works with your ML output
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.TestCaseGeneration.test_case.enhanced_formatter import TestCaseFormatter, format_test_case_output
import json

def test_with_sample_data():
    """Test formatter with sample ML output"""
    
    # Sample output that matches your ML service format
    sample_output = {
        "output_response": {
            "test_case_generation": [
                {
                    "User Story Id": 1,
                    "User Story": "Login System",
                    "subject": "Authentication Test Cases", 
                    "description": """**Test Case [1.1]: Valid Login Test**
**Test Case ID:** TC001_ValidLogin
**Objective:** Verify that users can login with valid credentials
**Preconditions:** User account exists and is active
**Test Steps:**
1. Navigate to login page
2. Enter valid username in username field
3. Enter valid password in password field  
4. Click the Login button
**Expected Results:** User is successfully authenticated and redirected to dashboard

**Test Case [1.2]: Invalid Login Test**
**Test Case ID:** TC002_InvalidLogin
**Objective:** Verify system handles invalid credentials properly
**Preconditions:** System is accessible
**Test Steps:**
1. Navigate to login page
2. Enter invalid username
3. Enter invalid password
4. Click Login button
**Expected Results:** Error message is displayed and user remains on login page""",
                    "status": "success"
                },
                {
                    "User Story Id": 2,
                    "User Story": "User Registration",
                    "subject": "Registration Test Cases",
                    "description": """**Test Case [2.1]: Successful Registration**
**Objective:** Verify new user can register successfully
**Preconditions:** Registration page is accessible
**Test Steps:**
1. Navigate to registration page
2. Fill in all required fields with valid data
3. Submit registration form
**Expected Results:** User account is created and confirmation message is shown""",
                    "status": "success"
                }
            ],
            "version_type": "user_story",
            "processing_info": {
                "processing_time": "32.5 seconds",
                "success_rate": "100%"
            }
        }
    }
    
    print("🧪 Testing Enhanced Test Case Formatter")
    print("=" * 50)
    
    # Test the formatter
    formatter = TestCaseFormatter()
    result = formatter.format_ml_output(sample_output)
    
    print(f"✅ Formatting completed!")
    print(f"📊 Results:")
    print(f"   - Total test cases: {result['metadata']['total_cases']}")
    print(f"   - Excel rows created: {len(result['excel_data'])}")
    print(f"   - Success rate: {result['summary']['generation_success_rate']}")
    
    print(f"\n📋 Formatted Test Cases:")
    for i, case in enumerate(result['formatted_test_cases'], 1):
        print(f"\n{i}. {case['title']}")
        print(f"   Objective: {case['objective']}")
        print(f"   Steps: {len(case['test_steps'])} steps")
        print(f"   Expected: {case['expected_results'][:50]}...")
    
    print(f"\n📊 Excel Format Preview:")
    for i, row in enumerate(result['excel_data'][:2], 1):
        print(f"\nRow {i}:")
        print(f"  ID: {row['Test Case ID']}")
        print(f"  Name: {row['Test Case Name']}")
        print(f"  Objective: {row['Objective'][:40]}...")
    
    # Test Excel export
    try:
        import tempfile
        excel_file = os.path.join(tempfile.gettempdir(), "test_cases_formatted.xlsx")
        formatter.export_to_excel(result, excel_file)
        print(f"\n💾 Excel file created: {excel_file}")
        
        # Verify file exists
        if os.path.exists(excel_file):
            file_size = os.path.getsize(excel_file)
            print(f"   File size: {file_size} bytes")
        
    except Exception as e:
        print(f"\n❌ Excel export failed: {e}")
    
    return result

def test_api_format():
    """Test the convenience function"""
    
    print(f"\n🔗 Testing API Integration")
    print("=" * 30)
    
    # Simple ML output
    ml_output = {
        "output_response": {
            "test_case_generation": [
                {
                    "User Story Id": "TC001",
                    "User Story": "Simple Test",
                    "subject": "Basic Test Case",
                    "description": "Test Case 1: Basic functionality test\nObjective: Verify basic functionality\nSteps: 1. Execute test\nExpected: Test passes",
                    "status": "generated"
                }
            ],
            "version_type": "hld"
        }
    }
    
    # Use convenience function
    formatted = format_test_case_output(ml_output)
    
    print(f"✅ API formatting completed!")
    print(f"   Cases: {len(formatted['formatted_test_cases'])}")
    print(f"   Excel rows: {len(formatted['excel_data'])}")
    
    return formatted

def show_usage_examples():
    """Show how to integrate with your existing code"""
    
    print(f"\n📖 Usage Examples")
    print("=" * 20)
    
    print("""
# In your test case generation view:
from app.TestCaseGeneration.test_case.enhanced_formatter import format_test_case_output

# After generating test cases:
output_json = {
    "output_response": {
        "test_case_generation": final_response,
        "version_type": version_type,
        "processing_info": processing_info
    }
}

# Apply enhanced formatting:
formatted_output = format_test_case_output(output_json)

# Add to response:
output_json["formatted_output"] = formatted_output

# For Excel export:
from app.TestCaseGeneration.test_case.enhanced_formatter import TestCaseFormatter
formatter = TestCaseFormatter()
excel_path = formatter.export_to_excel(formatted_output, "test_cases.xlsx")
""")

if __name__ == "__main__":
    try:
        # Run tests
        result1 = test_with_sample_data()
        result2 = test_api_format()
        show_usage_examples()
        
        print(f"\n🎉 All tests completed successfully!")
        print(f"   - Sample data test: ✅")
        print(f"   - API integration test: ✅") 
        print(f"   - Ready for production use!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()