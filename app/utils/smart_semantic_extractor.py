"""
Smart Semantic Context Extractor - Dynamic pattern-based extraction
"""

import re
import json
from typing import Dict, List, Set
from difflib import SequenceMatcher

class SmartSemanticExtractor:
    def __init__(self):
        self.language_patterns = {
            'en': ['english', 'en', 'eng'],
            'fr': ['french', 'fr', 'français', 'francais'],
            'de': ['german', 'de', 'deutsch'],
            'es': ['spanish', 'es', 'español', 'espanol'],
            'it': ['italian', 'it', 'italiano'],
            'pt': ['portuguese', 'pt', 'português', 'portugues'],
            'nl': ['dutch', 'nl', 'nederlands'],
            'multi': ['bilingual', 'multilingual', 'multi-language', 'multiple languages']
        }
        
        self.browser_patterns = {
            'chrome': ['chrome', 'google chrome'],
            'firefox': ['firefox', 'mozilla firefox', 'mozilla'],
            'safari': ['safari', 'apple safari'],
            'edge': ['edge', 'microsoft edge', 'ms edge'],
            'opera': ['opera'],
            'brave': ['brave'],
            'ie': ['internet explorer', 'ie', 'explorer']
        }
        
        self.test_type_patterns = {
            'ui': ['ui', 'user interface', 'frontend', 'gui'],
            'api': ['api', 'rest', 'endpoint', 'service'],
            'cookies': ['cookie', 'cookies', 'cookie banner'],
            'privacy': ['privacy', 'privacy policy', 'gdpr', 'ccpa'],
            'security': ['security', 'auth', 'authentication', 'authorization'],
            'performance': ['performance', 'load', 'stress', 'speed'],
            'accessibility': ['accessibility', 'a11y', 'wcag'],
            'validation': ['validation', 'verify', 'check', 'test']
        }
    
    def extract_semantics(self, context: str) -> Dict[str, List[str]]:
        """Extract semantic meaning from context"""
        if not context:
            return {}
        
        context_lower = context.lower().strip()
        
        semantics = {
            'languages': self._extract_languages(context_lower),
            'browsers': self._extract_browsers(context_lower),
            'test_types': self._extract_test_types(context_lower),
            'systems': self._extract_systems(context),
            'scope': self._extract_scope(context_lower)
        }
        
        # Remove empty categories
        return {k: v for k, v in semantics.items() if v}
    
    def _extract_languages(self, context: str) -> List[str]:
        """Extract language requirements"""
        found_languages = []
        
        for lang_code, patterns in self.language_patterns.items():
            for pattern in patterns:
                if pattern in context:
                    found_languages.append(lang_code.upper())
                    break
        
        # Check for language combinations
        if 'en' in [l.lower() for l in found_languages] and 'fr' in [l.lower() for l in found_languages]:
            found_languages = ['EN_FR']
        elif len(found_languages) > 2:
            found_languages = ['MULTI']
        
        return list(set(found_languages))
    
    def _extract_browsers(self, context: str) -> List[str]:
        """Extract browser requirements"""
        found_browsers = []
        
        for browser, patterns in self.browser_patterns.items():
            for pattern in patterns:
                if pattern in context:
                    found_browsers.append(browser.title())
                    break
        
        # Check for multi-browser patterns
        multi_patterns = ['mix', 'multiple', 'cross-browser', 'all browsers']
        if any(pattern in context for pattern in multi_patterns) and len(found_browsers) > 1:
            return ['MULTI_BROWSER']
        
        return found_browsers
    
    def _extract_test_types(self, context: str) -> List[str]:
        """Extract test type requirements"""
        found_types = []
        
        for test_type, patterns in self.test_type_patterns.items():
            for pattern in patterns:
                if pattern in context:
                    found_types.append(test_type)
                    break
        
        return found_types
    
    def _extract_systems(self, context: str) -> List[str]:
        """Extract system/portal names"""
        # Look for capitalized words that might be system names
        system_pattern = r'\b[A-Z][a-zA-Z0-9]*(?:\s+[A-Z][a-zA-Z0-9]*)*\b'
        potential_systems = re.findall(system_pattern, context)
        
        # Filter out common words
        common_words = {'Test', 'Generate', 'Language', 'Portals', 'Browsers', 'Validations', 'Mix', 'Match'}
        systems = [s for s in potential_systems if s not in common_words and len(s) > 2]
        
        return systems[:5]  # Limit to 5 systems
    
    def _extract_scope(self, context: str) -> List[str]:
        """Extract testing scope"""
        scope_patterns = {
            'comprehensive': ['comprehensive', 'complete', 'full', 'entire'],
            'focused': ['specific', 'targeted', 'focused', 'particular'],
            'regression': ['regression', 'existing', 'previous'],
            'smoke': ['smoke', 'basic', 'quick', 'sanity']
        }
        
        found_scope = []
        for scope, patterns in scope_patterns.items():
            if any(pattern in context for pattern in patterns):
                found_scope.append(scope)
        
        return found_scope
    
    def calculate_semantic_similarity(self, context1: str, context2: str) -> float:
        """Calculate semantic similarity between contexts"""
        if not context1 or not context2:
            return 0.0
        
        sem1 = self.extract_semantics(context1)
        sem2 = self.extract_semantics(context2)
        
        if not sem1 and not sem2:
            return 1.0
        
        total_score = 0
        category_count = 0
        
        all_categories = set(sem1.keys()) | set(sem2.keys())
        
        for category in all_categories:
            set1 = set(sem1.get(category, []))
            set2 = set(sem2.get(category, []))
            
            if not set1 and not set2:
                similarity = 1.0
            elif not set1 or not set2:
                similarity = 0.0
            else:
                # Jaccard similarity
                intersection = len(set1 & set2)
                union = len(set1 | set2)
                similarity = intersection / union if union > 0 else 0.0
            
            total_score += similarity
            category_count += 1
        
        return total_score / category_count if category_count > 0 else 0.0
    
    def normalize_context(self, context: str) -> str:
        """Normalize context for consistent processing"""
        if not context:
            return ""
        
        # Basic normalization
        normalized = context.lower().strip()
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized)
        
        # Standardize common variations
        replacements = {
            'testcases': 'test cases',
            'test-cases': 'test cases',
            '&': 'and',
            '+': 'and',
            'eng': 'english',
            'fra': 'french'
        }
        
        for old, new in replacements.items():
            normalized = normalized.replace(old, new)
        
        return normalized