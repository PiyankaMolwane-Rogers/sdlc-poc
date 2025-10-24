"""
Smart Context Processor - AI-powered context analysis and enhancement
Handles complex edge cases using AI intelligence
"""

from app.ModelAdapter.azure.views import azure_adapter_view
import re
import json

def analyze_context_with_ai(context: str) -> dict:
    """
    Use AI to analyze and enhance complex contexts
    Handles non-English, contradictions, and technical contexts
    Now with circuit breaker protection
    """
    
    if not context or len(context.strip()) < 3:
        return {
            'enhanced_context': context,
            'confidence': 0.0,
            'issues': ['Context too short'],
            'recommendations': ['Use universal mode']
        }
    
    # Use isolated AI call with per-user circuit breaker
    from .isolated_edge_handler import isolated_handler
    
    user_id = "default"  # Could be extracted from request context
    if not isolated_handler.can_use_ai_for_user(user_id):
        return {
            'enhanced_context': context,
            'confidence': 0.0,
            'issues': ['AI service temporarily unavailable for this user'],
            'recommendations': ['Use universal mode']
        }
    
    try:
        result = _analyze_context_with_ai_internal(context)
        isolated_handler.record_ai_result_for_user(True, user_id)
        return result
    except Exception as e:
        isolated_handler.record_ai_result_for_user(False, user_id)
        return {
            'enhanced_context': context,
            'confidence': 0.0,
            'issues': [f'AI analysis failed: {type(e).__name__}'],
            'recommendations': ['Use universal mode']
        }

def _analyze_context_with_ai_internal(context: str) -> dict:
    """
    Internal AI analysis function (with isolated error handling)
    """
    
    # AI prompt for context analysis
    analysis_prompt = f"""
Analyze this test context and provide structured feedback:

CONTEXT: "{context}"

Analyze for:
1. Language (English/Non-English/Mixed)
2. Clarity (Clear/Vague/Contradictory)
3. Specificity (Appropriate/Too Generic/Too Specific)
4. Technical Content (URLs, Code, Paths)
5. Testability Focus

Respond in JSON format:
{{
    "language": "english|non-english|mixed",
    "clarity": "clear|vague|contradictory", 
    "specificity": "appropriate|too-generic|too-specific",
    "technical_content": ["urls", "code", "paths", "none"],
    "testability_score": 0.0-1.0,
    "enhanced_context": "improved version of context",
    "issues": ["list of issues found"],
    "recommendations": ["list of recommendations"]
}}
"""

    # Direct AI call (with isolated error handling)
    ai_response = azure_adapter_view(analysis_prompt)
    
    # Extract JSON from response
    json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
    if json_match:
        result = json.loads(json_match.group())
        return result
    else:
        # Fallback parsing
        return parse_ai_response_fallback(ai_response, context)

def parse_ai_response_fallback(response: str, original_context: str) -> dict:
    """Fallback parser when JSON extraction fails"""
    
    response_lower = response.lower()
    
    # Detect issues
    issues = []
    if 'non-english' in response_lower or 'foreign' in response_lower:
        issues.append('Non-English content detected')
    if 'contradictory' in response_lower or 'contradiction' in response_lower:
        issues.append('Contradictory statements found')
    if 'too specific' in response_lower or 'overly specific' in response_lower:
        issues.append('Context too specific')
    if 'too generic' in response_lower or 'vague' in response_lower:
        issues.append('Context too generic')
    
    # Extract enhanced context if available
    enhanced_match = re.search(r'enhanced[^:]*:\s*["\']([^"\']+)["\']', response, re.IGNORECASE)
    enhanced_context = enhanced_match.group(1) if enhanced_match else original_context
    
    return {
        'enhanced_context': enhanced_context,
        'confidence': 0.7 if not issues else 0.3,
        'issues': issues,
        'recommendations': ['Review context quality'] if issues else ['Context appears acceptable']
    }

