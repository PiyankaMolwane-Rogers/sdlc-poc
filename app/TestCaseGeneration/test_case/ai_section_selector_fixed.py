"""
AI-Based Section Selector for Test Case Generation - FIXED VERSION
Uses LLM to intelligently select relevant sections from documents
"""

from app.ModelAdapter.azure.views import azure_adapter_view
import json
import re
from .dynamic_helpers import _extract_context_terms, _split_document_into_sections, _calculate_section_relevance, _validate_sections_against_context, _generate_dynamic_prompt
from .performance_optimizer import optimizer
from .universal_adapter import universal_adapter

def ai_select_relevant_sections(full_document_text: str, context: str = "") -> list:
    """Dynamic AI section selector with comprehensive debugging"""
    
    print(f"\n🔍 [AI_SELECTOR_DEBUG] Starting AI section selection")
    print(f"   Document length: {len(full_document_text)} chars")
    print(f"   Context length: {len(context)} chars")
    print(f"   Context preview: {context[:100]}...")
    
    if not full_document_text or len(full_document_text.strip()) < 10:
        print("❌ [AI_SELECTOR_DEBUG] No document content - creating dynamic default sections")
        return _create_dynamic_default_sections(context, full_document_text)
    
    # Truncate large documents
    if len(full_document_text) > 8000:
        print(f"✂️ [AI_SELECTOR_DEBUG] Truncating document from {len(full_document_text)} to 8000 chars")
        full_document_text = full_document_text[:8000] + "... [content truncated]"
    
    try:
        import time
        import random
        
        # Create unique prompt to avoid cache
        unique_id = f"{int(time.time())}_{random.randint(1000,9999)}"
        
        # Universal domain analysis and context extraction
        print(f"🔍 [AI_SELECTOR_DEBUG] Analyzing domain and extracting context terms...")
        
        # Detect domain automatically
        domain, domain_scores = universal_adapter.analyze_context_domain(context, full_document_text)
        print(f"   Detected domain: {domain} (scores: {domain_scores})")
        
        # Optimized context extraction with caching
        context_hash = optimizer.get_context_hash(context, full_document_text[:500])
        context_terms = optimizer.cached_context_extraction(context_hash, context)
        print(f"   Extracted terms: {context_terms[:10]}..." if len(context_terms) > 10 else f"   Extracted terms: {context_terms}")
        
        # Extract testable entities
        testable_entities = universal_adapter.extract_testable_entities(context, full_document_text[:1000])
        print(f"   Testable entities: {testable_entities[:5]}...")
        
        prompt = f"""
DYNAMIC DOCUMENT ANALYSIS REQUEST #{unique_id}

CONTEXT: {context}

KEY TERMS FROM CONTEXT: {', '.join(context_terms)}

DOCUMENT CONTENT:
{full_document_text}

TASK: Analyze the document and identify sections that are RELEVANT to the context.

RULES:
1. ONLY select sections that contain information related to the context terms
2. DO NOT create sections that don't exist in the document
3. DO NOT use hardcoded assumptions about domains or portals
4. Base selections ONLY on actual document content that matches the context
5. If document content doesn't match context, return fewer but relevant sections

Return sections in JSON format:
[{{"heading": "Actual Section Name from Document", "content": "Relevant content from document", "confidence_score": 90, "relevance_reason": "Why this section matches the context"}}]
"""
        
        print(f"🤖 [AI_SELECTOR_DEBUG] Sending dynamic analysis request #{unique_id}")
        print(f"   Prompt length: {len(prompt)} chars")
        
        ai_response = azure_adapter_view(prompt)
        
        print(f"📝 [AI_SELECTOR_DEBUG] AI Response received")
        print(f"   Response length: {len(ai_response) if ai_response else 0} chars")
        print(f"   Response preview: {ai_response[:200] if ai_response else 'None'}...")
        
        if ai_response and len(ai_response) > 50 and "I need the document" not in ai_response:
            print(f"🔍 [AI_SELECTOR_DEBUG] Parsing AI response...")
            sections = _parse_ai_response_enhanced(ai_response)
            print(f"   Parsed sections count: {len(sections) if sections else 0}")
            
            if sections:
                print(f"🔍 [AI_SELECTOR_DEBUG] Validating sections against context...")
                # Validate sections against context
                validated_sections = _validate_sections_against_context(sections, context, context_terms)
                print(f"   Validated sections count: {len(validated_sections)}")
                
                if validated_sections:
                    # Performance optimization - limit sections if needed
                    optimized_sections = optimizer.optimize_section_processing(validated_sections)
                    print(f"✅ [AI_SELECTOR_DEBUG] AI extracted {len(optimized_sections)} optimized sections")
                    for i, section in enumerate(optimized_sections):
                        relevance = section.get('relevance_score', 0)
                        confidence = section.get('confidence_score', 0)
                        print(f"     Section {i+1}: {section.get('heading', 'No heading')} (R:{relevance}, C:{confidence})")
                    return optimized_sections
                else:
                    print(f"❌ [AI_SELECTOR_DEBUG] No sections passed validation")
            else:
                print(f"❌ [AI_SELECTOR_DEBUG] Failed to parse AI response")
        else:
            print(f"❌ [AI_SELECTOR_DEBUG] AI response invalid or too short")
        
        print("🔄 [AI_SELECTOR_DEBUG] AI failed, using dynamic intelligent parsing...")
        return _dynamic_intelligent_parsing(full_document_text, context)
        
    except Exception as e:
        print(f"❌ [AI_SELECTOR_DEBUG] Exception occurred: {type(e).__name__}: {e}")
        import traceback
        print(f"   Traceback: {traceback.format_exc()}")
        return _dynamic_intelligent_parsing(full_document_text, context)

