import pandas as pd
import re
import json
from typing import List, Dict, Any, Optional
from datetime import datetime

class TestCaseFormatter:
    """Enhanced formatter for ML test case generation output"""
    
    def __init__(self):
        self.test_case_patterns = [
            r'\*\*Test Case \[?(\d+\.?\d*)\]?:?\s*(.+?)\*\*',
            r'Test Case (\d+\.?\d*):?\s*(.+?)(?:\n|$)',
            r'TC(\d+)_(.+?)(?:\n|$)',
        ]
        
        self.field_patterns = {
            'objective': r'\*\*Objective:\*\*\s*(.+?)(?=\*\*|$)',
            'preconditions': r'\*\*Preconditions:\*\*\s*(.+?)(?=\*\*|$)',
            'test_steps': r'\*\*Test Steps:\*\*\s*((?:\d+\..+?(?:\n|$))*)',
            'expected_results': r'\*\*Expected Results?:\*\*\s*(.+?)(?=\*\*|$)',
        }
    
    def format_ml_output(self, ml_response: Dict[str, Any]) -> Dict[str, Any]:
        """Main method to format ML output into structured format"""
        
        # Extract test case data
        test_cases = ml_response.get('output_response', {}).get('test_case_generation', [])
        version_type = ml_response.get('output_response', {}).get('version_type', 'unknown')
        
        if not test_cases:
            return self._create_empty_response()
        
        # Format each test case
        formatted_cases = []
        for case in test_cases:
            formatted_case = self._format_single_case(case, version_type)
            if formatted_case:
                formatted_cases.append(formatted_case)
        
        # Create structured output
        structured_output = {
            'formatted_test_cases': formatted_cases,
            'excel_data': self._create_excel_format(formatted_cases),
            'summary': self._create_summary(formatted_cases, version_type),
            'metadata': {
                'total_cases': len(formatted_cases),
                'version_type': version_type,
                'formatted_at': datetime.now().isoformat(),
                'processing_info': ml_response.get('output_response', {}).get('processing_info', {})
            }
        }
        
        return structured_output
    
    def _format_single_case(self, case: Dict[str, Any], version_type: str) -> Optional[Dict[str, Any]]:
        """Format a single test case"""
        
        description = case.get('description', '')
        if not description:
            return None
        
        # Parse test cases from description
        parsed_cases = self._parse_test_cases_from_text(description)
        
        if not parsed_cases:
            # Fallback: create a single test case from the description
            parsed_cases = [{
                'title': case.get('subject', 'Test Case'),
                'objective': 'Verify functionality',
                'preconditions': 'System is ready',
                'test_steps': ['Execute the test'],
                'expected_results': 'Test passes successfully',
                'raw_content': description
            }]
        
        # Add metadata to each parsed case
        for parsed_case in parsed_cases:
            parsed_case.update({
                'user_story_id': case.get('User Story Id', ''),
                'user_story': case.get('User Story', ''),
                'original_subject': case.get('subject', ''),
                'version_type': version_type,
                'status': case.get('status', 'generated')
            })
        
        return parsed_cases[0] if len(parsed_cases) == 1 else parsed_cases
    
    def _parse_test_cases_from_text(self, text: str) -> List[Dict[str, Any]]:
        """Parse test cases from ML-generated text"""
        
        test_cases = []
        
        # Split by test case headers
        case_splits = self._split_by_test_cases(text)
        
        for case_text in case_splits:
            if not case_text.strip():
                continue
                
            parsed_case = self._extract_test_case_fields(case_text)
            if parsed_case:
                test_cases.append(parsed_case)
        
        return test_cases
    
    def _split_by_test_cases(self, text: str) -> List[str]:
        """Split text by test case boundaries"""
        
        # Try different splitting patterns
        patterns = [
            r'(?=\*\*Test Case \[?\d+\.?\d*\]?:)',
            r'(?=Test Case \d+\.?\d*:)',
            r'(?=TC\d+_)',
            r'---\s*\n'
        ]
        
        for pattern in patterns:
            splits = re.split(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
            if len(splits) > 1:
                return [s.strip() for s in splits if s.strip()]
        
        # Fallback: return the whole text as one case
        return [text.strip()]
    
    def _extract_test_case_fields(self, case_text: str) -> Optional[Dict[str, Any]]:
        """Extract structured fields from a test case text"""
        
        # Extract title
        title = self._extract_title(case_text)
        
        # Extract other fields
        fields = {}
        for field_name, pattern in self.field_patterns.items():
            match = re.search(pattern, case_text, re.IGNORECASE | re.DOTALL)
            if match:
                content = match.group(1).strip()
                if field_name == 'test_steps':
                    fields[field_name] = self._parse_test_steps(content)
                else:
                    fields[field_name] = self._clean_text(content)
            else:
                fields[field_name] = self._extract_fallback_field(case_text, field_name)
        
        if not title and not any(fields.values()):
            return None
        
        return {
            'title': title or 'Untitled Test Case',
            'objective': fields.get('objective', 'Verify functionality'),
            'preconditions': fields.get('preconditions', 'System is ready'),
            'test_steps': fields.get('test_steps', ['Execute the test']),
            'expected_results': fields.get('expected_results', 'Test passes'),
            'raw_content': case_text
        }
    
    def _extract_title(self, text: str) -> str:
        """Extract test case title"""
        
        for pattern in self.test_case_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if len(match.groups()) >= 2:
                    return f"Test Case {match.group(1)}: {match.group(2).strip()}"
                else:
                    return match.group(1).strip()
        
        # Fallback: use first line
        first_line = text.split('\n')[0].strip()
        if first_line:
            return re.sub(r'^\*\*|\*\*$', '', first_line).strip()
        
        return ""
    
    def _parse_test_steps(self, steps_text: str) -> List[str]:
        """Parse test steps into a list"""
        
        # Look for numbered steps
        step_pattern = r'(\d+)\.\s*(.+?)(?=\d+\.|$)'
        matches = re.findall(step_pattern, steps_text, re.DOTALL)
        
        if matches:
            return [f"{num}. {step.strip()}" for num, step in matches]
        
        # Fallback: split by lines
        lines = [line.strip() for line in steps_text.split('\n') if line.strip()]
        if lines:
            return lines
        
        return ['Execute the test']
    
    def _extract_fallback_field(self, text: str, field_name: str) -> str:
        """Extract field content using fallback methods"""
        
        fallback_patterns = {
            'objective': r'(?:objective|purpose|goal)[:\s]+(.+?)(?:\n|$)',
            'preconditions': r'(?:precondition|prerequisite|setup)[:\s]+(.+?)(?:\n|$)',
            'expected_results': r'(?:expected|result|outcome)[:\s]+(.+?)(?:\n|$)'
        }
        
        if field_name in fallback_patterns:
            match = re.search(fallback_patterns[field_name], text, re.IGNORECASE)
            if match:
                return self._clean_text(match.group(1))
        
        return ""
    
    def _clean_text(self, text: str) -> str:
        """Clean and format text"""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove markdown formatting
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        
        # Remove trailing separators
        text = re.sub(r'---\s*$', '', text).strip()
        
        return text
    
    def _create_excel_format(self, formatted_cases: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Create Excel-compatible format"""
        
        excel_data = []
        
        for i, case in enumerate(formatted_cases, 1):
            # Handle nested cases (if case contains multiple test cases)
            if isinstance(case, list):
                for j, sub_case in enumerate(case):
                    excel_data.append(self._case_to_excel_row(sub_case, f"{i}.{j+1}"))
            else:
                excel_data.append(self._case_to_excel_row(case, str(i)))
        
        return excel_data
    
    def _case_to_excel_row(self, case: Dict[str, Any], case_number: str) -> Dict[str, str]:
        """Convert a single case to Excel row format - Matching exact Excel structure"""
        
        # Format test steps
        steps = case.get('test_steps', [])
        if isinstance(steps, list):
            steps_text = '\n'.join(steps)
        else:
            steps_text = str(steps)
        
        return {
            'Business/User Requirement': self._extract_business_requirement(case),
            'Test Case Suite': self._extract_test_suite(case),
            'Test Case': case.get('title', 'Untitled Test Case'),
            'Objective': case.get('objective', ''),
            'Preconditions': case.get('preconditions', ''),
            'Steps': steps_text,
            'Expected Results': case.get('expected_results', '')
        }
    
    def _create_summary(self, formatted_cases: List[Dict[str, Any]], version_type: str) -> Dict[str, Any]:
        """Create summary statistics"""
        
        total_cases = len(formatted_cases)
        
        # Count by status
        status_counts = {}
        for case in formatted_cases:
            if isinstance(case, list):
                for sub_case in case:
                    status = sub_case.get('status', 'generated')
                    status_counts[status] = status_counts.get(status, 0) + 1
            else:
                status = case.get('status', 'generated')
                status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            'total_test_cases': total_cases,
            'version_type': version_type,
            'status_breakdown': status_counts,
            'generation_success_rate': f"{(status_counts.get('success', 0) / max(total_cases, 1) * 100):.1f}%"
        }
    
    def _extract_business_requirement(self, case: Dict[str, Any]) -> str:
        """Extract business requirement from test case"""
        user_story = case.get('user_story', '')
        version_type = case.get('version_type', '')
        
        # Use user story if meaningful
        if user_story and user_story not in ['N/A', 'Default', '']:
            return user_story
        
        # Default based on version type
        defaults = {
            'hld': 'High Level Design Test Cases',
            'user_story': 'User Story Test Cases',
            'test_scenario': 'Test Scenario Cases'
        }
        
        return defaults.get(version_type, 'Generated Test Cases')
    
    def _extract_test_suite(self, case: Dict[str, Any]) -> str:
        """Extract test suite name from test case"""
        original_subject = case.get('original_subject', '')
        user_story = case.get('user_story', '')
        version_type = case.get('version_type', '')
        
        # Use original subject if meaningful
        if original_subject and original_subject not in ['Default', ''] and len(original_subject) > 5:
            return original_subject
        
        # Use user story as suite name
        if user_story and user_story not in ['N/A', 'Default', '']:
            return user_story
        
        # Default suite names
        defaults = {
            'hld': 'HLD Test Cases',
            'user_story': 'User Story Test Cases',
            'test_scenario': 'Test Scenario Cases'
        }
        
        return defaults.get(version_type, 'General Test Cases')
    
    def _create_empty_response(self) -> Dict[str, Any]:
        """Create response for empty input"""
        
        return {
            'formatted_test_cases': [],
            'excel_data': [],
            'summary': {
                'total_test_cases': 0,
                'version_type': 'unknown',
                'status_breakdown': {},
                'generation_success_rate': '0%'
            },
            'metadata': {
                'total_cases': 0,
                'version_type': 'unknown',
                'formatted_at': datetime.now().isoformat(),
                'processing_info': {}
            }
        }
    
    def export_to_excel(self, formatted_output: Dict[str, Any], file_path: str) -> str:
        """Export formatted output to Excel file"""
        
        excel_data = formatted_output.get('excel_data', [])
        
        if not excel_data:
            # Create a placeholder
            excel_data = [{
                'Test Case ID': 'TC001',
                'Test Case Name': 'No test cases generated',
                'User Story': 'N/A',
                'Objective': 'N/A',
                'Preconditions': 'N/A',
                'Test Steps': 'N/A',
                'Expected Results': 'N/A',
                'Status': 'Empty',
                'Version Type': 'N/A',
                'Priority': 'N/A',
                'Test Type': 'N/A'
            }]
        
        df = pd.DataFrame(excel_data)
        
        # Create Excel file with formatting
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Test Cases', index=False)
            
            # Add summary sheet
            summary_data = formatted_output.get('summary', {})
            summary_df = pd.DataFrame([summary_data])
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        return file_path

# Convenience function for easy use
def format_test_case_output(ml_response: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience function to format ML test case output"""
    formatter = TestCaseFormatter()
    return formatter.format_ml_output(ml_response)