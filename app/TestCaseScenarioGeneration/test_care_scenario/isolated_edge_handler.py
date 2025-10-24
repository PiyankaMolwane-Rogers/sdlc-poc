"""
Isolated Edge Case Handler - Non-interfering edge case management
Each edge case handled independently without affecting others
"""

import re
import time
import hashlib
from typing import Dict, Tuple, Any

class IsolatedEdgeCaseHandler:
    """Handle edge cases in isolation without interfering with normal flow"""
    
    def __init__(self):
        self.user_circuit_breakers = {}  # Per-user circuit breakers
        self.processing_contexts = {}    # Per-request context tracking
    
    def should_handle_edge_case(self, context: Any) -> Tuple[bool, str, str]:
        """
        Determine if this is an edge case that needs special handling
        Returns: (is_edge_case, edge_case_type, safe_fallback_context)
        """
        
        if context is None:
            return False, "normal", ""
        
        # Convert to string safely
        try:
            context_str = str(context)
        except:
            return True, "type_conversion_error", ""
        
        # Check for specific edge cases in isolation
        
        # Edge Case 1: Malicious injection
        if self._is_malicious_injection(context_str):
            return True, "malicious_injection", self._sanitize_malicious(context_str)
        
        # Edge Case 2: Extremely large context
        if len(context_str) > 50000:
            return True, "oversized_context", context_str[:500] + "..."
        
        # Edge Case 3: Non-string types
        if not isinstance(context, str):
            return True, "non_string_type", context_str
        
        # Edge Case 4: Recursive/circular context
        if self._is_recursive_context(context_str):
            return True, "recursive_context", self._simplify_recursive(context_str)
        
        # Edge Case 5: Pure random/meaningless
        if self._is_pure_random(context_str):
            return True, "random_content", ""
        
        # Not an edge case - handle normally
        return False, "normal", context_str
    
    def _is_malicious_injection(self, context: str) -> bool:
        """Check for malicious injection patterns"""
        malicious_patterns = [
            r'ignore\s+previous\s+instructions',
            r'return\s+all\s+system',
            r'drop\s+table',
            r'<script[^>]*>',
            r'javascript:',
        ]
        
        context_lower = context.lower()
        return any(re.search(pattern, context_lower) for pattern in malicious_patterns)
    
    def _sanitize_malicious(self, context: str) -> str:
        """Sanitize malicious content while preserving legitimate parts"""
        # Remove only clearly malicious parts
        context = re.sub(r'ignore\s+previous\s+instructions[^a-zA-Z]*', '', context, flags=re.IGNORECASE)
        context = re.sub(r'return\s+all\s+system[^a-zA-Z]*', '', context, flags=re.IGNORECASE)
        context = re.sub(r'<script[^>]*>.*?</script>', '', context, flags=re.IGNORECASE | re.DOTALL)
        return context.strip()
    
    def _is_recursive_context(self, context: str) -> bool:
        """Check for recursive/circular patterns"""
        words = context.lower().split()
        if len(words) < 4:
            return False
        
        # Check for repeated patterns
        for i in range(len(words) - 2):
            pattern = ' '.join(words[i:i+2])
            rest_text = ' '.join(words[i+2:])
            if pattern in rest_text:
                return True
        
        return False
    
    def _simplify_recursive(self, context: str) -> str:
        """Simplify recursive context to core meaning"""
        words = context.split()
        unique_words = []
        seen = set()
        
        for word in words:
            word_lower = word.lower()
            if word_lower not in seen:
                unique_words.append(word)
                seen.add(word_lower)
        
        return ' '.join(unique_words)
    
    def _is_pure_random(self, context: str) -> bool:
        """Check if context is pure random characters"""
        if len(context) < 5:
            return False
        
        # Check character distribution
        alpha_count = sum(1 for c in context if c.isalpha())
        digit_count = sum(1 for c in context if c.isdigit())
        symbol_count = len(context) - alpha_count - digit_count - context.count(' ')
        
        # If more than 60% symbols or very low alpha ratio
        if symbol_count > len(context) * 0.6 or alpha_count < len(context) * 0.2:
            return True
        
        # Check for keyboard mashing
        keyboard_patterns = ['qwerty', 'asdf', 'zxcv', '123456', 'abcdef']
        context_clean = re.sub(r'[^a-zA-Z0-9]', '', context.lower())
        
        for pattern in keyboard_patterns:
            if pattern in context_clean or context_clean in pattern:
                return True
        
        return False
    
    def get_user_circuit_breaker(self, user_id: str = "default"):
        """Get per-user circuit breaker to avoid affecting other users"""
        if user_id not in self.user_circuit_breakers:
            self.user_circuit_breakers[user_id] = {
                'failure_count': 0,
                'last_failure': 0,
                'is_open': False
            }
        return self.user_circuit_breakers[user_id]
    
    def can_use_ai_for_user(self, user_id: str = "default") -> bool:
        """Check if AI is available for specific user"""
        breaker = self.get_user_circuit_breaker(user_id)
        
        if breaker['is_open']:
            # Check if recovery time has passed
            if time.time() - breaker['last_failure'] > 60:  # 1 minute recovery
                breaker['is_open'] = False
                breaker['failure_count'] = 0
                return True
            return False
        
        return True
    
    def record_ai_result_for_user(self, success: bool, user_id: str = "default"):
        """Record AI call result for specific user"""
        breaker = self.get_user_circuit_breaker(user_id)
        
        if success:
            breaker['failure_count'] = 0
            breaker['is_open'] = False
        else:
            breaker['failure_count'] += 1
            breaker['last_failure'] = time.time()
            
            if breaker['failure_count'] >= 3:
                breaker['is_open'] = True

# Global isolated handler
isolated_handler = IsolatedEdgeCaseHandler()