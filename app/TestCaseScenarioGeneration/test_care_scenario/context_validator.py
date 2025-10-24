"""
Context Validation and Enhancement for AI Page Analysis
Handles edge cases and improves context quality
"""

import re
from typing import Dict, Tuple

def validate_and_enhance_context(context, document_preview: str = "") -> Dict:
    """
    Validate context and determine best analysis approach
    Returns enhanced context info with recommendations
    """
    
    # Handle non-string types
    if context is None:
        return {
            'is_valid': False,
            'analysis_mode': 'universal',
            'enhanced_context': '',
            'reason': 'No context provided'
        }
    
    # Convert non-string types to string
    if not isinstance(context, str):
        try:
            context = str(context)
        except Exception:
            return {
                'is_valid': False,
                'analysis_mode': 'universal', 
                'enhanced_context': '',
                'reason': 'Context type conversion failed'
            }
    
    # Sanitize and normalize context
    context = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', context)  # Remove control chars
    context = re.sub(r'\s+', ' ', context)  # Normalize whitespace
    if len(context) > 500:
        context = context[:500] + "..."  # Limit length
    context = context.strip()
    
    # 1. Check minimum length
    if len(context) < 3:
        return {
            'is_valid': False,
            'analysis_mode': 'universal',
            'enhanced_context': context,
            'reason': 'Context too short'
        }
    
    # 2. Check for random/meaningless content
    if is_meaningless_context(context):
        return {
            'is_valid': False,
            'analysis_mode': 'universal',
            'enhanced_context': context,
            'reason': 'Context appears to be random or meaningless'
        }
    
    # 3. Check for generic contexts
    if is_generic_context(context):
        return {
            'is_valid': False,
            'analysis_mode': 'universal',
            'enhanced_context': context,
            'reason': 'Context is too generic for focused analysis'
        }
    
    # 4. Check context relevance to document (if preview available)
    relevance_score = 0
    if document_preview:
        relevance_score = calculate_context_relevance(context, document_preview)
    
    # 5. Determine final analysis mode
    if relevance_score < 0.2 and document_preview:  # Very low relevance
        return {
            'is_valid': False,
            'analysis_mode': 'universal',
            'enhanced_context': context,
            'reason': f'Context not relevant to document content (relevance: {relevance_score:.2f})',
            'relevance_score': relevance_score
        }
    
    # 6. Valid context - use context-aware mode
    return {
        'is_valid': True,
        'analysis_mode': 'context_aware',
        'enhanced_context': context,
        'reason': 'Valid context for focused analysis',
        'relevance_score': relevance_score
    }

def is_meaningless_context(context: str) -> bool:
    """Check if context is random symbols, numbers, or meaningless"""
    
    # Check for mostly symbols/numbers
    symbol_ratio = len(re.findall(r'[^a-zA-Z\s]', context)) / len(context)
    if symbol_ratio > 0.5:  # More than 50% symbols/numbers
        return True
    
    # Check for repeated characters
    if len(set(context.lower().replace(' ', ''))) < 3:  # Less than 3 unique chars
        return True
    
    # Check for keyboard mashing patterns
    keyboard_patterns = ['qwerty', 'asdf', '123456', 'abcdef', 'aaaa', 'bbbb']
    context_lower = context.lower().replace(' ', '')
    for pattern in keyboard_patterns:
        if pattern in context_lower or context_lower in pattern:
            return True
    
    return False

def is_generic_context(context: str) -> bool:
    """Check if context is too generic to be useful"""
    
    context_lower = context.lower().strip()
    
    # Generic phrases that don't provide specific guidance
    generic_phrases = [
        'generate', 'create', 'make', 'build', 'develop',
        'test', 'testing', 'test cases', 'test scenarios',
        'generate test cases', 'create test cases', 'make test cases',
        'write tests', 'build tests', 'develop tests',
        'quality', 'good', 'best', 'better', 'improve',
        'check', 'verify', 'validate', 'ensure',
        'everything', 'all', 'complete', 'full', 'entire',
        'system', 'application', 'software', 'code',
        'functionality', 'features', 'requirements'
    ]
    
    # Check if context is exactly a generic phrase
    if context_lower in generic_phrases:
        return True
    
    # Check if context is only generic words
    words = context_lower.split()
    if len(words) <= 3 and all(word in generic_phrases for word in words):
        return True
    
    return False

def calculate_context_relevance(context: str, document_preview: str) -> float:
    """Calculate how relevant context is to document content"""
    
    if not context or not document_preview:
        return 0.0
    
    context_words = set(context.lower().split())
    doc_words = set(document_preview.lower().split())
    
    # Remove common stop words
    stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must'}
    
    context_words = context_words - stop_words
    doc_words = doc_words - stop_words
    
    if not context_words:
        return 0.0
    
    # Calculate overlap
    overlap = len(context_words.intersection(doc_words))
    relevance = overlap / len(context_words)
    
    return min(relevance, 1.0)

def get_document_preview(file_path: str) -> str:
    """Get a preview of document content for relevance checking"""
    try:
        import fitz
        doc = fitz.open(file_path)
        
        # Get text from first few pages
        preview_text = ""
        for page_num in range(min(3, len(doc))):  # First 3 pages
            page_text = doc[page_num].get_text()
            preview_text += page_text + " "
            
            if len(preview_text) > 2000:  # Limit preview size
                break
        
        doc.close()
        return preview_text[:2000]  # Return first 2000 chars
        
    except Exception:
        return ""