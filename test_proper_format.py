#!/usr/bin/env python3
"""
Test the proper Excel formatting from raw ML output
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.TestCaseGeneration.test_case.output_formatter import format_ml_output_to_excel

def test_proper_formatting():
    """Test formatting with raw ML output like you're getting"""
    
    # Sample raw ML output (like your 568.xlsx)
    raw_ml_output = {
        "output_response": {
            "test_case_generation": [
                {
                    "User Story": "Technical Design",
                    "User Story Id": 0,
                    "description": """**Test Case [1.1]: Validate Account Information API Response**
**Test Case ID:** TC101_AccountInfoAPIResponse  
**Objective:** Verify that the Account Information API provides the correct account details as per Open Banking standards when queried by a third-party provider.  
**Preconditions:**  
- Third-party provider is onboarded and authenticated via OAuth.  
- API gateway is operational and integrated with backend systems.  
- Test account data is available in the backend system.  

**Test Steps:**  
1. Send an API request to the Account Information endpoint with valid authentication headers and the required parameters (e.g., account ID).  
2. Verify that the request adheres to the Open Banking Accounts v3.1 specification.  

**Expected Results:**  
- The API responds with JSON-formatted account details (e.g., account number, balance, currency) matching the backend data.  
- Response adheres to the data dictionary of Accounts v3.1.  

---

**Test Case [1.2]: Validate Transaction Information API Response**
**Test Case ID:** TC102_TransactionInfoAPIResponse  
**Objective:** Ensure the Transaction Information API provides accurate transaction data for a given account as per Open Banking standards.  
**Preconditions:**  
- Third-party provider is onboarded and authenticated via OAuth.  
- API gateway is operational and integrated with backend systems.  
- Transaction data exists for the test account in the backend.  

**Test Steps:**  
1. Send an API request to the Transaction Information endpoint with valid authentication headers and required parameters (e.g., account ID, date range).  
2. Verify that the request complies with the Open Banking Transactions v3.1 specification.  

**Expected Results:**  
- The API responds with JSON-formatted transaction data (e.g., transaction ID, amount, merchant details) for the specified account and date range.  
- Response adheres to the data dictionary of Transactions v3.1.""",
                    "processing_mode": "light",
                    "status": "success",
                    "subject": "Generated Test Cases"
                }
            ],
            "version_type": "hld"
        }
    }
    
    print("Testing Proper Excel Formatting")
    print("=" * 50)
    
    # Format the raw output
    formatted_df = format_ml_output_to_excel(raw_ml_output)
    
    print(f"Formatted {len(formatted_df)} test cases")
    print(f"\nColumns: {list(formatted_df.columns)}")
    
    print(f"\nFormatted Test Cases:")
    for i, row in formatted_df.iterrows():
        print(f"\n--- Test Case {i+1} ---")
        print(f"Business Requirement: {row['Business/User Requirement']}")
        print(f"Test Suite: {row['Test Case Suite']}")
        print(f"Test Case: {row['Test Case']}")
        print(f"Objective: {row['Objective'][:100]}...")
        print(f"Steps: {row['Steps'][:100]}...")
    
    # Export to Excel
    output_file = "formatted_output.xlsx"
    formatted_df.to_excel(output_file, index=False)
    print(f"\nExcel file created: {output_file}")
    
    return formatted_df

if __name__ == "__main__":
    result = test_proper_formatting()
    print(f"\nSuccess! Converted raw ML output to proper Excel format with {len(result)} rows.")