"""
AI-Powered Page Analysis for Test Case Scenario Generation
Analyzes document pages before extraction to improve content quality
"""

import fitz  # PyMuPDF
import os
import json
from app.ModelAdapter.azure.views import azure_adapter_view

def analyze_document_pages_with_ai(file_path, context=""):
    """
    AI-powered page analysis to filter useful content before extraction
    Now includes context validation and smart mode selection
    Returns only useful pages for test case generation
    """
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return None
    
    try:
        from .context_validator import validate_and_enhance_context, get_document_preview
        
        doc = fitz.open(file_path)
        total_pages = len(doc)
        
        # Get document preview for context validation
        doc_preview = get_document_preview(file_path)
        
        # ISOLATED EDGE CASE HANDLING: Each edge case handled independently
        from .isolated_edge_handler import isolated_handler
        
        # Check if this is an edge case that needs special handling
        is_edge_case, edge_type, safe_context = isolated_handler.should_handle_edge_case(context)
        
        if is_edge_case:
            print(f"🛡️ Edge case detected: {edge_type}")
            if edge_type in ['malicious_injection', 'oversized_context', 'random_content']:
                # For these edge cases, use universal mode with safe context
                print(f"⚠️ Using universal mode for edge case: {edge_type}")
                return analyze_document_pages_with_ai(file_path, "")
            else:
                # For other edge cases, use the safe context
                context = safe_context
                print(f"🔧 Using safe context: '{safe_context[:50]}...'")
        
        # Smart context processing for normal and handled edge cases
        from .smart_context_processor import smart_context_enhancement
        
        # Process context (now safe from edge cases)
        smart_result = smart_context_enhancement(context, doc_preview)
        enhanced_context = smart_result['enhanced_context']
        
        # Simple validation for enhanced context
        from .context_validator import validate_and_enhance_context
        context_info = validate_and_enhance_context(enhanced_context, doc_preview)
        
        # Use smart result analysis mode
        context_info['analysis_mode'] = smart_result.get('analysis_mode', 'universal')
        context_info['edge_case_handled'] = is_edge_case
        
        analysis_mode = context_info['analysis_mode']
        is_context_valid = context_info['is_valid']
        
        print(f"📄 Analyzing {total_pages} pages with AI ({analysis_mode.replace('_', ' ').title()} mode)...")
        
        if context:
            print(f"🎯 Original Context: '{context[:50]}{'...' if len(context) > 50 else ''}'")
            
            # Edge case status reporting
            if is_edge_case:
                print(f"🛡️ Edge Case: {edge_type}")
            
            if smart_result['preprocessing_applied']:
                print(f"🤖 Enhanced Context: '{enhanced_context[:50]}{'...' if len(enhanced_context) > 50 else ''}'")
            print(f"🔍 Validation: {context_info['reason']}")
            if 'relevance_score' in context_info:
                print(f"📊 Document Relevance: {context_info['relevance_score']:.2f}")
            if smart_result['ai_analysis'].get('issues'):
                print(f"⚠️ AI Issues: {', '.join(smart_result['ai_analysis']['issues'][:2])}")
        
        useful_pages_content = []
        useful_page_numbers = []
        
        # Analyze each page with AI
        for page_num in range(total_pages):
            page = doc[page_num]
            text = page.get_text()
            
            # Skip only truly empty pages (reduced threshold)
            if len(text.strip()) < 10:
                print(f"Page {page_num + 1}: ⏭️ EMPTY (< 10 chars)")
                continue
            
            # Get AI analysis for this page (smart mode selection)
            if is_context_valid and analysis_mode == 'context_aware':
                # Use enhanced context for page analysis
                ai_analysis = analyze_page_with_context_detailed(text, page_num + 1, enhanced_context)
            else:
                ai_analysis = analyze_page_usefulness_with_ai_detailed(text, page_num + 1)
            
            is_useful = ai_analysis['useful']
            
            if is_useful:
                useful_pages_content.append(text)
                useful_page_numbers.append(page_num + 1)
                print(f"Page {page_num + 1}: ✅ USEFUL")
                print(f"   Content: {ai_analysis['content_preview']}")
                print(f"   Reason: {ai_analysis['reason']}")
                print(f"   Domain: {ai_analysis.get('domain', 'Unknown')}")
                print(f"   Test Potential: {ai_analysis.get('test_potential', 'General')}")
                print(f"   Content Length: {ai_analysis.get('content_length', 0)} chars")
                if is_context_valid and 'context_relevance' in ai_analysis:
                    print(f"   Context Match: {ai_analysis['context_relevance']}")
            else:
                print(f"Page {page_num + 1}: ❌ SKIP")
                print(f"   Content: {ai_analysis['content_preview']}")
                print(f"   Reason: {ai_analysis['reason']}")
                print(f"   Domain: {ai_analysis.get('domain', 'Unknown')}")
        
        doc.close()
        
        # No global state to clean up with isolated handling
        
        print(f"📊 AI Analysis Complete: {len(useful_pages_content)}/{total_pages} pages useful")
        
        # Combine all useful page content with smart fallback
        if useful_pages_content:
            combined_content = "\n\n=== PAGE BREAK ===\n\n".join(useful_pages_content)
            return combined_content
        else:
            # Smart fallback: if context-aware mode filtered everything, try universal mode
            if is_context_valid and analysis_mode == 'context_aware':
                print("⚠️ Context-aware analysis filtered all pages, falling back to universal analysis...")
                return analyze_document_pages_with_ai(file_path, "")  # Recursive call without context
            else:
                print("⚠️ AI filtered all pages, using complete document fallback")
                doc = fitz.open(file_path)
                all_text = ""
                for page_num in range(len(doc)):
                    all_text += doc[page_num].get_text() + "\n\n"
                doc.close()
                # No global state to clean up
                return all_text
            
    except Exception as e:
        print(f"AI page analysis error: {e}")
        # Fallback: return None to use original extraction
        return None

