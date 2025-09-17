"""
Performance optimization utilities for dynamic test case generation
"""
import hashlib
import json
import time
from functools import lru_cache

class PerformanceOptimizer:
    def __init__(self):
        self.context_cache = {}
        self.section_cache = {}
        
    def get_context_hash(self, context, document_preview):
        """Generate hash for context + document combination"""
        content = f"{context[:500]}{document_preview[:500]}"
        return hashlib.md5(content.encode()).hexdigest()[:8]
    
    @lru_cache(maxsize=100)
    def cached_context_extraction(self, context_hash, context):
        """Cache context term extraction results"""
        from .dynamic_helpers import _extract_context_terms
        return _extract_context_terms(context)
    
    def should_use_light_mode(self, document_size, context_length, sections_count):
        """Intelligently decide processing mode"""
        complexity_score = 0
        
        # Document size factor
        if document_size > 50000:
            complexity_score += 3
        elif document_size > 20000:
            complexity_score += 2
        elif document_size > 5000:
            complexity_score += 1
            
        # Context complexity
        if context_length > 2000:
            complexity_score += 2
        elif context_length > 1000:
            complexity_score += 1
            
        # Section count
        if sections_count > 5:
            complexity_score += 2
        elif sections_count > 3:
            complexity_score += 1
            
        # Use light mode if complexity is high
        return complexity_score >= 4
    
    def optimize_section_processing(self, sections, max_sections=5):
        """Optimize section selection for performance"""
        if len(sections) <= max_sections:
            return sections
            
        # Sort by relevance/confidence and take top sections
        sorted_sections = sorted(
            sections, 
            key=lambda x: (
                x.get('relevance_score', 0) * 2 + 
                x.get('confidence_score', 0)
            ), 
            reverse=True
        )
        
        return sorted_sections[:max_sections]
    
    def estimate_processing_time(self, sections_count, avg_section_size):
        """Estimate processing time to avoid timeouts"""
        base_time = 10  # Base overhead
        section_time = sections_count * 15  # ~15s per section
        size_factor = min(avg_section_size / 1000, 2)  # Size impact
        
        estimated = base_time + (section_time * size_factor)
        return min(estimated, 110)  # Cap at 110s (10s buffer)

# Global optimizer instance
optimizer = PerformanceOptimizer()