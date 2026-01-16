"""
Anti-Hallucination Pipeline - Generate test cases ONLY from real input data
"""

from typing import Dict, List
from .no_hallucination_extractor import NoHallucinationExtractor

class AntiHallucinationPipeline:
    """Pipeline that generates test cases using ONLY real data from input"""
    
    def __init__(self):
        self.extractor = NoHallucinationExtractor()
    
    def generate_test_cases(self, text: str, context: str = "") -> Dict:
        """Generate test cases using ONLY real data from input"""
        
        # Extract ONLY real data
        real_data = self.extractor.extract_real_data_from_text(text, context)
        
        # Generate test cases using ONLY extracted real data
        test_cases = []
        
        # Use real system names if found
        systems = real_data['system_names'] if real_data['system_names'] else ['System']
        
        # Use real API endpoints if found
        endpoints = real_data['api_endpoints'] if real_data['api_endpoints'] else []
        
        # Use real field names if found
        fields = real_data['field_names'] if real_data['field_names'] else []
        
        # Use real data formats if found
        real_emails = real_data['data_formats']['emails']
        real_ids = real_data['data_formats']['ids']
        
        # Generate test cases based on REAL data only
        for i, system in enumerate(systems[:3]):  # Max 3 systems
            
            # Positive test case using real data
            test_case = {
                'title': f'{system} - Positive Test Case',
                'steps': self._generate_real_steps(system, endpoints, fields),
                'expected_result': f'{system} processes request successfully',
                'test_data': self._generate_real_test_data(real_emails, real_ids, fields),
                'preconditions': f'{system} is available and configured',
                'category': 'Integration' if endpoints else 'Functional'
            }
            test_cases.append(test_case)
            
            # Negative test case if we have real error codes
            if real_data['error_codes']:
                neg_test_case = {
                    'title': f'{system} - Error Handling Test',
                    'steps': self._generate_error_steps(system, endpoints, real_data['error_codes']),
                    'expected_result': f'System returns {real_data["error_codes"][0]}',
                    'test_data': self._generate_error_test_data(fields),
                    'preconditions': f'{system} is available',
                    'category': 'Negative'
                }
                test_cases.append(neg_test_case)
        
        # Calculate quality score based on real data usage
        quality_score = self._calculate_quality_score(real_data, test_cases)
        
        return {
            'test_cases': test_cases,
            'quality_score': quality_score,
            'real_data_used': real_data,
            'method': 'anti_hallucination'
        }
    
    def _generate_real_steps(self, system: str, endpoints: List[str], fields: List[str]) -> str:
        """Generate test steps using only real data"""
        steps = []
        
        if endpoints:
            # Use real API endpoints
            endpoint = endpoints[0]
            steps.append(f"1. Send request to {endpoint}")
            steps.append(f"2. Verify response from {system}")
        else:
            # Use system name from input
            steps.append(f"1. Access {system}")
            steps.append(f"2. Verify {system} functionality")
        
        if fields:
            # Use real field names
            field_list = ', '.join(fields[:3])
            steps.append(f"3. Validate fields: {field_list}")
        
        steps.append("4. Confirm successful operation")
        
        return '\n'.join(steps)
    
    def _generate_error_steps(self, system: str, endpoints: List[str], error_codes: List[str]) -> str:
        """Generate error test steps using real data"""
        steps = []
        
        if endpoints:
            steps.append(f"1. Send invalid request to {endpoints[0]}")
        else:
            steps.append(f"1. Trigger error condition in {system}")
        
        steps.append(f"2. Verify error response: {error_codes[0]}")
        steps.append("3. Confirm system handles error gracefully")
        
        return '\n'.join(steps)
    
    def _generate_real_test_data(self, real_emails: List[str], real_ids: List[str], fields: List[str]) -> str:
        """Generate test data using only real patterns from input"""
        test_data = []
        
        if real_emails:
            # Use domain from real email
            domain = real_emails[0].split('@')[1]
            test_data.append(f"Email: test@{domain}")
        
        if real_ids:
            # Use pattern from real IDs
            id_pattern = real_ids[0]
            test_data.append(f"ID: {id_pattern}")
        
        if fields:
            # Use real field names
            for field in fields[:3]:
                test_data.append(f"{field}: [test value]")
        
        return '\n'.join(test_data) if test_data else "Test data based on input document"
    
    def _generate_error_test_data(self, fields: List[str]) -> str:
        """Generate error test data using real field names"""
        if fields:
            return f"Invalid {fields[0]}: [invalid value]"
        return "Invalid input data"
    
    def _calculate_quality_score(self, real_data: Dict, test_cases: List[Dict]) -> float:
        """Calculate quality score based on real data usage"""
        score = 0
        total_criteria = 5
        
        # Check if we used real system names
        if real_data['system_names']:
            score += 1
        
        # Check if we used real API endpoints
        if real_data['api_endpoints']:
            score += 1
        
        # Check if we used real field names
        if real_data['field_names']:
            score += 1
        
        # Check if we used real data formats
        if any(real_data['data_formats'].values()):
            score += 1
        
        # Check if we avoided dummy data
        has_dummy = any('example.com' in str(tc) or 'CUST_' in str(tc) or 'John Doe' in str(tc) 
                       for tc in test_cases)
        if not has_dummy:
            score += 1
        
        return (score / total_criteria) * 100