def analyze_page_usefulness_with_ai_detailed(page_content, page_number):
    """
    UNIVERSAL AI-POWERED page analysis for ANY domain, field, or document type
    Uses full page content and AI intelligence instead of hardcoded patterns
    """
    
    # Use FULL page content (no truncation) for complete analysis
    full_content = page_content.strip()
    
    # If page is extremely long, use intelligent chunking instead of truncation
    if len(full_content) > 8000:  # Increased from 1500 to 8000
        # Take first 4000 and last 4000 chars to capture beginning and end
        content_for_analysis = full_content[:4000] + "\n\n[... MIDDLE CONTENT ...]\n\n" + full_content[-4000:]
    else:
        content_for_analysis = full_content
    
    # UNIVERSAL AI PROMPT - No domain restrictions, pure AI intelligence
    analysis_prompt = f"""
You are an expert test case analyst with deep knowledge across ALL domains and fields including:
- Software/IT (APIs, databases, web apps, mobile apps, systems integration)
- Business processes (workflows, procedures, policies, compliance)
- Healthcare (medical devices, patient care, clinical trials, regulations)
- Finance (banking, insurance, trading, risk management, compliance)
- Manufacturing (quality control, safety, production, supply chain)
- Legal (contracts, regulations, compliance, documentation)
- Education (curricula, assessments, learning management)
- Government (policies, procedures, citizen services, regulations)
- Scientific research (protocols, experiments, data analysis)
- Any other domain or field

ANALYZE THIS PAGE FOR TEST CASE GENERATION POTENTIAL:

PAGE {page_number} CONTENT:
{content_for_analysis}

USE YOUR EXPERT KNOWLEDGE TO DETERMINE:

1. TESTABILITY ANALYSIS:
   - Does this page contain any processes, procedures, requirements, or functionality that can be tested?
   - Are there any rules, validations, calculations, or behaviors described?
   - Does it specify any expected outcomes, error conditions, or success criteria?
   - Are there any user interactions, system responses, or data transformations?

2. CONTENT QUALITY ANALYSIS:
   - Is this substantive content with actionable information?
   - Does it provide specific details rather than just general statements?
   - Would a QA engineer find concrete testing scenarios from this content?

3. UNIVERSAL EXCLUSION CHECK:
   - Is this purely administrative (signatures, approvals, document control)?
   - Is this just navigation/structure (table of contents, page headers)?
   - Is this only legal boilerplate without functional content?

BASED ON YOUR ANALYSIS, DECIDE:
- USEFUL: If the page contains ANY testable content, processes, requirements, or functionality from ANY domain
- NOT_USEFUL: Only if the page is purely administrative, navigational, or legal boilerplate with no testable content

Respond in this format:
USEFUL/NOT_USEFUL
REASON: [Your expert analysis of why this page is/isn't valuable for test case generation]
CONTENT: [Key testable elements you identified on this page]
DOMAIN: [What domain/field this content appears to be from]
TEST_POTENTIAL: [What types of test cases could be generated from this content]
"""

    try:
        # Get AI response
        ai_response = azure_adapter_view(analysis_prompt)
        
        # Enhanced parsing for universal AI response
        lines = ai_response.strip().split('\n')
        
        # Extract decision with better logic
        decision_line = lines[0].strip().lower()
        is_useful = 'useful' in decision_line and 'not_useful' not in decision_line and 'not useful' not in decision_line
        
        # Extract all AI analysis components
        reason = "AI analysis completed"
        content_preview = page_content[:200].replace('\n', ' ').strip() + "..."
        domain = "Universal"
        test_potential = "General testing scenarios"
        
        for line in lines:
            line = line.strip()
            if line.startswith('REASON:'):
                reason = line.replace('REASON:', '').strip()
            elif line.startswith('CONTENT:'):
                content_preview = line.replace('CONTENT:', '').strip()
            elif line.startswith('DOMAIN:'):
                domain = line.replace('DOMAIN:', '').strip()
            elif line.startswith('TEST_POTENTIAL:'):
                test_potential = line.replace('TEST_POTENTIAL:', '').strip()
        
        return {
            'useful': is_useful,
            'reason': reason,
            'content_preview': content_preview,
            'domain': domain,
            'test_potential': test_potential,
            'raw_response': ai_response,
            'content_length': len(page_content)
        }
            
    except Exception as e:
        print(f"AI analysis error for page {page_number}: {e}")
        # Default response if AI fails
        return {
            'useful': True,
            'reason': f"AI analysis failed: {str(e)}",
            'content_preview': page_content[:100].replace('\n', ' ').strip() + "...",
            'raw_response': ''
        }

