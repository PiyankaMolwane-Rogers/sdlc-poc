"""
Document Sanitizer for APIM Content Filter Compliance
Removes/replaces content that triggers Azure APIM content management policy
"""

import re
from typing import Dict, List, Tuple

class DocumentSanitizer:
    """Sanitize documents to pass APIM content filter"""
    
    def __init__(self):
        self.replacements = {}  # Track what was replaced for restoration
        
    def sanitize(self, text: str) -> Tuple[str, Dict]:
        """
        Sanitize document content to pass APIM filter
        
        Returns:
            (sanitized_text, replacement_map)
        """
        original = text
        self.replacements = {}
        
        # 1. Remove project ticket IDs in brackets [RPI-3766]
        text = self._sanitize_ticket_ids(text)
        
        # 2. Sanitize project phase identifiers [Ph2], [Phase 2]
        text = self._sanitize_phase_identifiers(text)
        
        # 3. Sanitize package identifiers [Package 1]
        text = self._sanitize_package_identifiers(text)
        
        # 4. Clean up multiple brackets
        text = self._clean_brackets(text)
        
        # 5. Remove empty bracket pairs
        text = re.sub(r'\[\s*\]', '', text)
        
        # 6. Clean up extra whitespace
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        
        return text.strip(), self.replacements
    
    def _sanitize_ticket_ids(self, text: str) -> str:
        """Remove ticket IDs like [RPI-3766], [JIRA-123]"""
        pattern = r'\[([A-Z]+-\d+)\]'
        
        def replace_ticket(match):
            ticket_id = match.group(1)
            self.replacements[f'TICKET_{len(self.replacements)}'] = ticket_id
            return ''  # Remove completely
        
        return re.sub(pattern, replace_ticket, text)
    
    def _sanitize_phase_identifiers(self, text: str) -> str:
        """Sanitize phase identifiers like [Ph2], [Phase 2]"""
        patterns = [
            r'\[Ph\s*\d+\]',
            r'\[Phase\s*\d+\]',
            r'\bPh\s*\d+\b',
            r'\bPhase\s*\d+\b'
        ]
        
        for pattern in patterns:
            text = re.sub(pattern, 'Phase', text, flags=re.IGNORECASE)
        
        return text
    
    def _sanitize_package_identifiers(self, text: str) -> str:
        """Sanitize package identifiers like [Package 1]"""
        pattern = r'\[Package\s+\d+[^\]]*\]'
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        return text
    
    def _clean_brackets(self, text: str) -> str:
        """Clean up multiple consecutive brackets"""
        # Remove patterns like ][][ or ] [
        text = re.sub(r'\]\s*\[', ' ', text)
        # Remove leading/trailing brackets on lines
        text = re.sub(r'^\s*\[\s*', '', text, flags=re.MULTILINE)
        text = re.sub(r'\s*\]\s*$', '', text, flags=re.MULTILINE)
        return text
    
    def get_sanitization_report(self) -> str:
        """Get report of what was sanitized"""
        if not self.replacements:
            return "No sanitization needed"
        
        report = f"Sanitized {len(self.replacements)} items:\n"
        for key, value in self.replacements.items():
            report += f"  - {key}: {value}\n"
        return report


def sanitize_for_apim(text: str) -> str:
    """
    Quick sanitization function for APIM compliance
    
    Args:
        text: Document content to sanitize
        
    Returns:
        Sanitized text safe for APIM
    """
    sanitizer = DocumentSanitizer()
    sanitized, _ = sanitizer.sanitize(text)
    return sanitized
