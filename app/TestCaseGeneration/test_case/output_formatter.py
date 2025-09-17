"""
Output formatter to convert raw ML response to proper Excel format
"""

import re
import pandas as pd
from typing import List, Dict, Any

def format_ml_output_to_excel(ml_response: Dict[str, Any]) -> pd.DataFrame:
    """
    Convert ML response with raw descriptions to formatted Excel structure
    """
    
    test_cases = ml_response.get('output_response', {}).get('test_case_generation', [])
    
    formatted_rows = []
    
    for section in test_cases:
        user_story = section.get('User Story', 'Functional Requirements')
        description = section.get('description', '')
        
        # Parse test cases from description
        parsed_cases = parse_test_cases_from_description(description)
        
        for test_case in parsed_cases:
            formatted_rows.append({
                'Business/User Requirement': user_story,
                'Test Case Suite': extract_test_suite(section),
                'Test Case': test_case['title'],
                'Objective': test_case['objective'],
                'Preconditions': test_case['preconditions'],
                'Steps': test_case['steps'],
                'Expected Results': test_case['expected_results']
            })
    
    return pd.DataFrame(formatted_rows)

def parse_test_cases_from_description(description: str) -> List[Dict[str, str]]:
    """
    Parse individual test cases from ML-generated description
    """
    if not description:
        return []
    
    test_cases = []
    
    # Split by test case headers
    case_blocks = re.split(r'(?=\*\*Test Case \[?[\d.]+\]?:)', description)
    
    for block in case_blocks:
        if not block.strip():
            continue
            
        test_case = parse_single_test_case(block)
        if test_case['title']:
            test_cases.append(test_case)
    
    return test_cases

def parse_single_test_case(block: str) -> Dict[str, str]:
    """
    Parse a single test case block
    """
    test_case = {
        'title': '',
        'objective': '',
        'preconditions': '',
        'steps': '',
        'expected_results': ''
    }
    
    # Extract title
    title_match = re.search(r'\*\*Test Case \[?[\d.]+\]?:?\s*(.+?)\*\*', block, re.IGNORECASE)
    if title_match:
        test_case['title'] = title_match.group(1).strip()
    
    # Extract objective
    obj_match = re.search(r'\*\*Objective:\*\*\s*(.+?)(?=\*\*|$)', block, re.IGNORECASE | re.DOTALL)
    if obj_match:
        test_case['objective'] = clean_text(obj_match.group(1))
    
    # Extract preconditions
    pre_match = re.search(r'\*\*Preconditions:\*\*\s*(.+?)(?=\*\*|$)', block, re.IGNORECASE | re.DOTALL)
    if pre_match:
        test_case['preconditions'] = clean_text(pre_match.group(1))
    
    # Extract test steps
    steps_match = re.search(r'\*\*Test Steps:\*\*\s*((?:\d+\..+?(?:\n|$))*)', block, re.IGNORECASE | re.DOTALL)
    if steps_match:
        test_case['steps'] = clean_text(steps_match.group(1))
    
    # Extract expected results
    result_match = re.search(r'\*\*Expected Results?:\*\*\s*(.+?)(?=\*\*|---|$)', block, re.IGNORECASE | re.DOTALL)
    if result_match:
        test_case['expected_results'] = clean_text(result_match.group(1))
    
    return test_case

def extract_test_suite(section: Dict[str, Any]) -> str:
    """
    Extract test suite name from section
    """
    subject = section.get('subject', '')
    user_story = section.get('User Story', '')
    
    if subject and subject != 'Generated Test Cases':
        return subject
    
    if user_story:
        return user_story
    
    return 'Test Suite'

def clean_text(text: str) -> str:
    """
    Clean and format text
    """
    if not text:
        return ''
    
    # Remove extra whitespace and newlines
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove markdown formatting
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    
    return text.strip()

# Main function to use in views.py
def apply_output_formatting(output_json: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply proper formatting to ML output
    """
    try:
        # Create formatted Excel data
        formatted_df = format_ml_output_to_excel(output_json)
        
        # Add to output
        output_json['formatted_excel_data'] = formatted_df.to_dict('records')
        output_json['excel_columns'] = list(formatted_df.columns)
        
        print(f"✓ Formatted {len(formatted_df)} test cases into Excel structure")
        
    except Exception as e:
        print(f"Formatting error: {e}")
        output_json['formatting_error'] = str(e)
    
    return output_json