def analyze_page_with_context_detailed(page_content, page_number, context):
    """
    UNIVERSAL context-aware page analysis - works for ANY domain with user context
    """
    
    # Use full content with intelligent chunking
    full_content = page_content.strip()
    if len(full_content) > 8000:
        content_for_analysis = full_content[:4000] + "\n\n[... MIDDLE CONTENT ...]\n\n" + full_content[-4000:]
    else:
        content_for_analysis = full_content
    
    # UNIVERSAL context-aware AI prompt
    analysis_prompt = f"""
You are an expert test case analyst with comprehensive knowledge across ALL domains and fields.

USER CONTEXT: "{context}"

PAGE {page_number} CONTENT:
{content_for_analysis}

PERFORM UNIVERSAL ANALYSIS:

1. TESTABILITY ASSESSMENT:
   - Identify ANY testable elements: processes, rules, validations, behaviors, requirements
   - Look for functionality that can be verified, measured, or validated
   - Consider user interactions, system responses, data processing, calculations

2. CONTEXT RELEVANCE ANALYSIS:
   - How well does this page content relate to the user's context: "{context}"?
   - Does it contain information that would help generate test cases for the user's specific needs?
   - Consider semantic relationships, not just keyword matching

3. UNIVERSAL DOMAIN DETECTION:
   - What domain/field does this content belong to?
   - What type of testing would be most relevant?

4. INTELLIGENT DECISION:
   - USEFUL: If page has testable content AND is relevant to user context
   - USEFUL: If page has highly testable content even if context relevance is moderate
   - NOT_USEFUL: Only if page lacks testable content AND is irrelevant to context

Respond in this format:
USEFUL/NOT_USEFUL
REASON: [Your expert analysis considering testability and context relevance]
CONTENT: [Key testable elements identified]
CONTEXT_MATCH: [High/Medium/Low/None - how well this matches user context]
DOMAIN: [Detected domain/field]
TEST_POTENTIAL: [Types of test cases this could generate]
"""

    try:
        # Get AI response
        ai_response = azure_adapter_view(analysis_prompt)
        
        # Parse the structured response
        lines = ai_response.strip().split('\n')
        
        # Extract decision
        decision_line = lines[0].strip().lower()
        is_useful = 'useful' in decision_line and 'not_useful' not in decision_line and 'not useful' not in decision_line
        
        # Enhanced parsing for context-aware analysis
        reason = "Context-aware analysis completed"
        content_preview = page_content[:200].replace('\n', ' ').strip() + "..."
        context_relevance = "Unknown"
        domain = "Universal"
        test_potential = "Context-specific testing"
        
        for line in lines:
            line = line.strip()
            if line.startswith('REASON:'):
                reason = line.replace('REASON:', '').strip()
            elif line.startswith('CONTENT:'):
                content_preview = line.replace('CONTENT:', '').strip()
            elif line.startswith('CONTEXT_MATCH:'):
                context_relevance = line.replace('CONTEXT_MATCH:', '').strip()
            elif line.startswith('DOMAIN:'):
                domain = line.replace('DOMAIN:', '').strip()
            elif line.startswith('TEST_POTENTIAL:'):
                test_potential = line.replace('TEST_POTENTIAL:', '').strip()
        
        return {
            'useful': is_useful,
            'reason': reason,
            'content_preview': content_preview,
            'context_relevance': context_relevance,
            'domain': domain,
            'test_potential': test_potential,
            'raw_response': ai_response,
            'content_length': len(page_content)
        }
            
    except Exception as e:
        print(f"Context-aware AI analysis error for page {page_number}: {e}")
        # Fallback to universal analysis
        return analyze_page_usefulness_with_ai_detailed(page_content, page_number)

def analyze_page_usefulness_with_ai(page_content, page_number):
    """
    Backward compatibility wrapper
    """
    result = analyze_page_usefulness_with_ai_detailed(page_content, page_number)
    return result['useful']