def _create_universal_default_sections(context, document_text=""):
    """Create universal default sections that work for any domain"""
    # Analyze domain and extract entities
    domain, _ = universal_adapter.analyze_context_domain(context, document_text)
    testable_entities = universal_adapter.extract_testable_entities(context, document_text)
    
    sections = []
    
    # Generate universal test scenarios
    scenarios = universal_adapter.generate_universal_test_scenarios(domain, testable_entities, context)
    
    # Create sections from scenarios
    for i, scenario in enumerate(scenarios[:3]):  # Top 3 scenarios
        sections.append({
            'heading': f'{scenario["entity"].title()} {scenario["pattern"].split(" ")[0]} Testing',
            'content': f'{scenario["scenario"]}. Domain: {domain}. Context: {context[:200]}...',
            'confidence_score': 85,
            'reasoning': f'Universal {domain} domain section for {scenario["entity"]}',
            'domain': domain,
            'entity': scenario['entity']
        })
    
    # Fallback if no scenarios generated
    if not sections:
        sections.append({
            'heading': f'{domain.title()} Functional Testing',
            'content': f'Generate test cases for {domain} domain based on provided requirements. Context: {context}',
            'confidence_score': 80,
            'reasoning': f'Generic {domain} domain section'
        })
    
    return sections

    """Legacy fallback - use universal version instead"""
    return _create_universal_default_sections(context, document_text)

def _dynamic_intelligent_parsing(document_text, context):
    """Dynamic intelligent parsing based on actual document content and context"""
    
    context_terms = _extract_context_terms(context)
    sections = []
    
    # Split document into potential sections
    doc_sections = _split_document_into_sections(document_text)
    
    # Analyze each document section for relevance to context
    for doc_section in doc_sections:
        relevance_score = _calculate_section_relevance(doc_section, context_terms)
        
        if relevance_score > 60:  # Only include relevant sections
            sections.append({
                'heading': doc_section['heading'],
                'content': doc_section['content'][:1000],  # Limit content
                'confidence_score': relevance_score,
                'reasoning': f'Document section relevant to context terms: {", ".join(context_terms[:3])}'
            })
    
    # If no relevant sections found, create universal context-based sections
    if not sections:
        print(f"🔄 [AI_SELECTOR_DEBUG] Creating universal default sections")
        sections = _create_universal_default_sections(context, document_text)
    
    # Performance optimization
    optimized_sections = optimizer.optimize_section_processing(sections, max_sections=5)
    return optimized_sections

def _parse_ai_response_enhanced(response):
    """Enhanced AI response parsing"""
    import json
    import re
    
    try:
        # Clean response
        cleaned = response.strip()
        if cleaned.startswith('```json'):
            cleaned = cleaned[7:]
        if cleaned.endswith('```'):
            cleaned = cleaned[:-3]
        
        # Try direct JSON parse
        if cleaned.startswith('['):
            return json.loads(cleaned)
        
        # Extract JSON array
        json_match = re.search(r'\[.*?\]', response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
            
    except Exception as e:
        print(f"JSON parse error: {e}")
    
    return []

def convert_ai_sections_to_standard_format(ai_sections: list) -> list:
    """
    Convert AI-selected sections to standard format expected by existing code
    """
    standard_sections = []
    
    for section in ai_sections:
        if isinstance(section, dict) and 'heading' in section and 'content' in section:
            # Split content into paragraphs
            content = section.get('content', '')
            paragraphs = [p.strip() for p in content.split('\n') if p.strip()]
            
            # Add metadata for debugging
            heading = section.get('heading', 'Unknown Section')
            confidence = section.get('confidence_score', 0)
            reasoning = section.get('reasoning', 'AI selected')
            
            print(f"✅ Including section: {heading} (confidence: {confidence}%) - {reasoning}")
            
            standard_sections.append({
                'heading': heading,
                'paragraphs': paragraphs if paragraphs else [content],
                'ai_metadata': {
                    'confidence_score': confidence,
                    'reasoning': reasoning,
                    'test_types': section.get('test_types', []),
                    'priority': section.get('priority', 'medium')
                }
            })
    
    return standard_sections