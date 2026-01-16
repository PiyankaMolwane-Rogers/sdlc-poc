"""
Enhanced Response Parser - Ensures Correct Data Mapping to 12-Field Structure
"""

import re
from typing import List, Dict, Any

def parse_detailed_response(llm_response: str) -> List[Dict[str, str]]:
    """Parse LLM response ensuring correct mapping to 12-field structure"""
    print(f"\n🔍 [ENHANCED_PARSER] parse_detailed_response() called")
    print(f"   Response length: {len(llm_response)} chars")
    
    if not llm_response or len(llm_response.strip()) < 10:
        print(f"   ❌ Response too short or empty, returning empty list")
        return []
    
    # Split response into individual test cases
    print(f"   Splitting response into test case blocks...")
    test_case_blocks = split_into_test_cases(llm_response)
    print(f"   Found {len(test_case_blocks)} test case blocks")
    
    parsed_cases = []
    for i, block in enumerate(test_case_blocks):
        print(f"   Parsing block {i+1}/{len(test_case_blocks)} ({len(block)} chars)...")
        parsed_case = parse_single_detailed_case(block)
        if parsed_case and validate_case_completeness(parsed_case):
            parsed_cases.append(parsed_case)
            print(f"   ✅ Block {i+1} parsed successfully")
        else:
            print(f"   ⚠️ Block {i+1} failed validation")
    
    print(f"   📊 Final result: {len(parsed_cases)} valid test cases parsed")
    return parsed_cases

def split_into_test_cases(response: str) -> List[str]:
    """Split response into individual test case blocks"""
    print(f"\n🔪 [PARSER] split_into_test_cases() called")
    print(f"   Response length: {len(response)} chars")
    
    # Multiple patterns to catch different formats
    patterns = [
        r'(?=\*\*Test Case \[\d+\.\d+\]\:\*\*)',
        r'(?=\*\*Test Case \d+\.\d+\:\*\*)',
        r'(?=Test Case \[\d+\.\d+\]:)',
        r'(?=Test Case \d+\.\d+:)',
        r'(?=---\s*Test Case)',
    ]
    print(f"   Trying {len(patterns)} split patterns...")
    
    for i, pattern in enumerate(patterns):
        print(f"   Trying pattern {i+1}: {pattern[:50]}...")
        blocks = re.split(pattern, response)
        if len(blocks) > 1:
            print(f"   ✅ Pattern {i+1} matched! Found {len(blocks)} blocks")
            # Remove empty first block if exists
            if not blocks[0].strip():
                blocks = blocks[1:]
                print(f"   Removed empty first block, now {len(blocks)} blocks")
            result = [block.strip() for block in blocks if block.strip()]
            print(f"   Final blocks after cleanup: {len(result)}")
            return result
        else:
            print(f"   Pattern {i+1} no match")
    
    # Fallback: treat entire response as single test case
    print(f"   ⚠️ No patterns matched, using entire response as single block")
    return [response.strip()]

