"""
Performance Optimizer for Test Case Generation
"""
import hashlib
import time

class PerformanceOptimizer:
    def __init__(self):
        self.cache = {}
        
    def get_context_hash(self, context, document_preview):
        """Generate hash for caching"""
        combined = f"{context}_{document_preview}"
        return hashlib.md5(combined.encode()).hexdigest()
    
    def cached_context_extraction(self, context_hash, context):
        """Cache context extraction results"""
        if context_hash in self.cache:
            return self.cache[context_hash]
        
        # Fallback to basic extraction
        from .dynamic_helpers import _extract_context_terms
        terms = _extract_context_terms(context)
        self.cache[context_hash] = terms
        return terms
    
    def optimize_section_processing(self, sections, max_sections=5):
        """Optimize section processing"""
        if not sections:
            return []
        
        # Sort by confidence score and return top sections
        sorted_sections = sorted(sections, 
                               key=lambda x: x.get('confidence_score', 0), 
                               reverse=True)
        return sorted_sections[:max_sections]

# Global optimizer instance
optimizer = PerformanceOptimizer()