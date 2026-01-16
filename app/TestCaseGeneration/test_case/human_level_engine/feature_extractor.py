"""
Feature Extractor - Extracts features from HLD like humans do

Replicates MICRO-STEP 5-8: Feature extraction and mental model building
"""

import re
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class Feature:
    """Represents a feature extracted from HLD"""
    name: str
    location: str  # Tab, page, section
    action_type: str  # VIEW, UPDATE, TOGGLE, DELETE
    fields: List[str]
    ui_elements: List[str]  # Buttons, links, etc.
    raw_text: str


class FeatureExtractor:
    """Extracts features from HLD text using human-like parsing"""
    
    def __init__(self, domain: str = 'Generic'):
        self.domain = domain
        self.domain_fields = self._load_domain_fields()
    
    def extract_features(self, hld_text: str) -> List[Feature]:
        """Extract all features from HLD text"""
        features = []
        
        # Split into sentences
        sentences = self._split_sentences(hld_text)
        
        for sentence in sentences:
            if self._is_feature_sentence(sentence):
                feature = self._parse_feature_sentence(sentence)
                if feature:
                    features.append(feature)
        
        return features
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting
        sentences = re.split(r'[.!?]\s+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 20]
    
    def _is_feature_sentence(self, sentence: str) -> bool:
        """Check if sentence describes a feature"""
        feature_indicators = [
            'user can', 'user should', 'user will', 'user must',
            'system shall', 'system will', 'system should',
            'tab', 'page', 'section', 'feature', 'functionality',
            'able to', 'allows', 'enables'
        ]
        
        sentence_lower = sentence.lower()
        return any(indicator in sentence_lower for indicator in feature_indicators)
    
    def _parse_feature_sentence(self, sentence: str) -> Feature:
        """
        Parse feature sentence word-by-word like humans do
        
        Example: "In profile TAB user should be able to see Name, Password..."
        """
        # Extract location (tab/page/section)
        location = self._extract_location(sentence)
        
        # Extract action type
        action_type = self._extract_action_type(sentence)
        
        # Extract fields
        fields = self._extract_fields(sentence)
        
        # Extract UI elements
        ui_elements = self._extract_ui_elements(sentence)
        
        # Generate feature name
        feature_name = self._generate_feature_name(location, action_type)
        
        return Feature(
            name=feature_name,
            location=location,
            action_type=action_type,
            fields=fields,
            ui_elements=ui_elements,
            raw_text=sentence
        )
    
    def _extract_location(self, sentence: str) -> str:
        """Extract location (tab/page/section)"""
        # Pattern: "In <location> TAB/PAGE/SECTION"
        patterns = [
            r'(?:in|on)\s+([A-Za-z\s]+)\s+(?:tab|page|section)',
            r'([A-Za-z\s]+)\s+(?:tab|page|section)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group(1).strip().title()
        
        return "Main Page"
    
    def _extract_action_type(self, sentence: str) -> str:
        """Extract action type from sentence"""
        sentence_lower = sentence.lower()
        
        if any(word in sentence_lower for word in ['see', 'view', 'display', 'show', 'validate']):
            return 'VIEW'
        elif any(word in sentence_lower for word in ['change', 'update', 'edit', 'modify']):
            return 'UPDATE'
        elif any(word in sentence_lower for word in ['toggle', 'switch', 'enable', 'disable']):
            return 'TOGGLE'
        elif any(word in sentence_lower for word in ['delete', 'remove']):
            return 'DELETE'
        elif any(word in sentence_lower for word in ['create', 'add', 'register']):
            return 'CREATE'
        
        return 'VIEW'  # Default
    
    def _extract_fields(self, sentence: str) -> List[str]:
        """Extract field names from sentence"""
        fields = []
        
        # Pattern: "see Name, Password, Invoice notification"
        # Look for capitalized words after action verbs
        action_verbs = ['see', 'view', 'display', 'show', 'validate', 'change', 'update']
        
        for verb in action_verbs:
            pattern = f'{verb}\\s+([A-Z][A-Za-z\\s,]+)'
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                field_text = match.group(1)
                # Split by comma
                field_list = [f.strip() for f in field_text.split(',')]
                fields.extend(field_list)
        
        # Add domain-specific fields if location matches
        location_lower = self._extract_location(sentence).lower()
        if 'profile' in location_lower and self.domain == 'BSS':
            # Add BSS profile fields
            fields.extend(self.domain_fields.get('profile', []))
        
        return list(set(fields))  # Remove duplicates
    
    def _extract_ui_elements(self, sentence: str) -> List[str]:
        """Extract UI elements (buttons, links, etc.)"""
        ui_elements = []
        
        # Look for button mentions
        button_pattern = r'([A-Za-z\s]+)\s+button'
        buttons = re.findall(button_pattern, sentence, re.IGNORECASE)
        ui_elements.extend(f"{b.strip()} button" for b in buttons)
        
        # Look for link mentions
        link_pattern = r'([A-Za-z\s]+)\s+link'
        links = re.findall(link_pattern, sentence, re.IGNORECASE)
        ui_elements.extend(f"{l.strip()} link" for l in links)
        
        return ui_elements
    
    def _generate_feature_name(self, location: str, action_type: str) -> str:
        """Generate feature name"""
        action_names = {
            'VIEW': 'Validate',
            'UPDATE': 'Update',
            'TOGGLE': 'Toggle',
            'DELETE': 'Delete',
            'CREATE': 'Create'
        }
        
        action = action_names.get(action_type, 'Test')
        return f"{action} {location}"
    
    def _load_domain_fields(self) -> Dict[str, List[str]]:
        """Load domain-specific field mappings"""
        domain_fields = {
            'BSS': {
                'profile': ['Billing address', 'Contact type', 'Billing Type', 'Billing language', 'Nick name'],
                'account': ['Account number', 'Account type', 'Account status', 'Balance'],
                'billing': ['Invoice date', 'Amount', 'Payment method', 'Due date']
            },
            'E-commerce': {
                'profile': ['Name', 'Email', 'Phone', 'Address'],
                'cart': ['Product name', 'Quantity', 'Price', 'Total'],
                'order': ['Order number', 'Order date', 'Status', 'Tracking']
            }
        }
        
        return domain_fields.get(self.domain, {})
