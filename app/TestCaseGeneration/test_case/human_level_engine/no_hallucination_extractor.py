"""
NO HALLUCINATION Feature Extractor - Extract ONLY from input text
"""

import re
from typing import Dict, List, Tuple

class NoHallucinationExtractor:
    """Extract features ONLY from actual document content - NO DUMMY DATA"""
    
    def __init__(self):
        self.extracted_data = {}
    
    def extract_real_data_from_text(self, text: str, context: str = "") -> Dict:
        """Extract ONLY real data from input text and context"""
        
        # Combine text and context
        full_content = f"{context}\n{text}" if context else text
        
        extracted = {
            'system_names': self._extract_system_names(full_content),
            'api_endpoints': self._extract_api_endpoints(full_content),
            'database_tables': self._extract_database_tables(full_content),
            'field_names': self._extract_field_names(full_content),
            'user_roles': self._extract_user_roles(full_content),
            'business_processes': self._extract_business_processes(full_content),
            'error_codes': self._extract_error_codes(full_content),
            'data_formats': self._extract_data_formats(full_content),
            'environments': self._extract_environments(full_content),
            'versions': self._extract_versions(full_content)
        }
        
        return extracted
    
    def _extract_system_names(self, text: str) -> List[str]:
        """Extract actual system names from text"""
        systems = []
        
        # Look for system name patterns
        patterns = [
            r'([A-Z][A-Za-z]+)\s+(?:system|application|service|platform)',
            r'(?:system|application|service)\s+([A-Z][A-Za-z]+)',
            r'([A-Z]{2,})\s+(?:API|database|service)',
            r'(?:integrate|connect)\s+(?:with|to)\s+([A-Z][A-Za-z]+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            systems.extend(matches)
        
        # Remove common words that aren't systems
        exclude = {'System', 'Application', 'Service', 'Database', 'API', 'The', 'This', 'That'}
        systems = [s for s in systems if s not in exclude and len(s) > 2]
        
        return list(set(systems))
    
    def _extract_api_endpoints(self, text: str) -> List[str]:
        """Extract actual API endpoints from text"""
        endpoints = []
        
        # Look for API endpoint patterns
        patterns = [
            r'(/api/[^\s]+)',
            r'(GET|POST|PUT|DELETE)\s+([^\s]+)',
            r'endpoint[:\s]+([^\s]+)',
            r'URL[:\s]+([^\s]+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if isinstance(matches[0], tuple) if matches else False:
                endpoints.extend([m[1] if len(m) > 1 else m[0] for m in matches])
            else:
                endpoints.extend(matches)
        
        return list(set(endpoints))
    
    def _extract_database_tables(self, text: str) -> List[str]:
        """Extract actual database table names from text"""
        tables = []
        
        patterns = [
            r'(?:table|collection)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'FROM\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'INSERT\s+INTO\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'UPDATE\s+([a-zA-Z_][a-zA-Z0-9_]*)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            tables.extend(matches)
        
        return list(set(tables))
    
    def _extract_field_names(self, text: str) -> List[str]:
        """Extract actual field names from text"""
        fields = []
        
        # Look for field patterns
        patterns = [
            r'([a-zA-Z_][a-zA-Z0-9_]*)\s*[:=]\s*["\']',  # field: "value"
            r'([A-Z][a-zA-Z\s]+)(?:\s+field|\s+column)',  # Field name field
            r'(?:field|column|attribute)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'([A-Z][a-zA-Z\s]+)(?=\s*,\s*[A-Z])',  # Comma-separated fields
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            fields.extend(matches)
        
        # Clean up field names
        fields = [f.strip() for f in fields if len(f.strip()) > 2]
        
        return list(set(fields))
    
    def _extract_user_roles(self, text: str) -> List[str]:
        """Extract actual user roles from text"""
        roles = []
        
        patterns = [
            r'(?:as\s+(?:a|an)\s+)([a-zA-Z\s]+)(?:\s+user|\s+can|\s+should)',
            r'([A-Z][a-zA-Z\s]+)\s+(?:role|user|actor)',
            r'(?:role|user|actor)\s+([A-Z][a-zA-Z\s]+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            roles.extend(matches)
        
        # Clean up roles
        roles = [r.strip().title() for r in roles if len(r.strip()) > 2]
        
        return list(set(roles))
    
    def _extract_business_processes(self, text: str) -> List[str]:
        """Extract actual business processes from text"""
        processes = []
        
        # Look for process descriptions
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['process', 'workflow', 'procedure', 'flow']):
                if len(line) > 10 and len(line) < 100:
                    processes.append(line)
        
        return processes
    
    def _extract_error_codes(self, text: str) -> List[str]:
        """Extract actual error codes from text"""
        error_codes = []
        
        patterns = [
            r'(ERR_[A-Z_]+)',
            r'(ERROR_[A-Z_]+)',
            r'error\s+code[:\s]+([A-Z0-9_]+)',
            r'([A-Z]{3,}_[A-Z0-9_]+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            error_codes.extend(matches)
        
        return list(set(error_codes))
    
    def _extract_data_formats(self, text: str) -> Dict[str, List[str]]:
        """Extract actual data formats from text"""
        formats = {
            'emails': re.findall(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', text),
            'phones': re.findall(r'(\+?[\d\s\-\(\)]{10,})', text),
            'ids': re.findall(r'([A-Z]{2,}\d+|[A-Z]+_\d+)', text),
            'dates': re.findall(r'(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})', text)
        }
        
        return formats
    
    def _extract_environments(self, text: str) -> List[str]:
        """Extract actual environment names from text"""
        environments = []
        
        patterns = [
            r'([A-Z][a-zA-Z]+)\s+environment',
            r'environment[:\s]+([A-Z][a-zA-Z]+)',
            r'(dev|test|staging|prod|production|uat)\s+environment'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            environments.extend(matches)
        
        return list(set(environments))
    
    def _extract_versions(self, text: str) -> List[str]:
        """Extract actual version numbers from text"""
        versions = []
        
        patterns = [
            r'v(\d+\.\d+(?:\.\d+)?)',
            r'version\s+(\d+\.\d+(?:\.\d+)?)',
            r'(\d+\.\d+(?:\.\d+)?)\s+version'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            versions.extend(matches)
        
        return list(set(versions))
    
    def generate_realistic_test_data(self, extracted_data: Dict) -> Dict:
        """Generate realistic test data based on extracted real data"""
        
        # Use extracted real data, don't invent dummy data
        test_data = {}
        
        # Use real system names if found
        if extracted_data['system_names']:
            test_data['systems'] = extracted_data['system_names']
        
        # Use real API endpoints if found
        if extracted_data['api_endpoints']:
            test_data['endpoints'] = extracted_data['api_endpoints']
        
        # Use real field names if found
        if extracted_data['field_names']:
            test_data['fields'] = extracted_data['field_names']
        
        # Use real data formats if found
        if extracted_data['data_formats']['emails']:
            # Use domain from real emails
            real_domains = [email.split('@')[1] for email in extracted_data['data_formats']['emails']]
            test_data['email_domains'] = real_domains
        
        # Use real error codes if found
        if extracted_data['error_codes']:
            test_data['error_codes'] = extracted_data['error_codes']
        
        return test_data