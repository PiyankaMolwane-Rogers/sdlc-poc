"""
AI-Based Section Selector for Test Case Generation - FIXED VERSION
Uses LLM to intelligently select relevant sections from documents
"""

# REMOVED: Direct OpenAI import - now using APIM only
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
    
    # Process large documents in intelligent chunks
    if len(full_document_text) > 8000:
        print(f"📄 [AI_SELECTOR_DEBUG] Large document detected ({len(full_document_text)} chars) - using chunk processing")
        return _process_document_in_chunks(full_document_text, context)
    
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
        
        # Enhanced context extraction with OpenAI (with fallback)
        try:
            context_terms = _extract_context_with_openai(context, full_document_text[:1000])
            print(f"   AI-extracted terms: {context_terms[:10]}..." if len(context_terms) > 10 else f"   AI-extracted terms: {context_terms}")
        except Exception as e:
            print(f"   AI context extraction failed: {e}, using fallback")
            context_terms = _extract_context_terms(context)
            print(f"   Fallback terms: {context_terms[:10]}..." if len(context_terms) > 10 else f"   Fallback terms: {context_terms}")
        
        # Extract testable entities with enhanced analysis (with fallback)
        try:
            testable_entities = _extract_testable_entities_with_openai(context, full_document_text[:1000])
            print(f"   AI-extracted testable entities: {testable_entities[:5]}...")
        except Exception as e:
            print(f"   AI entity extraction failed: {e}, using fallback")
            testable_entities = universal_adapter.extract_testable_entities(context, full_document_text[:1000])
            print(f"   Fallback entities: {testable_entities[:5]}...")
        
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
        
        from app.ModelAdapter.azure.apim_views import apim_adapter_view
        ai_response = apim_adapter_view(prompt)
        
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

def _process_document_in_chunks(full_document_text: str, context: str) -> list:
    """Process large documents in intelligent chunks without data loss"""
    print(f"📄 [CHUNK_PROCESSING] Starting intelligent chunking for {len(full_document_text)} chars")
    
    # Split document into logical sections first
    sections = _split_document_into_sections(full_document_text)
    print(f"   Found {len(sections)} logical sections")
    
    all_relevant_sections = []
    chunk_size = 6000  # Optimal size for APIM processing
    
    # Process sections in chunks
    current_chunk = ""
    current_sections = []
    
    for section in sections:
        section_text = f"{section['heading']}\n{section['content']}"
        
        # If adding this section exceeds chunk size, process current chunk
        if len(current_chunk + section_text) > chunk_size and current_chunk:
            chunk_sections = _process_single_chunk(current_chunk, context, current_sections)
            all_relevant_sections.extend(chunk_sections)
            current_chunk = section_text
            current_sections = [section]
        else:
            current_chunk += "\n\n" + section_text
            current_sections.append(section)
    
    # Process final chunk
    if current_chunk:
        chunk_sections = _process_single_chunk(current_chunk, context, current_sections)
        all_relevant_sections.extend(chunk_sections)
    
    print(f"✅ [CHUNK_PROCESSING] Processed {len(sections)} sections, found {len(all_relevant_sections)} relevant")
    return all_relevant_sections

def _process_single_chunk(chunk_text: str, context: str, sections: list) -> list:
    """Process a single chunk with OpenAI"""
    try:
        context_terms = _extract_context_terms(context)
        
        prompt = f"""
ANALYZE DOCUMENT CHUNK FOR TEST CASE GENERATION

CONTEXT: {context}
KEY TERMS: {', '.join(context_terms[:10])}

DOCUMENT CHUNK:
{chunk_text}

TASK: Identify sections relevant for test case generation.
Return JSON: [{{"heading": "section name", "content": "relevant content", "confidence_score": 85, "test_types": ["functional"]}}]
"""
        
        from app.ModelAdapter.azure.apim_views import apim_adapter_view
        response = apim_adapter_view(prompt)
        
        parsed_sections = _parse_ai_response_enhanced(response)
        if parsed_sections:
            return parsed_sections
        
        # Fallback: return sections with relevance scoring
        relevant_sections = []
        for section in sections:
            relevance = _calculate_section_relevance(section, context_terms)
            if relevance > 50:
                section['confidence_score'] = relevance
                section['test_types'] = ['functional']
                relevant_sections.append(section)
        
        return relevant_sections
        
    except Exception as e:
        print(f"⚠️ Chunk processing error: {e}")
        return sections  # Return original sections as fallback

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

def _extract_context_with_openai(context: str, document_preview: str) -> list:
    """Extract context terms using OpenAI for better accuracy"""
    print(f"\n🤖 [AI_CONTEXT] _extract_context_with_openai() CALLED")
    print(f"   Input context length: {len(context)} chars")
    print(f"   Document preview length: {len(document_preview)} chars")
    
    try:
        prompt = f"""
Extract key testable concepts from this business context:

CONTEXT: {context}
DOCUMENT PREVIEW: {document_preview}

Extract the most important terms for test case generation:
1. Business entities (what gets tested)
2. User actions (what users do) 
3. System processes (what system does)
4. Technical components
5. Business rules

Return as comma-separated list of 15 most important terms.
"""
        
        from app.ModelAdapter.azure.apim_views import apim_adapter_view
        response = apim_adapter_view(prompt)
        
        if response:
            print(f"✅ [AI_CONTEXT] OpenAI response received: {len(response)} chars")
            # Parse comma-separated terms
            terms = [term.strip().lower() for term in response.split(',') if term.strip()]
            print(f"📋 [AI_CONTEXT] Extracted {len(terms)} terms: {terms[:5]}...")
            return terms[:15]  # Return top 15 terms
        else:
            print(f"⚠️ [AI_CONTEXT] Empty response from OpenAI")
        
    except Exception as e:
        print(f"❌ [AI_CONTEXT] OpenAI context extraction error: {e}")
    
    # Fallback to regex method
    print(f"🔄 [AI_CONTEXT] Falling back to regex method")
    fallback_terms = _extract_context_terms(context)
    print(f"📋 [AI_CONTEXT] Fallback extracted {len(fallback_terms)} terms")
    return fallback_terms

def _extract_testable_entities_with_openai(context: str, document_text: str) -> list:
    """Extract testable entities using OpenAI for better accuracy"""
    try:
        prompt = f"""
From this business context, identify specific testable entities:

CONTEXT: {context}
DOCUMENT: {document_text}

Identify:
1. User workflows that need testing
2. Business processes requiring validation
3. System integrations to verify
4. Data validations needed
5. Security controls to test

Return as comma-separated list of specific, testable items.
"""
        
        from app.ModelAdapter.azure.apim_views import apim_adapter_view
        response = apim_adapter_view(prompt)
        
        if response:
            entities = [entity.strip().lower() for entity in response.split(',') if entity.strip()]
            return entities[:10]  # Return top 10 entities
        
    except Exception as e:
        print(f"OpenAI entity extraction error: {e}")
    
    # Fallback to universal adapter
    return universal_adapter.extract_testable_entities(context, document_text)

def _create_dynamic_default_sections(context, document_text=""):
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