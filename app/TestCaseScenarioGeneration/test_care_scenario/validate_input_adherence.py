"""
Input Adherence Validation for Test Case Scenario Generation
Validates AI responses for proper structure and required components
"""

import re
from typing import Dict, List, Tuple

def validate_input_adherence(ai_response: str, context: str = "") -> Dict:
    """
    Validate that AI response adheres to test case scenario format requirements
    
    Args:
        ai_response: The AI-generated response to validate
        context: Original context provided by user
        
    Returns:
        Dict with validation results and suggestions
    """
    
    if not ai_response or len(ai_response.strip()) < 50:
        return {
            'is_valid': False,
            'score': 0.0,
            'issues': ['Response too short or empty'],
            'suggestions': ['Request longer, more detailed response'],
            'missing_components': ['All components missing']
        }
    
    validation_result = {
        'is_valid': True,
        'score': 0.0,
        'issues': [],
        'suggestions': [],
        'missing_components': [],
        'found_components': []
    }
    
    # Check for required test case components
    required_components = {
        'test_id': [r'test\s*id', r'tc[\d_-]+', r'test\s*case\s*\d+'],
        'title': [r'title:', r'test\s*case.*:', r'scenario:'],
        'category': [r'category:', r'type:', r'classification:'],
        'priority': [r'priority:', r'importance:', r'severity:'],
        'steps': [r'steps:', r'test\s*steps:', r'procedure:', r'actions:'],
        'expected_result': [r'expected\s*result', r'expected\s*outcome', r'result:', r'outcome:'],
        'preconditions': [r'precondition', r'prerequisite', r'setup:', r'given:']
    }
    
    response_lower = ai_response.lower()
    component_scores = {}
    
    # Check each required component
    for component, patterns in required_components.items():
        found = False
        for pattern in patterns:
            if re.search(pattern, response_lower):
                found = True
                break
        
        if found:
            validation_result['found_components'].append(component)
            component_scores[component] = 1.0
        else:
            validation_result['missing_components'].append(component)
            component_scores[component] = 0.0
    
    # Calculate overall score
    total_score = sum(component_scores.values())
    max_score = len(required_components)
    validation_result['score'] = total_score / max_score
    
    # Check for test case structure
    test_case_count = len(re.findall(r'test\s*case\s*\d+|tc[\d_-]+', response_lower))
    if test_case_count == 0:
        validation_result['issues'].append('No test cases found in response')
        validation_result['suggestions'].append('Include at least one structured test case')
        validation_result['score'] *= 0.5
    
    # Check for context relevance if provided
    if context and len(context.strip()) > 10:
        context_terms = extract_context_terms(context)
        if context_terms:
            context_coverage = check_context_coverage(ai_response, context_terms)
            if context_coverage < 0.3:
                validation_result['issues'].append('Low context relevance')
                validation_result['suggestions'].append('Include more context-specific terms')
                validation_result['score'] *= 0.8
    
    # Check response length and detail
    if len(ai_response) < 500:
        validation_result['issues'].append('Response may be too brief')
        validation_result['suggestions'].append('Provide more detailed test cases')
    
    # Final validation decision
    if validation_result['score'] < 0.6:
        validation_result['is_valid'] = False
        validation_result['issues'].append('Overall quality below acceptable threshold')
    
    # Add improvement suggestions based on missing components
    if 'test_id' in validation_result['missing_components']:
        validation_result['suggestions'].append('Add unique test case identifiers (TC001, TC002, etc.)')
    
    if 'steps' in validation_result['missing_components']:
        validation_result['suggestions'].append('Include detailed test steps or procedures')
    
    if 'expected_result' in validation_result['missing_components']:
        validation_result['suggestions'].append('Specify expected outcomes for each test case')
    
    return validation_result

def extract_context_terms(context: str) -> List[str]:
    """Extract meaningful terms from context for relevance checking"""
    if not context:
        return []
    
    # Remove common stop words
    stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must', 'test', 'case', 'scenario', 'generate'}
    
    # Extract words (3+ characters, not stop words)
    words = re.findall(r'\b[a-zA-Z]{3,}\b', context.lower())
    meaningful_terms = [word for word in words if word not in stop_words]
    
    # Remove duplicates while preserving order
    seen = set()
    unique_terms = []
    for term in meaningful_terms:
        if term not in seen:
            seen.add(term)
            unique_terms.append(term)
    
    return unique_terms[:10]  # Return top 10 terms

def check_context_coverage(response: str, context_terms: List[str]) -> float:
    """Check how well the response covers the context terms"""
    if not context_terms:
        return 1.0
    
    response_lower = response.lower()
    covered_terms = 0
    
    for term in context_terms:
        if term in response_lower:
            covered_terms += 1
    
    return covered_terms / len(context_terms)

def validate_test_case_structure(response: str) -> Dict:
    """Validate the structure of individual test cases in the response"""
    
    # Split response into potential test cases
    test_case_sections = re.split(r'(?:^|\n)(?:test\s*case\s*\d+|tc[\d_-]+)', response, flags=re.IGNORECASE | re.MULTILINE)
    
    if len(test_case_sections) <= 1:
        return {
            'valid_structure': False,
            'test_case_count': 0,
            'issues': ['No structured test cases found']
        }
    
    valid_test_cases = 0
    structure_issues = []
    
    for i, section in enumerate(test_case_sections[1:], 1):  # Skip first empty section
        section_lower = section.lower()
        
        # Check for essential components in this test case
        has_title = bool(re.search(r'title:|subject:', section_lower))
        has_steps = bool(re.search(r'steps:|procedure:|actions:', section_lower))
        has_expected = bool(re.search(r'expected|result|outcome:', section_lower))
        
        if has_title and has_steps and has_expected:
            valid_test_cases += 1
        else:
            missing = []
            if not has_title: missing.append('title')
            if not has_steps: missing.append('steps')
            if not has_expected: missing.append('expected result')
            structure_issues.append(f'Test case {i} missing: {", ".join(missing)}')
    
    return {
        'valid_structure': valid_test_cases > 0,
        'test_case_count': len(test_case_sections) - 1,
        'valid_test_cases': valid_test_cases,
        'issues': structure_issues
    }