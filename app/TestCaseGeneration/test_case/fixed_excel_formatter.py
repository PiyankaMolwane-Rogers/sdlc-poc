"""
FIXED Excel Formatter - 13-Field Structure in Correct Order
"""

import pandas as pd
import os
import tempfile
from datetime import datetime
from typing import List, Dict, Any

def format_for_excel_output(test_cases: List[Dict[str, Any]]) -> str:
    """Format test cases into Excel with correct 13-field structure"""
    print(f"\n📊 [FIXED_EXCEL_FORMATTER] format_for_excel_output() called")
    print(f"   Input test cases: {len(test_cases)}")
    
    # Define the EXACT 13-field order for SIT (includes Integration_Flow)
    FIELD_ORDER = [
        'Test_ID',
        'Title', 
        'Category',
        'Impacted_Systems',
        'Integration_Flow',  # SIT-specific field
        'Flow',
        'Priority',
        'Preconditions',
        'Test_Data',  # Changed from Test_data for consistency
        'Steps',
        'Expected_Result',
        'Negative',
        'Automation_Candidate',
        'Traceability'
    ]
    
    excel_rows = []
    
    for i, test_case in enumerate(test_cases):
        print(f"   Processing test case {i+1}: {test_case.get('Title', 'No Title')[:50]}...")
        
        # Create row with exact field order
        row = {}
        for field in FIELD_ORDER:
            # Handle field name variations
            if field == 'Test_Data':
                value = test_case.get('Test_Data', test_case.get('Test_data', ''))
            elif field == 'Integration_Flow':
                # For SIT, use Integration_Flow; for others, use Flow as fallback
                value = test_case.get('Integration_Flow', '')
                if not value:
                    # If Integration_Flow is empty, try to extract from Flow field
                    flow_value = test_case.get('Flow', '')
                    if flow_value and '→' in flow_value:
                        value = flow_value  # Use Flow as Integration_Flow if it contains arrow
            else:
                value = test_case.get(field, '')
            
            # Format Steps field with proper line breaks
            if field == 'Steps' and value:
                # Ensure proper numbering and line breaks
                if isinstance(value, str):
                    # Split by numbers and rejoin with proper formatting
                    import re
                    steps = re.split(r'(\d+\.)', value)
                    formatted_steps = []
                    current_step = ""
                    
                    for part in steps:
                        if re.match(r'\d+\.', part):
                            if current_step:
                                formatted_steps.append(current_step.strip())
                            current_step = part
                        else:
                            current_step += part
                    
                    if current_step:
                        formatted_steps.append(current_step.strip())
                    
                    # Join with proper line breaks
                    value = '\n'.join(formatted_steps)
                    print(f"     Formatted Steps: {len(formatted_steps)} steps")
            
            row[field] = value
        
        excel_rows.append(row)
    
    # Create DataFrame with FORCED column order
    # Create empty DataFrame with correct column order first
    df = pd.DataFrame(columns=FIELD_ORDER)
    # Then append rows to maintain column order
    for row in excel_rows:
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    
    # Generate Excel file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    excel_filename = f"formatted_test_cases_{timestamp}.xlsx"
    excel_path = os.path.join(tempfile.gettempdir(), excel_filename)
    
    print(f"   Creating Excel file: {excel_path}")
    
    # Write to Excel with formatting
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Test Cases', index=False)
        
        # Get the workbook and worksheet
        workbook = writer.book
        worksheet = writer.sheets['Test Cases']
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            
            # Set reasonable column width (max 50 characters)
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Enable text wrapping for Steps and Expected_Result columns
        from openpyxl.styles import Alignment
        wrap_alignment = Alignment(wrap_text=True, vertical='top')
        
        for row in worksheet.iter_rows(min_row=2):  # Skip header
            for cell in row:
                if cell.column_letter in ['I', 'J']:  # Steps and Expected_Result columns
                    cell.alignment = wrap_alignment
    
    print(f"   ✅ Excel file created successfully: {excel_filename}")
    print(f"   📊 Total rows: {len(df)}")
    print(f"   📋 Columns: {list(df.columns)}")
    
    return excel_path

def extract_all_test_cases_from_response(response_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract all test cases from various response formats"""
    print(f"\n🔍 [FIXED_EXCEL_FORMATTER] extract_all_test_cases_from_response() called")
    
    all_test_cases = []
    
    # Get test case generation data
    test_case_gen = response_data.get('output_response', {}).get('test_case_generation', [])
    print(f"   Found {len(test_case_gen)} test case generation items")
    
    for item in test_case_gen:
        # Check if item has parsed_test_cases (structured format)
        if 'parsed_test_cases' in item and item['parsed_test_cases']:
            print(f"   Found {len(item['parsed_test_cases'])} parsed test cases in item")
            all_test_cases.extend(item['parsed_test_cases'])
        else:
            # Fallback: create a basic test case from the item
            print(f"   Creating fallback test case from item: {item.get('subject', 'No Subject')}")
            fallback_case = {
                'Test_ID': f"TC_{len(all_test_cases) + 1:03d}",
                'Title': item.get('subject', 'Generated Test Case'),
                'Category': 'Functional',
                'Impacted_Systems': 'System Under Test',
                'Integration_Flow': '',  # SIT-specific field
                'Flow': 'Test Flow',
                'Priority': 'High',
                'Preconditions': 'System is ready for testing',
                'Test_Data': 'Test data as required',
                'Steps': item.get('description', 'Execute test steps'),
                'Expected_Result': 'Test should pass successfully',
                'Negative': 'No',
                'Automation_Candidate': 'Yes',
                'Traceability': item.get('User Story', 'Generated')
            }
            all_test_cases.append(fallback_case)
    
    print(f"   ✅ Total extracted test cases: {len(all_test_cases)}")
    return all_test_cases