def smart_context_enhancement(context: str, document_preview: str = "") -> dict:
    """
    Smart context enhancement using multiple techniques
    """
    
    # Step 1: Basic preprocessing
    processed_context = preprocess_complex_context(context)
    
    # Step 2: AI analysis for complex cases
    if needs_ai_analysis(processed_context):
        ai_analysis = analyze_context_with_ai(processed_context)
        
        # Step 3: Apply AI recommendations
        if ai_analysis['confidence'] > 0.6:
            final_context = ai_analysis['enhanced_context']
            analysis_mode = determine_mode_from_ai_analysis(ai_analysis)
        else:
            final_context = processed_context
            analysis_mode = 'universal'  # Safe fallback
    else:
        # Simple context - use basic processing
        final_context = processed_context
        analysis_mode = 'context_aware' if len(final_context) > 10 else 'universal'
        ai_analysis = {'issues': [], 'recommendations': []}
    
    return {
        'enhanced_context': final_context,
        'analysis_mode': analysis_mode,
        'ai_analysis': ai_analysis,
        'preprocessing_applied': processed_context != context
    }

def preprocess_complex_context(context: str) -> str:
    """
    Advanced preprocessing for complex contexts
    """
    if not context:
        return context
    
    original_context = context
    
    # Handle URLs - extract meaningful parts
    url_pattern = r'https?://[^\s]+'
    urls = re.findall(url_pattern, context)
    for url in urls:
        # Extract domain and path keywords
        domain_parts = re.findall(r'[a-zA-Z]+', url)
        meaningful_parts = [part for part in domain_parts if len(part) > 2][:3]
        if meaningful_parts:
            context = context.replace(url, ' '.join(meaningful_parts))
    
    # Handle file paths - extract meaningful parts
    path_pattern = r'[/\\][a-zA-Z0-9_.-]+(?:[/\\][a-zA-Z0-9_.-]+)*'
    paths = re.findall(path_pattern, context)
    for path in paths:
        # Extract filename and directory names
        path_parts = re.findall(r'[a-zA-Z0-9_-]+', path)
        meaningful_parts = [part for part in path_parts if len(part) > 2][-2:]  # Last 2 parts
        if meaningful_parts:
            context = context.replace(path, ' '.join(meaningful_parts))
    
    # Handle code-like content - extract keywords
    if re.search(r'[{}()[\];]', context) and len(context) > 20:
        # Extract function names, variables
        code_keywords = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', context)
        meaningful_keywords = [kw for kw in code_keywords if len(kw) > 2 and kw.lower() not in ['function', 'return', 'true', 'false']][:5]
        if meaningful_keywords:
            context = ' '.join(meaningful_keywords)
    
    # Handle mixed languages - keep English parts
    english_words = re.findall(r'\b[a-zA-Z]+\b', context)
    if english_words and len(english_words) >= 2:
        # If we have English words, prioritize them
        non_english_ratio = (len(context) - len(' '.join(english_words))) / len(context)
        if non_english_ratio > 0.5:  # More than 50% non-English
            context = ' '.join(english_words)  # Use English parts only
    
    # Clean up result
    context = re.sub(r'\s+', ' ', context).strip()
    
    # If preprocessing destroyed too much, revert
    if len(context) < len(original_context) * 0.3:  # Lost more than 70%
        return original_context
    
    return context

def needs_ai_analysis(context: str) -> bool:
    """
    Determine if context needs AI analysis
    """
    if not context or len(context) < 10:
        return False
    
    # Check for complex patterns
    complexity_indicators = [
        re.search(r'[^\x00-\x7F]', context),  # Non-ASCII characters
        re.search(r'https?://', context),      # URLs
        re.search(r'[{}()[\];]', context),     # Code-like content
        re.search(r'\bnot\b.*\bbut\b', context, re.IGNORECASE),  # Contradictions
        len(context.split()) > 10,             # Long context
        re.search(r'[/\\][a-zA-Z]', context)   # File paths
    ]
    
    return sum(bool(indicator) for indicator in complexity_indicators) >= 2

def determine_mode_from_ai_analysis(ai_analysis: dict) -> str:
    """
    Determine analysis mode based on AI analysis
    """
    testability_score = ai_analysis.get('testability_score', 0.5)
    clarity = ai_analysis.get('clarity', 'clear')
    specificity = ai_analysis.get('specificity', 'appropriate')
    
    # High confidence conditions for context-aware mode
    if (testability_score > 0.7 and 
        clarity == 'clear' and 
        specificity == 'appropriate'):
        return 'context_aware'
    
    # Medium confidence - use context-aware with caution
    elif (testability_score > 0.5 and 
          clarity != 'contradictory' and 
          specificity != 'too-specific'):
        return 'context_aware'
    
    # Low confidence - use universal mode
    else:
        return 'universal'