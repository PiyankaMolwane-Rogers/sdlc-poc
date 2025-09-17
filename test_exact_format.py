#!/usr/bin/env python3
"""
Test the exact Excel format matching your file structure
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.TestCaseGeneration.test_case.enhanced_formatter import TestCaseFormatter

def test_exact_format():
    """Test formatter with exact Excel column structure"""
    
    # Sample ML output
    sample_output = {
        "output_response": {
            "test_case_generation": [
                {
                    "User Story Id": 1,
                    "User Story": "Eliminate friction for customers who receive a credit or discount",
                    "subject": "Offer Discounts and Process Discounts",
                    "description": """**Test Case [1.1]: Verify Process Discount Application**
**Test Case ID:** TC001_ProcessDiscount
**Objective:** Ensure that Process Discounts are applied to all Recurring Charges without eligibility restrictions
**Preconditions:** Process Discount is defined in the system and Recurring Charges exist in the account
**Test Steps:**
1. Navigate to the customer account with Recurring Charges
2. Apply the Process Discount to the account
3. Verify that Process Discounts are applied to all Recurring Charges, including Price Plans and SOCs
**Expected Results:** Process Discount is applied to all Recurring Charges without system-enforced eligibility""",
                    "status": "success"
                }
            ],
            "version_type": "hld"
        }
    }
    
    print("Testing Exact Excel Format")
    print("=" * 50)
    
    # Format using enhanced formatter
    formatter = TestCaseFormatter()
    result = formatter.format_ml_output(sample_output)
    
    print("Excel Columns (Your Format):")
    excel_data = result['excel_data'][0]  # First row
    
    for i, (column, value) in enumerate(excel_data.items(), 1):
        print(f"{i}. {column}: {value}")
    
    print(f"\nFormatted Excel Row:")
    print("-" * 30)
    for column, value in excel_data.items():
        print(f"{column}: {value[:100]}..." if len(str(value)) > 100 else f"{column}: {value}")
    
    return result

if __name__ == "__main__":
    result = test_exact_format()
    print(f"\nSuccess! Formatted {len(result['excel_data'])} rows with your exact Excel structure.")