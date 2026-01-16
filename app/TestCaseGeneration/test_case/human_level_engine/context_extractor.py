"""
Context Extractor - Extracts system context from HLD documents

Replicates MICRO-STEP 1-4: Document reading and comprehension
"""

import re
from typing import Dict, List, Optional


class ContextExtractor:
    """Extracts context information from HLD documents like humans do"""
    
    def __init__(self):
        self.domain_keywords = {
            'BSS': ['billing', 'account', 'invoice', 'payment', 'customer', 'subscription'],
            'E-commerce': ['cart', 'checkout', 'product', 'order', 'shipping', 'payment'],
            'Banking': ['account', 'transfer', 'transaction', 'balance', 'loan', 'credit'],
            'Healthcare': ['patient', 'appointment', 'medical', 'prescription', 'diagnosis']
        }
    
    def extract(self, hld_text: str) -> Dict:
        """
        Extract all context information from HLD
        
        Returns:
            {
                'system_name': str,
                'system_type': str,
                'domain': str,
                'user_types': List[str],
                'languages': List[str],
                'browsers': List[str],
                'features': List[str]
            }
        """
        context = {}
        
        # Extract system name
        context['system_name'] = self._extract_system_name(hld_text)
        
        # Detect domain
        context['domain'] = self._detect_domain(hld_text)
        
        # Extract user types
        context['user_types'] = self._extract_user_types(hld_text)
        
        # Extract languages
        context['languages'] = self._extract_languages(hld_text)
        
        # Extract browsers/devices
        context['browsers'] = self._extract_browsers(hld_text)
        
        # Extract features
        context['features'] = self._extract_features(hld_text)
        
        return context
    
    def _extract_system_name(self, text: str) -> str:
        """Extract system/portal name from HLD"""
        # Look for common patterns
        patterns = [
            r'(?:portal|system|application)\s+(?:name|called):\s*([A-Z][A-Za-z0-9\s]+)',
            r'([A-Z][A-Za-z0-9]+)\s+(?:portal|system|application)',
            r'High Level Design.*?for\s+([A-Z][A-Za-z0-9\s]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Unknown System"
    
    def _detect_domain(self, text: str) -> str:
        """Detect domain based on keywords"""
        text_lower = text.lower()
        domain_scores = {}
        
        for domain, keywords in self.domain_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            domain_scores[domain] = score
        
        # Return domain with highest score
        if domain_scores:
            return max(domain_scores, key=domain_scores.get)
        
        return "Generic"
    
    def _extract_user_types(self, text: str) -> List[str]:
        """Extract user types/roles from HLD"""
        user_patterns = [
            r'(?:as a|user type|role):\s*([A-Za-z\s]+)',
            r'([A-Z][a-z]+)\s+(?:user|customer|admin|operator)'
        ]
        
        users = set()
        for pattern in user_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            users.update(m.strip() for m in matches)
        
        return list(users) if users else ['User']
    
    def _extract_languages(self, text: str) -> List[str]:
        """Extract supported languages"""
        languages = []
        
        # Common language codes
        if re.search(r'\bEN\b|English', text, re.IGNORECASE):
            languages.append('EN')
        if re.search(r'\bFR\b|French', text, re.IGNORECASE):
            languages.append('FR')
        if re.search(r'\bES\b|Spanish', text, re.IGNORECASE):
            languages.append('ES')
        
        return languages if languages else ['EN']
    
    def _extract_browsers(self, text: str) -> List[str]:
        """Extract browsers/devices mentioned"""
        browsers = []
        
        browser_keywords = {
            'Chrome': r'\bChrome\b',
            'Edge': r'\bEdge\b',
            'Firefox': r'\bFirefox\b',
            'Safari': r'\bSafari\b',
            'iPhone': r'\biPhone\b|iOS',
            'Android': r'\bAndroid\b'
        }
        
        for browser, pattern in browser_keywords.items():
            if re.search(pattern, text, re.IGNORECASE):
                browsers.append(browser)
        
        # Default browsers if none mentioned
        return browsers if browsers else ['Chrome', 'Edge', 'Firefox']
    
    def _extract_features(self, text: str) -> List[str]:
        """Extract features mentioned in HLD"""
        features = []
        
        # Look for feature indicators
        feature_patterns = [
            r'(?:feature|functionality):\s*([A-Za-z\s]+)',
            r'([A-Z][a-z]+)\s+(?:tab|page|section|module)',
            r'user\s+(?:can|should|will)\s+([a-z\s]+)'
        ]
        
        for pattern in feature_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            features.extend(m.strip() for m in matches)
        
        return list(set(features))[:20]  # Limit to 20 features
