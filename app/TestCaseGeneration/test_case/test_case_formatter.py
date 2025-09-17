import pandas as pd
import re
from typing import List, Dict, Any

def parse_test_case_description(description: str) -> List[Dict[str, str]]:
    """Parse test case description into structured format"""
    test_cases = []
    
    # First, split by major separators like "---" or section headers
    major_sections = re.split(r'---\s*\n|=== SECTION: .+? ===', description)
    
    for section in major_sections:
        if not section.strip():
            continue
            
        # Split each section by test case patterns
        patterns = [
            r'\*\*Test Case \[?\d+\.\d+\]?:',  # **Test Case [1.1]: or **Test Case 1.1:
            r'\*\*Test Case \d+\.\d+:',       # **Test Case 1.1:
        ]
        
        test_case_blocks = []
        for pattern in patterns:
            parts = re.split(f'({pattern})', section, flags=re.IGNORECASE)
            if len(parts) > 2:  # We found splits
                current_case = ""
                for i, part in enumerate(parts):
                    if re.match(pattern, part, re.IGNORECASE):
                        if current_case.strip():
                            test_case_blocks.append(current_case.strip())
                        current_case = part
                    else:
                        current_case += part
                if current_case.strip():
                    test_case_blocks.append(current_case.strip())
                break
        
        if not test_case_blocks and section.strip():
            test_case_blocks = [section.strip()]  # Fallback to single case
        
        # Parse each test case block
        for block in test_case_blocks:
            parsed_case = parse_single_test_case(block)
            if parsed_case and parsed_case.get('Test Case'):
                test_cases.append(parsed_case)
    
    return test_cases

def parse_single_test_case(block: str) -> Dict[str, str]:
    """Parse a single test case block into structured fields"""
    lines = block.split('\n')
    
    # Initialize fields
    test_case = {
        'Test Case': '',
        'Objective': '',
        'Preconditions': '',
        'Steps': '',
        'Expected Results': ''
    }
    
    current_field = None
    current_content = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Check for field headers
        if line.startswith('**Test Case') and ':' in line:
            if current_field and current_content:
                test_case[current_field] = '\n'.join(current_content).strip()
            # Extract test case title
            title_match = re.search(r'\*\*Test Case[^:]*:\s*(.+?)\*\*', line)
            if title_match:
                test_case['Test Case'] = title_match.group(1).strip()
            current_field = None
            current_content = []
        elif line.startswith('**Test Case ID:**'):
            # Skip Test Case ID for now, it's included in the title
            continue
        elif line.startswith('**Objective:**'):
            if current_field and current_content:
                test_case[current_field] = '\n'.join(current_content).strip()
            current_field = 'Objective'
            content = line.replace('**Objective:**', '').strip()
            current_content = [content] if content else []
        elif line.startswith('**Preconditions:**'):
            if current_field and current_content:
                test_case[current_field] = '\n'.join(current_content).strip()
            current_field = 'Preconditions'
            content = line.replace('**Preconditions:**', '').strip()
            current_content = [content] if content else []
        elif line.startswith('**Test Steps:**'):
            if current_field and current_content:
                test_case[current_field] = '\n'.join(current_content).strip()
            current_field = 'Steps'
            current_content = []
        elif line.startswith('**Expected Result') or line.startswith('**Expected Results'):
            if current_field and current_content:
                test_case[current_field] = '\n'.join(current_content).strip()
            current_field = 'Expected Results'
            content = re.sub(r'\*\*Expected Results?:\*\*', '', line).strip()
            current_content = [content] if content else []
        else:
            # Add to current field content
            if current_field:
                current_content.append(line)
    
    # Add the last field
    if current_field and current_content:
        test_case[current_field] = '\n'.join(current_content).strip()
    
    # Clean up any remaining formatting
    for key in test_case:
        if test_case[key]:
            # Remove extra whitespace and clean up formatting
            test_case[key] = re.sub(r'\s+', ' ', test_case[key]).strip()
            # Remove trailing separators
            test_case[key] = re.sub(r'---\s*$', '', test_case[key]).strip()
    
    return test_case

def format_test_cases_to_desired_structure(test_case_data: List[Dict], business_requirement: str = "") -> pd.DataFrame:
    """Convert test case data to the desired Excel format"""
    
    formatted_data = []
    
    for item in test_case_data:
        description = item.get('description', '')
        user_story = item.get('User Story', '')
        
        # Parse test cases from description
        parsed_cases = parse_test_case_description(description)
        
        # Group test cases by functionality/suite
        test_suite = extract_test_suite_name(description, user_story)
        
        for case in parsed_cases:
            formatted_row = {
                'Business/User Requirement': business_requirement,
                'Context Used': 'NaN',  # Set to NaN as shown in desired format
                'Test Case Suite': test_suite,
                'Test Case': case.get('Test Case', ''),
                'Objective': case.get('Objective', ''),
                'Preconditions': case.get('Preconditions', ''),
                'Steps': case.get('Steps', ''),
                'Expected Results': case.get('Expected Results', '')
            }
            formatted_data.append(formatted_row)
    
    return pd.DataFrame(formatted_data)

def extract_test_suite_name(description: str, user_story: str) -> str:
    """Extract test suite name from description or user story"""
    
    # Look for section headers in the description
    section_patterns = [
        r'=== SECTION: (.+?) ===',
        r'=== (.+?) ===',
        r'## (.+?)##',
        r'# (.+?)#'
    ]
    
    for pattern in section_patterns:
        match = re.search(pattern, description)
        if match:
            return match.group(1).strip()
    
    # Fallback to user story or default
    if user_story and user_story != 'Default':
        return user_story
    
    return 'General Test Cases'

def create_formatted_excel_output(output_json: Dict, business_requirement: str = "") -> str:
    """Create Excel file in the desired format and return the file path"""
    
    test_case_data = output_json.get('output_response', {}).get('test_case_generation', [])
    
    if not business_requirement:
        # Try to extract from first test case
        if test_case_data:
            first_desc = test_case_data[0].get('description', '')
            # Look for business requirement in the description
            req_match = re.search(r'Business Requirement[:\s]+(.+?)(?:\n|$)', first_desc, re.IGNORECASE)
            if req_match:
                business_requirement = req_match.group(1).strip()
            else:
                business_requirement = "Test case generation for uploaded document"
    
    # Format the data
    formatted_df = format_test_cases_to_desired_structure(test_case_data, business_requirement)
    
    # Create Excel file with multiple sheets if needed
    import tempfile
    import os
    
    temp_dir = tempfile.gettempdir()
    output_file = os.path.join(temp_dir, f"formatted_test_cases_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        # Split data into runs if there are many test cases
        max_cases_per_sheet = 20
        
        if len(formatted_df) <= max_cases_per_sheet:
            formatted_df.to_excel(writer, sheet_name='Run1', index=False)
        else:
            # Split into multiple sheets
            for i in range(0, len(formatted_df), max_cases_per_sheet):
                sheet_name = f'Run{i//max_cases_per_sheet + 1}'
                chunk = formatted_df.iloc[i:i+max_cases_per_sheet]
                chunk.to_excel(writer, sheet_name=sheet_name, index=False)
    
    return output_file