"""
AI Filter Analysis and Enhancement - Debug and Improve Section Selection
"""

import json
from typing import List, Dict, Any

def analyze_ai_filter_performance(full_document: str, context: str, selected_sections: List[Dict]) -> Dict[str, Any]:
    """Analyze how well AI filtering is working"""
    print(f"\n🔍 [AI_FILTER_ANALYZER] analyze_ai_filter_performance() called")
    print(f"   Document length: {len(full_document)} chars")
    print(f"   Context length: {len(context)} chars")
    print(f"   Selected sections: {len(selected_sections)}")
    
    analysis = {
        'document_stats': {
            'total_length': len(full_document),
            'total_words': len(full_document.split()),
            'total_lines': len(full_document.split('\n'))
        },
        'context_analysis': {
            'context_length': len(context),
            'context_keywords': extract_keywords(context)
        },
        'filter_performance': {
            'sections_selected': len(selected_sections),
            'selection_quality': 'unknown',
            'coverage_score': 0,
            'relevance_score': 0
        },
        'recommendations': []
    }
    
    print(f"   Document stats: {analysis['document_stats']['total_words']} words, {analysis['document_stats']['total_lines']} lines")
    print(f"   Context keywords: {analysis['context_analysis']['context_keywords'][:5]}...")
    
    if not selected_sections:
        print(f"   ❌ No sections selected - AI filter failed")
        analysis['filter_performance']['selection_quality'] = 'FAILED - No sections selected'
        analysis['recommendations'].append("AI filter failed completely - use emergency fallback")
        return analysis
    
    # Analyze section quality
    total_content_length = 0
    high_confidence_sections = 0
    technical_sections = 0
    
    for section in selected_sections:
        content = section.get('content', '')
        confidence = section.get('confidence_score', 0)
        heading = section.get('heading', '')
        
        total_content_length += len(content)
        
        if confidence > 90:
            high_confidence_sections += 1
        
        if is_technical_content(content, heading):
            technical_sections += 1
    
    # Calculate scores
    coverage_score = min(100, (total_content_length / len(full_document)) * 100)
    relevance_score = (technical_sections / len(selected_sections)) * 100 if selected_sections else 0
    
    print(f"   📊 Coverage calculation: {total_content_length}/{len(full_document)} = {coverage_score:.2f}%")
    print(f"   📊 Relevance calculation: {technical_sections}/{len(selected_sections)} = {relevance_score:.2f}%")
    print(f"   High confidence sections: {high_confidence_sections}/{len(selected_sections)}")
    
    analysis['filter_performance']['coverage_score'] = round(coverage_score, 2)
    analysis['filter_performance']['relevance_score'] = round(relevance_score, 2)
    
    # Determine quality
    if coverage_score > 70 and relevance_score > 80:
        quality = 'EXCELLENT'
    elif coverage_score > 50 and relevance_score > 60:
        quality = 'GOOD'
    elif coverage_score > 30 and relevance_score > 40:
        quality = 'FAIR'
    else:
        quality = 'POOR'
    
    analysis['filter_performance']['selection_quality'] = quality
    print(f"   🎯 Filter quality determined: {quality}")
    
    # Generate recommendations
    recommendations_added = 0
    if coverage_score < 50:
        analysis['recommendations'].append("Low coverage - AI filter may be too restrictive")
        recommendations_added += 1
    
    if relevance_score < 60:
        analysis['recommendations'].append("Low relevance - AI filter selecting non-technical content")
        recommendations_added += 1
    
    if high_confidence_sections < len(selected_sections) * 0.7:
        analysis['recommendations'].append("Many low-confidence sections - improve AI selection criteria")
        recommendations_added += 1
    
    print(f"   📝 Generated {recommendations_added} recommendations")
    print(f"   ✅ AI filter analysis completed")
    return analysis

def extract_keywords(text: str) -> List[str]:
    """Extract key technical keywords from text"""
    if not text:
        return []
    
    technical_keywords = []
    words = text.lower().split()
    
    tech_terms = [
        'api', 'endpoint', 'authentication', 'authorization', 'database',
        'security', 'validation', 'integration', 'interface', 'system',
        'service', 'application', 'user', 'data', 'process', 'workflow',
        'requirement', 'specification', 'functionality', 'feature'
    ]
    
    for word in words:
        if word in tech_terms:
            technical_keywords.append(word)
    
    return list(set(technical_keywords))