def parse_single_detailed_case(block: str) -> Dict[str, str]:
    """Parse single test case block with strict field mapping"""
    print(f"\n🔍 [PARSER] parse_single_detailed_case() called")
    print(f"   Block length: {len(block)} chars")
    print(f"   Block preview: {block[:200]}...")
    
    # Initialize 13-field structure (includes Integration_Flow for SIT)
    test_case = {
        'Test_ID': '',
        'Title': '',
        'Category': '',
        'Impacted_Systems': '',
        'Integration_Flow': '',  # SIT-specific field
        'Flow': '',
        'Priority': '',
        'Preconditions': '',
        'Test_data': '',
        'Steps': '',
        'Expected_Result': '',
        'Negative': '',
        'Automation_Candidate': '',
        'Traceability': ''
    }
    print(f"   Initialized 13-field structure (with Integration_Flow for SIT)")
    
    # Field mapping patterns (exact matches)
    field_patterns = {
        'Test_ID': [
            r'\*\*Test_ID:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Test_ID:\s*(.+?)(?=\n|$)',
            r'Test ID:\s*(.+?)(?=\n|$)',
            r'Test Case \[\d+\.\d+\]:\s*\n.*?Test_ID:\s*(.+?)(?=\n|$)',
            r'Test Case \d+\.\d+:\s*\n.*?Test_ID:\s*(.+?)(?=\n|$)'
        ],
        'Title': [
            r'\*\*Title:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Title:\s*(.+?)(?=\n|$)',
            r'\*\*Test Case \[\d+\.\d+\]:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Test Case \[\d+\.\d+\]:\s*\n.*?Title:\s*(.+?)(?=\n|$)',
            r'Test Case \d+\.\d+:\s*\n.*?Title:\s*(.+?)(?=\n|$)'
        ],
        'Category': [
            r'\*\*Category:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Category:\s*(.+?)(?=\n|$)'
        ],
        'Impacted_Systems': [
            r'\*\*Impacted_Systems:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Impacted_Systems:\s*(.+?)(?=\n|$)',
            r'Impacted Systems:\s*(.+?)(?=\n|$)'
        ],
        'Integration_Flow': [
            r'\*\*Integration_Flow:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Integration_Flow:\s*(.+?)(?=\n|$)',
            r'Integration Flow:\s*(.+?)(?=\n|$)'
        ],
        'Flow': [
            r'\*\*Flow:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Flow:\s*(.+?)(?=\n|$)'
        ],
        'Priority': [
            r'\*\*Priority:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Priority:\s*(.+?)(?=\n|$)'
        ],
        'Preconditions': [
            r'\*\*Preconditions:\*\*\s*(.+?)(?=\*\*|Steps:|Test_data:|$)',
            r'Preconditions:\s*(.+?)(?=\n\*\*|Steps:|Test_data:|$)'
        ],
        'Test_data': [
            r'\*\*Test_data:\*\*\s*(.+?)(?=\*\*|Steps:|$)',
            r'Test_data:\s*(.+?)(?=\n\*\*|Steps:|$)',
            r'Test data:\s*(.+?)(?=\n\*\*|Steps:|$)'
        ],
        'Steps': [
            r'\*\*Steps:\*\*\s*(.+?)(?=\*\*Expected_Result|\*\*Expected Result|\*\*Negative|$)',
            r'Steps:\s*(.+?)(?=\n\*\*Expected|\*\*Negative|$)',
            r'Steps:\s*(.+?)(?=Expected_Result:|Expected Result:|Negative:|$)',
            r'\*\*Steps:\*\*\s*(.+?)(?=Expected_Result:|Expected Result:|Negative:|$)'
        ],
        'Expected_Result': [
            r'\*\*Expected_Result:\*\*\s*(.+?)(?=\*\*Negative|\*\*Automation|$)',
            r'\*\*Expected Result:\*\*\s*(.+?)(?=\*\*Negative|\*\*Automation|$)',
            r'Expected_Result:\s*(.+?)(?=\n\*\*|$)',
            r'Expected Result:\s*(.+?)(?=\n\*\*|$)',
            r'Expected_Result:\s*(.+?)(?=Negative:|Automation_Candidate:|$)',
            r'Expected Result:\s*(.+?)(?=Negative:|Automation_Candidate:|$)'
        ],
        'Negative': [
            r'\*\*Negative:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Negative:\s*(.+?)(?=\n|$)'
        ],
        'Automation_Candidate': [
            r'\*\*Automation_Candidate:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Automation_Candidate:\s*(.+?)(?=\n|$)',
            r'Automation Candidate:\s*(.+?)(?=\n|$)'
        ],
        'Traceability': [
            r'\*\*Traceability:\*\*\s*(.+?)(?=\*\*|\n|$)',
            r'Traceability:\s*(.+?)(?=\n|$)'
        ]
    }
    
    # Extract each field using patterns
    fields_found = 0
    for field, patterns in field_patterns.items():
        print(f"   Extracting field: {field}")
        for i, pattern in enumerate(patterns):
            match = re.search(pattern, block, re.DOTALL | re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                # Clean up the value
                value = clean_field_value(value)
                if value:  # Only update if we found a non-empty value
                    test_case[field] = value
                    fields_found += 1
                    print(f"     ✅ Found {field} using pattern {i+1}: {value[:50]}...")
                    break
        if not test_case[field]:
            print(f"     ⚠️ {field} not found")
    
    print(f"   📊 Extracted {fields_found}/12 fields")
    
    # Post-processing and validation
    test_case = post_process_fields(test_case, block)
    
    return test_case

def clean_field_value(value: str) -> str:
    """Clean and format field values with proper line break preservation"""
    if not value:
        return ''
    
    # Remove markdown formatting but preserve line structure
    value = re.sub(r'\*\*(.+?)\*\*', r'\1', value)
    
    # For Steps field, preserve line breaks but clean up spacing
    if '\n' in value or any(char in value for char in ['1.', '2.', '3.']):
        # This looks like a Steps field - preserve structure
        lines = value.split('\n')
        cleaned_lines = []
        for line in lines:
            line = re.sub(r'\s+', ' ', line).strip()
            if line:
                cleaned_lines.append(line)
        value = '\n'.join(cleaned_lines)
    else:
        # Regular field - just clean whitespace
        value = re.sub(r'\s+', ' ', value).strip()
    
    # Remove trailing punctuation that might be part of next field
    value = re.sub(r'[\*\-]+$', '', value).strip()
    
    return value

def post_process_fields(test_case: Dict[str, str], original_block: str) -> Dict[str, str]:
    """Post-process fields to ensure completeness and accuracy"""
    
    # If Title is empty, try to extract from test case header
    if not test_case['Title']:
        title_match = re.search(r'\*\*Test Case[^:]*:\*\*\s*(.+?)(?=\*\*|\n)', original_block)
        if title_match:
            test_case['Title'] = clean_field_value(title_match.group(1))
    
    # Set default values for required fields if empty
    if not test_case['Category']:
        test_case['Category'] = 'Functional'
    
    if not test_case['Priority']:
        test_case['Priority'] = 'High'
    
    if not test_case['Negative']:
        test_case['Negative'] = 'No'
    
    if not test_case['Automation_Candidate']:
        test_case['Automation_Candidate'] = 'Yes'
    
    # Clean up Steps field with proper formatting
    if test_case['Steps']:
        steps = test_case['Steps']
        print(f"     🔧 Formatting Steps field: {len(steps)} chars")
        
        # Split by sentence endings and numbers to preserve structure
        import re
        
        # First, split by numbered steps
        step_parts = re.split(r'(\d+\.)', steps)
        formatted_steps = []
        current_step = ""
        
        for part in step_parts:
            if re.match(r'\d+\.', part):  # This is a step number
                if current_step.strip():  # Save previous step
                    formatted_steps.append(current_step.strip())
                current_step = part  # Start new step
            else:
                current_step += part
        
        # Add the last step
        if current_step.strip():
            formatted_steps.append(current_step.strip())
        
        # Clean up each step and ensure proper formatting
        final_steps = []
        for i, step in enumerate(formatted_steps):
            if step:
                # Remove extra spaces and ensure proper numbering
                clean_step = re.sub(r'\s+', ' ', step).strip()
                
                # Ensure step starts with number
                if not re.match(r'^\d+\.', clean_step):
                    clean_step = f"{i+1}. {clean_step}"
                
                final_steps.append(clean_step)
        
        # Join with line breaks for proper Excel formatting
        test_case['Steps'] = '\n'.join(final_steps)
        print(f"     ✅ Formatted into {len(final_steps)} numbered steps")
    
    return test_case

def validate_case_completeness(test_case: Dict[str, str]) -> bool:
    """Validate that test case has minimum required fields"""
    print(f"\n✅ [VALIDATOR] validate_case_completeness() called")
    
    required_fields = ['Title', 'Steps', 'Expected_Result']
    print(f"   Checking required fields: {required_fields}")
    
    for field in required_fields:
        value = test_case.get(field, '').strip()
        if not value:
            print(f"   ❌ Test case missing required field: {field}")
            return False
        else:
            print(f"   ✅ {field}: {len(value)} chars")
    
    # Check for minimum detail level
    steps = test_case.get('Steps', '')
    if len(steps) < 50:  # Minimum 50 characters for detailed steps
        print(f"   ❌ Test case steps too brief: {len(steps)} characters (minimum 50)")
        return False
    
    print(f"   ✅ Validation passed - test case is complete")
    return True

def format_for_excel_output(parsed_cases: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Format parsed cases for Excel output with proper column mapping (13 fields for SIT)"""
    
    excel_formatted = []
    
    for case in parsed_cases:
        # Handle Integration_Flow extraction from Flow if needed
        integration_flow = case.get('Integration_Flow', '')
        flow = case.get('Flow', '')
        
        # If Integration_Flow is empty but Flow contains arrow, use Flow as Integration_Flow
        if not integration_flow and flow and '→' in flow:
            integration_flow = flow
            flow = ''  # Clear Flow to avoid duplication
        
        excel_row = {
            'Test_ID': case.get('Test_ID', ''),
            'Title': case.get('Title', ''),
            'Category': case.get('Category', 'Functional'),
            'Impacted_Systems': case.get('Impacted_Systems', ''),
            'Integration_Flow': integration_flow,  # SIT-specific
            'Flow': flow,
            'Priority': case.get('Priority', 'High'),
            'Preconditions': case.get('Preconditions', ''),
            'Test_Data': case.get('Test_data', case.get('Test_Data', '')),
            'Steps': case.get('Steps', ''),
            'Expected_Result': case.get('Expected_Result', ''),
            'Negative': case.get('Negative', 'No'),
            'Automation_Candidate': case.get('Automation_Candidate', 'Yes'),
            'Traceability': case.get('Traceability', '')
        }
        excel_formatted.append(excel_row)
    
    return excel_formatted