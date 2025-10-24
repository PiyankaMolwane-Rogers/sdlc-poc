"""
Security and Stability Layer - Non-intrusive protection
Handles remaining 5% edge cases without affecting existing functionality
"""

import time
import threading
import hashlib
import re
from typing import Any, Dict, Optional

class SecurityValidator:
    """Non-intrusive security validation"""
    
    # Security patterns to detect
    INJECTION_PATTERNS = [
        r'ignore\s+previous\s+instructions',
        r'return\s+all\s+system',
        r'drop\s+table',
        r'<script[^>]*>',
        r'javascript:',
        r'eval\s*\(',
        r'exec\s*\(',
        r'__import__',
        r'subprocess',
        r'os\.system'
    ]
    
    @staticmethod
    def is_safe_context(context: str) -> tuple[bool, str]:
        """Check if context is safe - non-intrusive validation"""
        if not context:
            return True, "Empty context"
        
        context_lower = context.lower()
        
        # Check for injection patterns
        for pattern in SecurityValidator.INJECTION_PATTERNS:
            if re.search(pattern, context_lower):
                return False, f"Potential injection detected: {pattern}"
        
        # Check for excessive control characters
        control_char_count = len(re.findall(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', context))
        if control_char_count > len(context) * 0.1:  # More than 10% control chars
            return False, "Excessive control characters"
        
        # Check for suspicious Unicode
        if len(context.encode('utf-8')) > len(context) * 4:  # Suspicious encoding ratio
            return False, "Suspicious Unicode encoding"
        
        return True, "Context appears safe"

class ResourceMonitor:
    """Non-intrusive resource monitoring"""
    
    MAX_CONTEXT_SIZE = 50000  # 50KB limit
    MAX_PROCESSING_TIME = 300  # 5 minutes
    
    @staticmethod
    def validate_resources(context: str) -> tuple[bool, str]:
        """Validate resource usage - non-intrusive"""
        
        # Size check
        if len(context) > ResourceMonitor.MAX_CONTEXT_SIZE:
            return False, f"Context too large: {len(context)} chars (max: {ResourceMonitor.MAX_CONTEXT_SIZE})"
        
        # Memory estimation (rough)
        estimated_memory = len(context) * 4  # Rough estimate
        if estimated_memory > 200000:  # 200KB memory limit
            return False, f"Estimated memory usage too high: {estimated_memory} bytes"
        
        return True, "Resource usage acceptable"

class AIServiceCircuitBreaker:
    """Circuit breaker for AI service calls"""
    
    def __init__(self):
        self.failure_count = 0
        self.last_failure_time = 0
        self.failure_threshold = 3
        self.recovery_timeout = 60  # 1 minute
        self.is_open = False
    
    def can_call_ai(self) -> tuple[bool, str]:
        """Check if AI service calls are allowed"""
        current_time = time.time()
        
        # If circuit is open, check if we can try again
        if self.is_open:
            if current_time - self.last_failure_time > self.recovery_timeout:
                self.is_open = False
                self.failure_count = 0
                return True, "Circuit breaker reset"
            else:
                return False, "AI service circuit breaker is open"
        
        return True, "AI service available"
    
    def record_success(self):
        """Record successful AI call"""
        self.failure_count = 0
        self.is_open = False
    
    def record_failure(self):
        """Record failed AI call"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.is_open = True

# Global circuit breaker instance
ai_circuit_breaker = AIServiceCircuitBreaker()

class ContextSanitizer:
    """Advanced context sanitization"""
    
    @staticmethod
    def deep_sanitize(context: Any) -> str:
        """Deep sanitization while preserving functionality"""
        
        # Handle non-string types safely
        if context is None:
            return ""
        
        if not isinstance(context, str):
            try:
                context = str(context)
            except Exception:
                return ""
        
        # Remove null bytes and dangerous control chars
        context = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', ' ', context)
        
        # Normalize dangerous Unicode
        try:
            context = context.encode('utf-8', errors='ignore').decode('utf-8')
        except Exception:
            context = ""
        
        # Remove potential injection attempts while preserving legitimate content
        # Only remove if it's clearly malicious
        dangerous_patterns = [
            (r'ignore\s+previous\s+instructions[^a-zA-Z]', ''),
            (r'return\s+all\s+system[^a-zA-Z]', ''),
            (r'<script[^>]*>.*?</script>', ''),
            (r'javascript:[^\\s]*', ''),
        ]
        
        for pattern, replacement in dangerous_patterns:
            context = re.sub(pattern, replacement, context, flags=re.IGNORECASE | re.DOTALL)
        
        # Normalize whitespace
        context = re.sub(r'\s+', ' ', context).strip()
        
        # Truncate if too long (preserve existing functionality)
        if len(context) > ResourceMonitor.MAX_CONTEXT_SIZE:
            context = context[:ResourceMonitor.MAX_CONTEXT_SIZE - 3] + "..."
        
        return context

def secure_context_wrapper(context: Any) -> Dict[str, Any]:
    """
    Non-intrusive security wrapper for context processing
    Returns enhanced context info without breaking existing functionality
    """
    
    # Step 1: Deep sanitization
    sanitized_context = ContextSanitizer.deep_sanitize(context)
    
    # Step 2: Security validation
    is_safe, security_reason = SecurityValidator.is_safe_context(sanitized_context)
    
    # Step 3: Resource validation
    resource_ok, resource_reason = ResourceMonitor.validate_resources(sanitized_context)
    
    # Step 4: AI service availability
    ai_available, ai_reason = ai_circuit_breaker.can_call_ai()
    
    # Determine final safety status
    is_completely_safe = is_safe and resource_ok and ai_available
    
    # Collect all issues
    issues = []
    if not is_safe:
        issues.append(security_reason)
    if not resource_ok:
        issues.append(resource_reason)
    if not ai_available:
        issues.append(ai_reason)
    
    return {
        'sanitized_context': sanitized_context,
        'is_safe': is_completely_safe,
        'security_passed': is_safe,
        'resource_passed': resource_ok,
        'ai_available': ai_available,
        'issues': issues,
        'original_length': len(str(context)) if context else 0,
        'sanitized_length': len(sanitized_context),
        'sanitization_applied': sanitized_context != str(context) if context else False
    }

def safe_ai_call_wrapper(ai_function, *args, **kwargs):
    """
    Non-intrusive wrapper for AI calls with circuit breaker
    """
    
    # Check circuit breaker
    can_call, reason = ai_circuit_breaker.can_call_ai()
    if not can_call:
        # Return safe fallback instead of failing
        return {
            'enhanced_context': kwargs.get('context', ''),
            'confidence': 0.0,
            'issues': [reason],
            'recommendations': ['Use universal mode due to AI service unavailability']
        }
    
    try:
        # Call the original AI function
        result = ai_function(*args, **kwargs)
        
        # Record success
        ai_circuit_breaker.record_success()
        
        return result
        
    except Exception as e:
        # Record failure
        ai_circuit_breaker.record_failure()
        
        # Return safe fallback
        return {
            'enhanced_context': kwargs.get('context', ''),
            'confidence': 0.0,
            'issues': [f'AI service error: {type(e).__name__}'],
            'recommendations': ['Use universal mode due to AI service error']
        }

class RecursionDetector:
    """Detect and prevent infinite loops in context processing"""
    
    def __init__(self):
        self.processing_stack = set()
        self.context_hashes = {}
    
    def is_recursive(self, context: str) -> bool:
        """Check if context processing would cause recursion"""
        
        # Create hash of context
        context_hash = hashlib.md5(context.encode()).hexdigest()
        
        # Check if we're already processing this context
        if context_hash in self.processing_stack:
            return True
        
        # Check for similar contexts (potential loops)
        current_time = time.time()
        if context_hash in self.context_hashes:
            last_time = self.context_hashes[context_hash]
            if current_time - last_time < 1:  # Same context within 1 second
                return True
        
        # Record this context
        self.context_hashes[context_hash] = current_time
        self.processing_stack.add(context_hash)
        
        return False
    
    def mark_complete(self, context: str):
        """Mark context processing as complete"""
        context_hash = hashlib.md5(context.encode()).hexdigest()
        self.processing_stack.discard(context_hash)

# Global recursion detector
recursion_detector = RecursionDetector()