def is_technical_content(content, heading: str) -> bool:
    """Determine if content is technical and suitable for test cases"""
    
    # Handle both string and list content
    if isinstance(content, list):
        content_text = ' '.join(str(item) for item in content)
    else:
        content_text = str(content) if content else ''
    
    content_lower = content_text.lower()
    heading_lower = heading.lower()
    
    # Technical indicators
    technical_indicators = [
        'api', 'endpoint', 'authentication', 'authorization', 'validation',
        'database', 'query', 'request', 'response', 'parameter',
        'function', 'method', 'service', 'interface', 'integration',
        'security', 'encryption', 'protocol', 'format', 'specification'
    ]
    
    # Non-technical indicators
    non_technical = [
        'introduction', 'overview', 'background', 'history', 'team',
        'organization', 'budget', 'timeline', 'glossary', 'definition',
        'reference', 'appendix', 'acknowledgment'
    ]
    
    tech_score = sum(1 for indicator in technical_indicators if indicator in content_lower or indicator in heading_lower)
    non_tech_score = sum(1 for indicator in non_technical if indicator in content_lower or indicator in heading_lower)
    
    return tech_score > non_tech_score and tech_score > 0

def enhance_ai_filter_prompt(original_prompt: str, context: str, document_preview: str) -> str:
    """Enhance AI filter prompt based on analysis"""
    
    context_keywords = extract_keywords(context)
    doc_keywords = extract_keywords(document_preview[:2000])
    
    enhancement = f"""
🔍 ENHANCED FILTERING CONTEXT:
User Context Keywords: {', '.join(context_keywords[:10])}
Document Keywords: {', '.join(doc_keywords[:10])}

🎯 SPECIFIC FILTERING INSTRUCTIONS:
1. PRIORITIZE sections containing these context keywords: {', '.join(context_keywords[:5])}
2. INCLUDE sections with technical specifications and detailed requirements
3. EXCLUDE introductory, background, and reference sections
4. FOCUS on actionable, testable content with specific details
5. MINIMUM confidence threshold: 95% for inclusion

"""
    
    return enhancement + original_prompt

def debug_section_selection(sections: List[Dict], context: str) -> Dict[str, Any]:
    """Debug why certain sections were selected or rejected"""
    
    debug_info = {
        'selected_sections': [],
        'selection_reasoning': [],
        'potential_issues': []
    }
    
    for i, section in enumerate(sections):
        heading = section.get('heading', f'Section {i+1}')
        content = section.get('content', '')
        confidence = section.get('confidence_score', 0)
        reasoning = section.get('reasoning', 'No reasoning provided')
        
        section_debug = {
            'heading': heading,
            'content_length': len(content),
            'confidence': confidence,
            'reasoning': reasoning,
            'technical_score': calculate_technical_score(content, heading),
            'context_relevance': calculate_context_relevance(content, context)
        }
        
        debug_info['selected_sections'].append(section_debug)
        
        # Identify potential issues
        if confidence < 85:
            debug_info['potential_issues'].append(f"Low confidence for '{heading}': {confidence}%")
        
        if section_debug['technical_score'] < 3:
            debug_info['potential_issues'].append(f"Low technical content in '{heading}'")
        
        if section_debug['context_relevance'] < 2:
            debug_info['potential_issues'].append(f"Poor context relevance for '{heading}'")
    
    return debug_info

def calculate_technical_score(content: str, heading: str) -> int:
    """Calculate technical relevance score"""
    technical_terms = [
        'api', 'endpoint', 'authentication', 'authorization', 'validation',
        'database', 'security', 'integration', 'specification', 'requirement',
        'function', 'method', 'service', 'interface', 'protocol'
    ]
    
    content_lower = content.lower()
    heading_lower = heading.lower()
    
    score = 0
    for term in technical_terms:
        if term in content_lower:
            score += 1
        if term in heading_lower:
            score += 2  # Heading matches are more important
    
    return score

def calculate_context_relevance(content: str, context: str) -> int:
    """Calculate how relevant content is to user context"""
    if not context:
        return 1  # Neutral score if no context
    
    context_words = set(context.lower().split())
    content_words = set(content.lower().split())
    
    # Remove common words
    common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'a', 'an'}
    context_words -= common_words
    content_words -= common_words
    
    # Calculate overlap
    overlap = len(context_words.intersection(content_words))
    return overlap