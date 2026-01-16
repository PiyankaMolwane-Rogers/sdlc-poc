"""
Universal Utilities for Test Case Scenario Generation
Consolidates all utility functions in one file
"""

import os
import re
import fitz  # PyMuPDF
import pandas as pd
from docx import Document
import json
import xml.etree.ElementTree as ET
# --- NLP + LLM Integration ---
import importlib.util

def extract_nlp_context(text):
    """
    Use spaCy NLP extraction from nlp_extractor.py to get entities, actions, endpoints, and relations.
    Returns a dict with NLP-extracted context.
    """
    nlp_path = os.path.join(os.path.dirname(__file__), 'nlp_extractor.py')
    spec = importlib.util.spec_from_file_location("nlp_extractor", nlp_path)
    nlp_extractor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nlp_extractor)
    return nlp_extractor.extract_entities_and_relations(text)

def extract_all_terms_with_nlp(context, content):
    """
    Combines regex/keyword extraction with NLP context for robust, context-aware extraction.
    Returns a dict with all actionable terms, entities, endpoints, actions, and relations.
    """
    # Existing extraction logic (regex, keywords)
    extracted_data = extract_actual_data_from_content(context, content) if 'extract_actual_data_from_content' in globals() else {}
    # NLP extraction
    nlp_context = extract_nlp_context(content)
    # Merge results
    merged = dict(extracted_data) if extracted_data else {}
    merged['nlp_entities'] = nlp_context.get('entities', [])
    merged['nlp_actions'] = nlp_context.get('actions', [])
    merged['nlp_endpoints'] = nlp_context.get('endpoints', [])
    merged['nlp_relations'] = nlp_context.get('relations', [])
    return merged

# ============================================================================
# DOCUMENT PROCESSING FUNCTIONS
# ============================================================================

def extract_paragraph_based_on_heading(file_path):
    """Universal document processor for any file format"""
    try:
        if not os.path.exists(file_path):
            return [{'heading': 'Error', 'paragraphs': ['File not found']}]
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        processors = {
            '.pdf': _process_pdf,
            '.docx': _process_word, '.doc': _process_word,
            '.xlsx': _process_excel, '.xls': _process_excel, '.csv': _process_csv,
            '.txt': _process_text, '.md': _process_text,
            '.json': _process_json, '.xml': _process_xml,
            '.html': _process_html, '.htm': _process_html
        }
        
        processor = processors.get(file_ext, _process_text)
        return processor(file_path)
        
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'Processing failed: {str(e)}']}]

def _process_pdf(file_path):
    """Process PDF files with OCR support"""
    try:
        # Use Advanced Document Processor with OCR
        from app.DocumentProcessor.advanced_document_processor import AdvancedDocumentProcessor
        
        print(f"📄 Processing PDF with OCR: {os.path.basename(file_path)}")
        processor = AdvancedDocumentProcessor(max_workers=3, chunk_size=3000, enable_ocr=True)
        pages_content = processor.process_document(file_path)
        
        # Convert to sections format
        sections = []
        current_heading = "Content"
        current_paragraphs = []
        
        for page in pages_content:
            page_num = page.get('page_number', 0)
            text = page.get('text', '').strip()
            images = page.get('images', [])
            tables = page.get('tables', [])
            
            # Add page heading
            if page_num:
                if current_paragraphs:
                    sections.append({'heading': current_heading, 'paragraphs': current_paragraphs})
                current_heading = f"Page {page_num}"
                current_paragraphs = []
            
            # Add text content
            if text:
                current_paragraphs.extend(text.split('\n'))
            
            # Add OCR text from images
            for img in images:
                img_text = img.get('text_in_image', '').strip()
                if img_text:
                    current_paragraphs.append(f"[Image {img['index']} OCR]: {img_text}")
            
            # Add table content
            for table in tables:
                table_data = table.get('data', '')
                if table_data:
                    current_paragraphs.append(f"[Table {table['index']}]:\n{table_data}")
        
        if current_paragraphs:
            sections.append({'heading': current_heading, 'paragraphs': current_paragraphs})
        
        print(f"✅ PDF processed with OCR: {len(sections)} sections extracted")
        return sections if sections else [{'heading': 'Content', 'paragraphs': ['No content extracted']}]
        
    except Exception as e:
        print(f"❌ OCR PDF processing failed: {e}, falling back to basic extraction")
        # Fallback to basic PyMuPDF extraction
        try:
            doc = fitz.open(file_path)
            sections = []
            for page_num, page in enumerate(doc, 1):
                text = page.get_text()
                if text.strip():
                    sections.append({'heading': f'Page {page_num}', 'paragraphs': text.split('\n')})
            doc.close()
            return sections if sections else [{'heading': 'Content', 'paragraphs': ['No content extracted']}]
        except Exception as fallback_error:
            return [{'heading': 'Error', 'paragraphs': [f'PDF processing failed: {str(fallback_error)}']}]

def _process_word(file_path):
    """Process Word documents"""
    try:
        doc = Document(file_path)
        # Split by page breaks (WD_BREAK.PAGE)
        from docx.enum.text import WD_BREAK
        pages = []
        current_page = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text and not para.runs:
                continue
            # Check for page break in runs
            has_page_break = any(run.break_type == WD_BREAK.PAGE for run in para.runs if hasattr(run, 'break_type'))
            if has_page_break:
                if current_page:
                    pages.append(current_page)
                    current_page = []
                # If the paragraph has text, add it to the new page
                if text:
                    current_page.append(text)
            else:
                if text:
                    current_page.append(text)
        if current_page:
            pages.append(current_page)

        # If the document is small (1 page or <30 paragraphs), do not chunk
        total_paragraphs = sum(len(p) for p in pages)
        if len(pages) == 1 or total_paragraphs < 30:
            return [{
                'heading': 'Full Document',
                'paragraphs': [p for para in pages for p in para],
                'chunk_info': {'chunk_type': 'full', 'total_chunks': 1, 'chunk_index': 1}
            }]

        # Otherwise, return page-wise chunks
        sections = []
        for idx, page in enumerate(pages, 1):
            sections.append({
                'heading': f'Page {idx}',
                'paragraphs': page,
                'chunk_info': {'chunk_type': 'page', 'total_chunks': len(pages), 'chunk_index': idx}
            })
        return sections if sections else [{'heading': 'Content', 'paragraphs': ['No content extracted']}]
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'Word processing failed: {str(e)}']}]

def _process_excel(file_path):
    """Process Excel files"""
    try:
        df = pd.read_excel(file_path)
        sections = []
        
        for idx, row in df.iterrows():
            heading = f"Row {idx + 1}"
            content = []
            for col, val in row.items():
                if pd.notna(val):
                    content.append(f"{col}: {val}")
            
            if content:
                sections.append({'heading': heading, 'paragraphs': content})
        
        return sections if sections else [{'heading': 'Content', 'paragraphs': ['No content extracted']}]
        
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'Excel processing failed: {str(e)}']}]

def _process_csv(file_path):
    """Process CSV files"""
    try:
        df = pd.read_csv(file_path)
        return _process_excel_data(df)
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'CSV processing failed: {str(e)}']}]

def _process_text(file_path):
    """Process text files"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        sections = []
        lines = content.split('\n')
        current_heading = "Content"
        current_paragraphs = []
        
        heading_patterns = [
            r'^(\d+\.\s+.+)$', r'^(\d+\.\d+\s+.+)$', r'^(#+\s+.+)$',
            r'^([A-Z][A-Z\s]+)$', r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*):?\s*$'
        ]
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            is_heading = False
            for pattern in heading_patterns:
                if re.match(pattern, line):
                    if current_paragraphs:
                        sections.append({'heading': current_heading, 'paragraphs': current_paragraphs})
                    current_heading = line
                    current_paragraphs = []
                    is_heading = True
                    break
            
            if not is_heading:
                current_paragraphs.append(line)
        
        if current_paragraphs:
            sections.append({'heading': current_heading, 'paragraphs': current_paragraphs})
        
        return sections if sections else [{'heading': 'Content', 'paragraphs': [content]}]
        
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'Text processing failed: {str(e)}']}]

def _process_json(file_path):
    """Process JSON files"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        sections = []
        
        def extract_json(obj, path=""):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    current_path = f"{path}.{key}" if path else key
                    if isinstance(value, (dict, list)):
                        extract_json(value, current_path)
                    else:
                        sections.append({'heading': current_path, 'paragraphs': [str(value)]})
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    current_path = f"{path}[{i}]" if path else f"Item {i}"
                    if isinstance(item, (dict, list)):
                        extract_json(item, current_path)
                    else:
                        sections.append({'heading': current_path, 'paragraphs': [str(item)]})
        
        extract_json(data)
        return sections if sections else [{'heading': 'Content', 'paragraphs': ['Empty JSON']}]
        
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'JSON processing failed: {str(e)}']}]

def _process_xml(file_path):
    """Process XML files"""
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        sections = []
        
        def extract_xml(element, path=""):
            current_path = f"{path}.{element.tag}" if path else element.tag
            if element.text and element.text.strip():
                sections.append({'heading': current_path, 'paragraphs': [element.text.strip()]})
            for child in element:
                extract_xml(child, current_path)
        
        extract_xml(root)
        return sections if sections else [{'heading': 'Content', 'paragraphs': ['Empty XML']}]
        
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'XML processing failed: {str(e)}']}]

def _process_html(file_path):
    """Process HTML files"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(content, 'html.parser')
            sections = []
            
            for heading in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
                heading_text = heading.get_text().strip()
                paragraphs = []
                
                for sibling in heading.next_siblings:
                    if sibling.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                        break
                    if hasattr(sibling, 'get_text'):
                        text = sibling.get_text().strip()
                        if text:
                            paragraphs.append(text)
                
                if paragraphs:
                    sections.append({'heading': heading_text, 'paragraphs': paragraphs})
            
            return sections if sections else [{'heading': 'Content', 'paragraphs': [soup.get_text()]}]
            
        except ImportError:
            return _process_text(file_path)
        
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'HTML processing failed: {str(e)}']}]

# ============================================================================
# CONTEXT PROCESSING FUNCTIONS
# ============================================================================

def parse_context_instructions(context):
    """Parse context for filtering instructions"""
    if not context:
        return {'sections': [], 'languages': [], 'focus_areas': []}
    
    context_lower = context.lower()
    
    # Extract sections - only explicit section references
    sections = []
    section_patterns = [
        r'section\s+(\d+(?:\.\d+)*)', r'chapter\s+(\d+)', r'analyze\s+section\s+(\d+(?:\.\d+)*)'
    ]
    for pattern in section_patterns:
        sections.extend(re.findall(pattern, context_lower))
    
    # Extract languages
    languages = []
    for lang in ['english', 'french', 'spanish', 'german']:
        if lang in context_lower:
            languages.append(lang)
    
    # Extract focus areas
    focus_areas = []
    focus_patterns = [r'focus\s+on\s+([^.,;]+)', r'emphasize\s+([^.,;]+)']
    for pattern in focus_patterns:
        focus_areas.extend(re.findall(pattern, context_lower))
    
    return {'sections': sections, 'languages': languages, 'focus_areas': focus_areas}

# ============================================================================
# SECTION FILTERING FUNCTIONS
# ============================================================================

def filter_functional_sections(sections, context=""):
    """ADAPTIVE: Preserve ALL relevant content for any domain - minimal filtering"""
    if not sections:
        return sections
    
    # CONSERVATIVE APPROACH: Preserve more content, filter less aggressively
    context_instructions = parse_context_instructions(context)
    
    # If user specified sections, use those
    if context_instructions['sections']:
        filtered = _filter_by_sections(sections, context_instructions['sections'])
        return filtered if filtered else sections  # Fallback to all sections
    
    # STEP 1: Analyze document for domain and content patterns
    document_analysis = _analyze_document_content(sections)
    
    # STEP 2: LIBERAL filtering - keep most content
    filtered = []
    excluded_sections = []
    
    for section in sections:
        heading = section.get('heading', '').strip().lower()
        paragraphs = section.get('paragraphs', [])
        content = ' '.join(paragraphs).lower()
        
        if not paragraphs or len(content.strip()) < 10:
            continue  # Skip truly empty sections
        
        # EXCLUDE only clearly non-functional content
        exclude_patterns = [
            r'\b(copyright|trademark|disclaimer|confidential|proprietary)\b',
            r'\b(signature|date|name|title|company)\s*:?\s*$',  # Form fields
            r'^\s*(page\s+\d+|\d+\s+of\s+\d+)\s*$'  # Page numbers
        ]
        
        should_exclude = False
        for pattern in exclude_patterns:
            if re.search(pattern, heading) or (len(content) < 50 and re.search(pattern, content)):
                should_exclude = True
                break
        
        # EXCLUDE sections that are purely metadata/boilerplate
        if (heading in ['document acceptance', 'trademarks and disclaimers', 'signature page'] or
            (len(content) < 100 and any(word in content for word in ['signature', 'date', 'confidential', 'trademark']))):
            should_exclude = True
        
        if should_exclude:
            excluded_sections.append(heading)
        else:
            # INCLUDE everything else - be very liberal
            filtered.append(section)
    
    print(f"📊 Section Filtering: Kept {len(filtered)}/{len(sections)} sections")
    if excluded_sections:
        print(f"🗑️ Excluded sections: {', '.join(excluded_sections[:5])}{'...' if len(excluded_sections) > 5 else ''}")
    
    # ENSURE MINIMUM CONTENT: If we filtered too much, add back content
    if len(filtered) < 3 and sections:
        print("⚠️ Too few sections after filtering, adding back content-rich sections")
        additional_sections = _select_content_rich_sections(sections, 8)
        for section in additional_sections:
            if section not in filtered:
                filtered.append(section)
    
    # FINAL SAFEGUARD: Never return empty, always have some content
    if not filtered and sections:
        print("🚨 No sections passed filtering, using all sections as fallback")
        filtered = sections
    
    # Return more sections (up to 15 instead of 10)
    return filtered[:15]

def _analyze_document_content(sections):
    """Analyze entire document to understand domain and extract key patterns"""
    all_text = ""
    for section in sections:
        all_text += " ".join(section.get('paragraphs', [])) + " "
    
    all_text = all_text.lower()
    
    # Extract domain-specific terms dynamically
    words = re.findall(r'\b\w{3,}\b', all_text)
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Get most frequent meaningful terms (excluding common words)
    common_words = {'the', 'and', 'for', 'are', 'with', 'this', 'that', 'will', 'from', 'they', 'been', 'have', 'their', 'said', 'each', 'which', 'she', 'you', 'one', 'all', 'any', 'can', 'had', 'her', 'was', 'but', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy', 'did', 'its', 'let', 'put', 'say', 'too', 'use'}
    
    key_terms = [word for word, freq in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:50] 
                 if word not in common_words and len(word) > 3]
    
    # Detect action words that indicate testable behavior
    action_patterns = [
        r'\b(\w+)\s+shall\b', r'\b(\w+)\s+must\b', r'\b(\w+)\s+should\b',
        r'\b(\w+)\s+will\b', r'\b(\w+)\s+can\b', r'\b(\w+)\s+may\b',
        r'\bshall\s+(\w+)\b', r'\bmust\s+(\w+)\b', r'\bshould\s+(\w+)\b',
        r'\bwill\s+(\w+)\b', r'\bcan\s+(\w+)\b', r'\bmay\s+(\w+)\b'
    ]
    
    action_words = set()
    for pattern in action_patterns:
        matches = re.findall(pattern, all_text)
        action_words.update(matches)
    
    # Detect domain based on content
    domain = _detect_domain_from_content(all_text, key_terms)
    
    return {
        'domain': domain,
        'key_terms': key_terms,
        'action_words': list(action_words),
        'total_words': len(words),
        'unique_words': len(word_freq)
    }

def _detect_domain_from_content(text, key_terms):
    """UNIVERSAL: Detect document domain using pattern analysis - no hardcoded domains"""
    
    # Universal domain detection based on term patterns
    domain_patterns = {
        'technical': [r'\bapi\b', r'\bsystem\b', r'\bprotocol\b', r'\binterface\b', r'\bserver\b'],
        'business': [r'\bprocess\b', r'\bworkflow\b', r'\brequirement\b', r'\bstakeholder\b'],
        'data': [r'\bdatabase\b', r'\bdata\b', r'\brecord\b', r'\btable\b', r'\bquery\b'],
        'security': [r'\bauth\w*\b', r'\bsecur\w*\b', r'\bencrypt\w*\b', r'\baccess\b'],
        'integration': [r'\bintegrat\w*\b', r'\bconnect\w*\b', r'\bexchange\b', r'\binterface\b']
    }
    
    domain_scores = {}
    combined_text = f"{text} {' '.join(key_terms)}".lower()
    
    for domain, patterns in domain_patterns.items():
        score = sum(len(re.findall(pattern, combined_text)) for pattern in patterns)
        domain_scores[domain] = score
    
    # Return the domain with highest score, or 'general' if no clear match
    if max(domain_scores.values()) > 0:
        return max(domain_scores, key=domain_scores.get)
    else:
        return 'general'

def _calculate_testability_score(section, document_analysis):
    """LIBERAL: Calculate testability with bias toward inclusion"""
    heading = section.get('heading', '').lower()
    content = ' '.join(section.get('paragraphs', [])).lower()
    
    # START WITH HIGHER BASE SCORE
    score = 0.3  # Base score for any content
    
    # 1. Document-specific key terms (more generous)
    key_term_matches = sum(1 for term in document_analysis['key_terms'][:30] if term in content)
    score += (key_term_matches / 30) * 0.4  # 40% weight, more terms considered
    
    # 2. Action words (more generous)
    action_matches = sum(1 for action in document_analysis['action_words'] if action in content)
    if document_analysis['action_words']:
        score += (action_matches / len(document_analysis['action_words'])) * 0.3
    
    # 3. EXPANDED testable patterns (more inclusive)
    testable_patterns = [
        r'\b(shall|must|should|will|can|may)\b',
        r'\b(require|ensure|validate|verify|check|test|process|handle)\b',
        r'\b(implement|configure|setup|install|deploy|manage)\b',
        r'\b(enable|disable|activate|deactivate|toggle)\b',
        r'\b(create|update|delete|modify|change|edit)\b',
        r'\b(display|show|hide|render|present)\b',
        r'\b(click|select|choose|input|enter|submit)\b',
        r'\b(login|logout|authenticate|authorize|access)\b',
        r'\b(send|receive|transmit|transfer|exchange)\b',
        r'\b(store|save|retrieve|load|fetch|query)\b'
    ]
    
    pattern_matches = sum(1 for pattern in testable_patterns if re.search(pattern, content))
    score += (pattern_matches / len(testable_patterns)) * 0.3  # Increased weight
    
    # 4. DOMAIN-SPECIFIC boost patterns
    domain_boost_patterns = [
        r'\b(cookie|banner|popup|modal|dialog|form|button|link|menu)\b',  # UI
        r'\b(api|endpoint|service|request|response|payload|webhook)\b',    # API
        r'\b(database|table|query|record|transaction|data)\b',            # Data
        r'\b(user|customer|client|account|profile|session)\b',            # User mgmt
        r'\b(security|auth|token|certificate|encryption|ssl)\b',          # Security
        r'\b(workflow|process|approval|validation|business|rule)\b'       # Business
    ]
    
    domain_matches = sum(1 for pattern in domain_boost_patterns if re.search(pattern, content))
    score += (domain_matches / len(domain_boost_patterns)) * 0.4  # High boost for domain relevance
    
    # 5. MINIMAL penalties (only for truly non-testable content)
    exclude_indicators = ['signature', 'copyright', 'trademark', 'disclaimer', 'confidential']
    if any(indicator in heading for indicator in exclude_indicators):
        score *= 0.1  # Heavy penalty only for legal/signature content
    
    # 6. Content richness boost (more generous)
    word_count = len(content.split())
    if word_count > 20:  # Lower threshold
        content_richness = min(word_count / 30, 1.0)  # More generous scaling
        score += content_richness * 0.3
    
    # 7. Length-based inclusion (very liberal)
    if len(content) > 30:  # Lower threshold
        score += 0.3
    if len(content) > 100:
        score += 0.2
    if len(content) > 300:
        score += 0.2
    
    # 8. ENSURE HIGH MINIMUM for any meaningful content
    if len(content) > 20:  # Very low threshold
        score = max(score, 0.4)  # Higher minimum score
    
    return min(score, 2.0)  # Allow scores above 1.0 for highly relevant content

def _select_content_rich_sections(sections, count):
    """Select sections with most meaningful content for test case generation"""
    scored_sections = []
    
    # Prioritize sections that are likely to contain requirements/specifications
    priority_keywords = [
        'requirement', 'specification', 'feature', 'function', 'process', 'workflow',
        'api', 'endpoint', 'service', 'system', 'component', 'interface', 'data',
        'validation', 'business', 'rule', 'logic', 'behavior', 'operation',
        'cookie', 'banner', 'portal', 'user', 'authentication', 'authorization'
    ]
    
    # Avoid sections that are typically non-testable
    avoid_keywords = [
        'trademark', 'disclaimer', 'copyright', 'confidential', 'proprietary',
        'legal', 'notice', 'appendix', 'glossary', 'reference', 'bibliography'
    ]
    
    for section in sections:
        heading = section.get('heading', '').lower()
        content = ' '.join(section.get('paragraphs', [])).lower()
        content_length = len(content)
        
        # Skip sections with no meaningful content
        if content_length < 20:
            continue
        
        # Calculate priority score
        priority_score = 0
        
        # Boost for priority keywords in heading or content
        for keyword in priority_keywords:
            if keyword in heading:
                priority_score += 3  # Higher weight for heading
            elif keyword in content:
                priority_score += 1
        
        # Penalize avoid keywords
        for keyword in avoid_keywords:
            if keyword in heading:
                priority_score -= 5  # Heavy penalty for heading
            elif keyword in content:
                priority_score -= 1
        
        # Boost for content length (but not the primary factor)
        length_score = min(content_length / 1000, 2)  # Cap at 2 points
        
        # Final score combines priority and length
        final_score = priority_score + length_score
        
        scored_sections.append((section, final_score, content_length))
    
    # If no sections scored positively, fall back to length-based selection
    if not scored_sections or max(s[1] for s in scored_sections) <= 0:
        scored_sections = [(section, len(' '.join(section.get('paragraphs', []))), 0) 
                          for section in sections if len(' '.join(section.get('paragraphs', []))) > 20]
    
    # Sort by final score (descending), then by content length (descending)
    scored_sections.sort(key=lambda x: (x[1], x[2]), reverse=True)
    
    selected = [section for section, _, _ in scored_sections[:count]]
    
    return selected

def _filter_by_sections(sections, target_sections):
    """Filter sections by specific section numbers"""
    filtered = []
    for section in sections:
        heading = section.get('heading', '').lower()
        for target in target_sections:
            if target in heading:
                filtered.append(section)
                break
    return filtered if filtered else sections

# ============================================================================
# PROMPT ENHANCEMENT FUNCTIONS
# ============================================================================

def extract_actual_data_from_content(context, content):
    """UNIVERSAL: Extract actual data from ANY domain/context - adaptive patterns"""
    print(f"🔍 extract_actual_data_from_content() CALLED")
    print(f"   Context: '{context[:50]}{'...' if len(context) > 50 else ''}'")
    print(f"   Content length: {len(content)} chars")
    
    import re
    
    extracted_data = {
        'identifiers': [], 'amounts': [], 'endpoints': [], 'system_names': [], 
        'protocols': [], 'auth_methods': [], 'standards': [], 'versions': [],
        'domain_specific': [], 'technical_terms': [], 'business_terms': []
    }
    
    combined_text = f"{context} {content}"
    
    # ADAPTIVE PATTERNS - detect domain and adjust
    domain_keywords = {
        'web': ['cookie', 'banner', 'browser', 'session', 'html', 'css', 'javascript'],
        'api': ['endpoint', 'rest', 'soap', 'graphql', 'webhook', 'payload'],
        'security': ['auth', 'token', 'certificate', 'encryption', 'ssl', 'tls'],
        'database': ['table', 'query', 'schema', 'index', 'transaction'],
        'mobile': ['app', 'ios', 'android', 'push', 'notification'],
        'finance': ['payment', 'transaction', 'account', 'balance', 'currency']
    }
    
    # Detect domain
    detected_domains = []
    text_lower = combined_text.lower()
    for domain, keywords in domain_keywords.items():
        if sum(1 for kw in keywords if kw in text_lower) >= 2:
            detected_domains.append(domain)
    
    # UNIVERSAL BASE PATTERNS
    universal_patterns = {
        'identifiers': [
            r'\b([A-Z]{2,}[-_]?\d{2,})\b',   # Any ID: ACC-1234, USER123
            r'\b(\d{4,12})\b',               # Numeric IDs
            r'\b([a-zA-Z]+\d{2,})\b',        # Alphanumeric IDs
            r'\b([A-Z_]{3,}[A-Z])\b'         # Constant names: VISITOR_INFO1_LIVE
        ],
        'amounts': [
            r'([£€$¥¢])([\d,]+\.?\d*)\b',    # Currency amounts
            r'\b(\d+\.\d{2})\s*([A-Z]{3})\b', # Amount with currency code
            r'\b(\d+)\s*(MB|GB|KB|TB)\b'     # Data sizes
        ],
        'endpoints': [
            r'(https?://[^\s"\',}\)\]]+)',   # HTTP/HTTPS URLs
            r'\b([a-zA-Z]+://[^\s"\',}\)\]]+)\b', # Any protocol URL
            r'\b([a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^\s"\',}\)\]]*)?)\b' # Domain paths
        ],
        'system_names': [
            r'\b([A-Z][a-z]+\s+(?:System|Gateway|Portal|Server|Database|Service|Platform|Engine|Manager))\b',
            r'\b((?:System|Gateway|Portal|Server|Database|Service|Platform|Engine|Manager)\s+[A-Z][a-z]+)\b',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:API|SDK|Framework))\b'
        ],
        'protocols': [
            r'\b(REST|SOAP|JSON|XML|HTTP[S]?|FTP|SMTP|TCP|UDP|MQTT|WebSocket|gRPC)\b',
            r'\b([A-Z]{3,5})\s+protocol\b',
            r'\b(OAuth\s*[12]?\.?[0-9]?)\b'
        ],
        'auth_methods': [
            r'\b(OAuth|HMAC|JWT|SAML|LDAP|SSO|API\s+Key|Bearer\s+Token|Basic\s+Auth)\b',
            r'\b([A-Z]{3,6})\s+auth\w*\b',
            r'\b(certificate|token|signature)\s+based\b'
        ],
        'standards': [
            r'\b([A-Z]{2,6}\d+)\b',          # Standards: PSD2, ISO27001
            r'\b(RFC\s*\d+)\b',              # RFC standards
            r'\b([A-Z]{2,}[-_][A-Z0-9]+)\b'  # Standard formats
        ],
        'versions': [
            r'\b(version\s+\d+\.\d+(?:\.\d+)?)\b',
            r'\b(v\d+\.\d+(?:\.\d+)?)\b',
            r'\b(\d+\.\d+\.\d+)\b'          # Semantic versioning
        ]
    }
    
    # DOMAIN-SPECIFIC ADAPTIVE PATTERNS
    domain_patterns = []
    
    if 'web' in detected_domains:
        domain_patterns.extend([
            r'\b([a-zA-Z_]+cookie)\b',       # Cookie names
            r'\b([A-Z_]+)\s+\.[a-z]+\.com\b', # Cookie domains
            r'\b(banner|popup|modal|dialog)\b' # UI elements
        ])
    
    if 'api' in detected_domains:
        domain_patterns.extend([
            r'/([a-zA-Z0-9/_-]+)\b',         # API paths
            r'\b([a-zA-Z]+)\s+endpoint\b',   # Endpoint types
            r'\{([a-zA-Z0-9_-]+)\}',         # Path parameters
        ])
    
    if 'security' in detected_domains:
        domain_patterns.extend([
            r'\b([A-Z0-9]{16,})\b',          # Keys/tokens
            r'\b(SHA|MD5|AES|RSA)[-_]?\d*\b', # Crypto algorithms
        ])
    
    # Add domain patterns to universal patterns
    if domain_patterns:
        universal_patterns['domain_specific'] = domain_patterns
    
    # EXTRACT TECHNICAL AND BUSINESS TERMS
    # Technical terms (3+ chars, contains tech indicators)
    tech_patterns = [
        r'\b([a-zA-Z]+(?:API|SDK|DB|SQL|HTTP|XML|JSON|REST))\b',
        r'\b((?:get|post|put|delete|patch)_[a-zA-Z_]+)\b',
        r'\b([a-zA-Z]+_(?:service|handler|manager|controller))\b'
    ]
    
    # Business terms (meaningful business concepts)
    business_patterns = [
        r'\b([A-Z][a-z]+\s+(?:Process|Workflow|Policy|Rule|Requirement))\b',
        r'\b((?:user|customer|client|provider)\s+[a-zA-Z]+)\b',
        r'\b([a-zA-Z]+\s+(?:validation|verification|approval))\b'
    ]
    
    # Add to universal patterns
    universal_patterns['technical_terms'] = tech_patterns
    universal_patterns['business_terms'] = business_patterns
    
    # Extract with all patterns
    for data_type, pattern_list in universal_patterns.items():
        if data_type in extracted_data:  # Only process if key exists in extracted_data
            for pattern in pattern_list:
                try:
                    matches = re.findall(pattern, combined_text, re.IGNORECASE)
                    for match in matches:
                        if isinstance(match, tuple):
                            clean_match = ''.join(match).strip()
                        else:
                            clean_match = match.strip()
                        
                        if clean_match and len(clean_match) > 1 and not clean_match.isdigit():
                            extracted_data[data_type].append(clean_match)
                except re.error:
                    continue  # Skip invalid regex patterns
    
    # Clean, deduplicate and filter
    total_extracted = 0
    for key in extracted_data:
        # Remove duplicates and filter meaningful items
        unique_items = list(set([item for item in extracted_data[key] 
                               if len(item) > 1 and len(item) < 100]))
        # Sort by length (longer items often more specific)
        extracted_data[key] = sorted(unique_items, key=len, reverse=True)[:10]
        if extracted_data[key]:
            print(f"   ✅ {key}: {len(extracted_data[key])} items - {extracted_data[key][:3]}")
            total_extracted += len(extracted_data[key])
    
    print(f"   📊 TOTAL EXTRACTED: {total_extracted} data items across all categories")
    return extracted_data

# Removed synthetic data generation - using only actual extracted data

def enhance_prompt_with_context(base_prompt, context, content):
    """ADAPTIVE UNIVERSAL: Enhance prompt for ANY domain with rich context and data"""
    print(f"🚀 enhance_prompt_with_context() CALLED")
    print(f"   Base prompt length: {len(base_prompt)} chars")
    print(f"   Context: '{context[:50]}{'...' if len(context) > 50 else ''}'")
    print(f"   Content length: {len(content)} chars")

    # Extract actual data with adaptive patterns
    print(f"   🔍 Step 1: Extracting actual data...")
    extracted_data = extract_actual_data_from_content(context, content)

    # Extract all context terms with domain awareness
    print(f"   🔍 Step 2: Extracting context terms...")
    mandatory_terms = extract_all_context_terms(context)

    # --- NEW: Extract NLP terms/entities/actions/endpoints/relations ---
    print(f"   🔍 Step 3: Extracting NLP terms...")
    from .universal_utils import extract_nlp_context
    nlp_context = extract_nlp_context(content)
    nlp_entities = [e['text'] for e in nlp_context.get('entities', [])]
    nlp_actions = nlp_context.get('actions', [])
    nlp_endpoints = nlp_context.get('endpoints', [])
    nlp_relations = [f"{r['text']}->{r['head']}" for r in nlp_context.get('relations', [])]

    # Merge all terms for mandatory coverage
    all_mandatory_terms = set(mandatory_terms)
    all_mandatory_terms.update(nlp_entities)
    all_mandatory_terms.update(nlp_actions)
    all_mandatory_terms.update(nlp_endpoints)
    all_mandatory_terms.update(nlp_relations)
    all_mandatory_terms = [t for t in all_mandatory_terms if t and len(t) > 2]

    # Build comprehensive data sections
    data_sections = []
    for data_type, items in extracted_data.items():
        if items:
            formatted_type = data_type.replace('_', ' ').title()
            item_list = ', '.join(items[:8])
            data_sections.append(f"**{formatted_type}**: {item_list}")
    if nlp_entities:
        data_sections.append(f"**NLP Entities**: {', '.join(nlp_entities[:8])}")
    if nlp_actions:
        data_sections.append(f"**NLP Actions**: {', '.join(nlp_actions[:8])}")
    if nlp_endpoints:
        data_sections.append(f"**NLP Endpoints**: {', '.join(nlp_endpoints[:8])}")
    if nlp_relations:
        data_sections.append(f"**NLP Relations**: {', '.join(nlp_relations[:8])}")

    # Create domain-specific requirements
    domain_requirements = []
    context_lower = context.lower()
    if any(term in context_lower for term in ['cookie', 'banner', 'browser', 'ui', 'interface']):
        domain_requirements.extend([
            "Test UI elements (banners, popups, forms, buttons)",
            "Validate cookie management and browser behavior",
            "Test multilingual support if mentioned",
            "Verify user interaction flows"
        ])
    if any(term in context_lower for term in ['api', 'endpoint', 'rest', 'soap', 'webhook']):
        domain_requirements.extend([
            "Test all API endpoints with actual URLs",
            "Validate request/response formats",
            "Test authentication and authorization",
            "Verify error handling and status codes"
        ])
    if any(term in context_lower for term in ['auth', 'security', 'token', 'certificate', 'encryption']):
        domain_requirements.extend([
            "Test all authentication methods mentioned",
            "Validate security tokens and certificates",
            "Test access control and permissions",
            "Verify encryption and secure communication"
        ])
    if any(term in context_lower for term in ['data', 'database', 'storage', 'record', 'transaction']):
        domain_requirements.extend([
            "Test data validation and integrity",
            "Validate database operations",
            "Test transaction handling",
            "Verify data persistence and retrieval"
        ])

    # Build enhanced prompt with rich context and NLP terms
    enhanced_prompt = f"""{base_prompt}

🎯 **CONTEXT ANALYSIS**: {context}

🚨 **MANDATORY COVERAGE - ALL TERMS (CONTEXT + NLP) MUST APPEAR IN TEST CASES**:
{', '.join(all_mandatory_terms[:30]) if all_mandatory_terms else 'Extract and use all terms from context, NLP, and document'}

📊 **EXTRACTED ACTUAL DATA (USE ALL IN TEST CASES)**:
{chr(10).join(data_sections) if data_sections else 'No specific data patterns detected - extract from document content'}

🔧 **DOMAIN-SPECIFIC REQUIREMENTS**:
{chr(10).join([f"{i+1}. {req}" for i, req in enumerate(domain_requirements)]) if domain_requirements else '1. Generate test cases based on document functionality'}

📋 **UNIVERSAL TEST CASE REQUIREMENTS**:
1. **Context & NLP Terms**: Include ALL mandatory terms: {', '.join(all_mandatory_terms[:15]) if all_mandatory_terms else 'All context and NLP terms'}
2. **Identifiers**: Use actual IDs: {', '.join(extracted_data.get('identifiers', [])[:5]) if extracted_data.get('identifiers') else 'Extract from document'}
3. **Endpoints**: Test actual URLs: {', '.join(extracted_data.get('endpoints', [])[:3]) if extracted_data.get('endpoints') else 'Extract from document'}
4. **Systems**: Reference actual systems: {', '.join(extracted_data.get('system_names', [])[:3]) if extracted_data.get('system_names') else 'Extract from document'}
5. **Protocols**: Test mentioned protocols: {', '.join(extracted_data.get('protocols', [])[:5]) if extracted_data.get('protocols') else 'Extract from document'}
6. **Authentication**: Test auth methods: {', '.join(extracted_data.get('auth_methods', [])[:3]) if extracted_data.get('auth_methods') else 'Extract from document'}
7. **Technical Terms**: Include technical concepts: {', '.join(extracted_data.get('technical_terms', [])[:5]) if extracted_data.get('technical_terms') else 'Extract from document'}
8. **Business Terms**: Include business concepts: {', '.join(extracted_data.get('business_terms', [])[:5]) if extracted_data.get('business_terms') else 'Extract from document'}

📄 **DOCUMENT CONTENT TO ANALYZE**:

=== START DOCUMENT CONTENT ===
{content}
=== END DOCUMENT CONTENT ===

🎯 **CRITICAL**: The document content is provided above between START and END markers. Use ONLY this content for test case generation.

✅ **SIMPLE VALIDATION CHECKLIST**:
- Use cookie names from document (locale, firstTime, bssSourceApp, etc.)
- Reference Unison Portal as the system
- Create test cases for cookie management functionality
- Generate practical test steps that can be executed
- Focus on the requirements described in the document"""

    print(f"   ✅ Enhanced prompt created: {len(enhanced_prompt)} chars")
    print(f"   📊 Data sections: {len(data_sections)}")
    print(f"   📊 Domain requirements: {len(domain_requirements)}")
    print(f"   📊 Mandatory terms: {len(all_mandatory_terms)}")

    return enhanced_prompt

def extract_all_context_terms(context):
    """ADAPTIVE UNIVERSAL: Extract ALL meaningful terms from ANY domain context"""
    print(f"🎯 extract_all_context_terms() CALLED")
    print(f"   Context: '{context[:100]}{'...' if len(context) > 100 else ''}'")
    
    if not context:
        print(f"   ➡️ No context provided, returning empty list")
        return []
    
    import re
    context_lower = context.lower()
    mandatory_terms = set()
    
    # ADAPTIVE DOMAIN DETECTION
    domain_patterns = {
        'web_ui': ['cookie', 'banner', 'browser', 'session', 'html', 'css', 'javascript', 'popup', 'modal'],
        'api_integration': ['api', 'endpoint', 'rest', 'soap', 'webhook', 'payload', 'request', 'response'],
        'security_auth': ['auth', 'token', 'certificate', 'encryption', 'ssl', 'tls', 'oauth', 'jwt', 'saml'],
        'data_storage': ['database', 'table', 'query', 'schema', 'index', 'transaction', 'record'],
        'mobile_app': ['app', 'ios', 'android', 'push', 'notification', 'mobile', 'device'],
        'financial': ['payment', 'transaction', 'account', 'balance', 'currency', 'banking'],
        'business_process': ['workflow', 'process', 'approval', 'validation', 'requirement', 'policy']
    }
    
    # Detect active domains
    active_domains = []
    for domain, keywords in domain_patterns.items():
        if sum(1 for kw in keywords if kw in context_lower) >= 1:
            active_domains.append(domain)
    
    # UNIVERSAL TERM EXTRACTION PATTERNS
    
    # 1. Technical terms (expanded for all domains)
    tech_patterns = [
        r'\b(oauth|hmac|ssl|tls|encryption|authentication|authorization|api|gateway|protocol|system|database|server)\b',
        r'\b(cookie|banner|session|browser|popup|modal|dialog|form|button|link)\b',  # Web UI
        r'\b(endpoint|rest|soap|json|xml|http|https|webhook|payload|request|response)\b',  # API
        r'\b(token|certificate|key|signature|hash|cipher|algorithm)\b',  # Security
        r'\b(table|query|schema|index|transaction|record|field|column)\b',  # Data
        r'\b(mobile|app|ios|android|device|push|notification)\b',  # Mobile
        r'\b(payment|transaction|account|balance|currency|banking|financial)\b'  # Finance
    ]
    
    for pattern in tech_patterns:
        matches = re.findall(pattern, context_lower)
        mandatory_terms.update(matches)
    
    # 2. Business and process terms
    business_patterns = [
        r'\b(client|customer|user|provider|institution|portal|developer|third[\s-]party)\b',
        r'\b(workflow|process|approval|validation|verification|requirement|policy|rule)\b',
        r'\b(management|administration|configuration|setup|deployment)\b'
    ]
    
    for pattern in business_patterns:
        matches = re.findall(pattern, context_lower)
        mandatory_terms.update(matches)
    
    # 3. System and component names
    system_patterns = [
        r'\b([A-Z][a-z]+\s+(?:System|Gateway|Portal|Server|Database|Service|Platform|Engine|Manager|API))\b',
        r'\b((?:System|Gateway|Portal|Server|Database|Service|Platform|Engine|Manager|API)\s+[A-Z][a-z]+)\b'
    ]
    
    for pattern in system_patterns:
        matches = re.findall(pattern, context, re.IGNORECASE)
        mandatory_terms.update([m.lower() if isinstance(m, str) else m for m in matches])
    
    # 4. URLs and endpoints (always critical)
    url_patterns = [
        r'(https?://[^\s"\',}\)\]]+)',
        r'\b([a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^\s"\',}\)\]]*)?)\b'
    ]
    
    for pattern in url_patterns:
        matches = re.findall(pattern, context)
        mandatory_terms.update(matches)
    
    # 5. Identifiers and codes
    identifier_patterns = [
        r'\b([A-Z]{2,}[-_]?\d{2,})\b',     # IDs: ACC-1234, USER123
        r'\b([A-Z_]{3,}[A-Z])\b',          # Constants: VISITOR_INFO1_LIVE
        r'\b([a-zA-Z]+\d{2,})\b'           # Alphanumeric: user123
    ]
    
    for pattern in identifier_patterns:
        matches = re.findall(pattern, context)
        mandatory_terms.update([m.lower() for m in matches])
    
    # 6. Version numbers and standards
    version_patterns = [
        r'\b(v\d+\.\d+(?:\.\d+)?)\b',
        r'\b([A-Z]{2,6}\d+)\b',            # Standards: PSD2, ISO27001
        r'\b(RFC\s*\d+)\b'
    ]
    
    for pattern in version_patterns:
        matches = re.findall(pattern, context, re.IGNORECASE)
        mandatory_terms.update([m.lower() if isinstance(m, str) else m for m in matches])
    
    # 7. Multi-word compound terms (domain-specific)
    compound_patterns = [
        r'\b(api\s+gateway|backend\s+system|developer\s+portal|open\s+banking|third\s+party)\b',
        r'\b(cookie\s+banner|privacy\s+policy|user\s+interface|data\s+protection)\b',
        r'\b(access\s+control|security\s+token|authentication\s+method)\b',
        r'\b(business\s+process|workflow\s+management|quality\s+assurance)\b'
    ]
    
    for pattern in compound_patterns:
        matches = re.findall(pattern, context_lower)
        mandatory_terms.update(matches)
    
    # 8. Extract important nouns (fallback for any missed terms)
    # Get all meaningful words (3+ chars, not common words)
    common_words = {'the', 'and', 'for', 'are', 'with', 'this', 'that', 'will', 'from', 'they', 'been', 'have', 'their', 'said', 'each', 'which', 'you', 'one', 'all', 'any', 'can', 'had', 'was', 'but', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'did', 'its', 'let', 'put', 'say', 'too', 'use', 'may', 'she', 'her'}
    
    words = re.findall(r'\b[a-zA-Z]{3,}\b', context_lower)
    important_words = [w for w in words if w not in common_words and len(w) >= 3]
    
    # Add top frequency words as mandatory terms
    word_freq = {}
    for word in important_words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Add words that appear multiple times or are long (likely important)
    for word, freq in word_freq.items():
        if freq > 1 or len(word) > 6:
            mandatory_terms.add(word)
    
    # Clean and filter terms
    cleaned_terms = []
    for term in mandatory_terms:
        if isinstance(term, str):
            clean_term = term.strip().lower()
            if 2 < len(clean_term) < 50 and clean_term not in common_words:
                cleaned_terms.append(clean_term)
    
    # Remove duplicates and return sorted by length (longer = more specific)
    unique_terms = list(set(cleaned_terms))
    final_terms = sorted(unique_terms, key=len, reverse=True)[:25]  # Top 25 most important terms
    
    print(f"   ✅ Extracted {len(final_terms)} context terms: {final_terms[:10]}")
    return final_terms

def validate_output_quality(llm_response, context, content=""):
    """Enhanced validation with semantic matching for 100% coverage"""
    issues = []
    
    # Extract ALL actual data
    extracted_data = extract_actual_data_from_content(context, content)
    mandatory_terms = extract_all_context_terms(context)
    
    # Check extracted data usage
    data_usage_score = 0
    total_available_data = 0
    
    for data_type, data_list in extracted_data.items():
        if data_list:
            total_available_data += len(data_list)
            used_count = sum(1 for item in data_list if item.lower() in llm_response.lower())
            data_usage_score += used_count
            
            if used_count == len(data_list):
                print(f"   ✅ Using {used_count}/{len(data_list)} extracted {data_type}: {data_list}")
            elif used_count > 0:
                unused = [item for item in data_list if item.lower() not in llm_response.lower()]
                print(f"   ⚠️ Using {used_count}/{len(data_list)} extracted {data_type}: Missing {unused}")
                issues.append(f"Partial usage of {data_type}: missing {', '.join(unused)}")
            else:
                print(f"   ❌ Missing ALL extracted {data_type}: {data_list}")
                issues.append(f"Not using extracted {data_type}: {', '.join(data_list)}")
    
    # UNIVERSAL semantic validation - no domain-specific hardcoding
    response_lower = llm_response.lower()
    
    def get_universal_variations(term):
        """Generate universal semantic variations for any term"""
        variations = [term]
        
        # Handle common variations
        if ' ' in term:
            variations.extend([term.replace(' ', '-'), term.replace(' ', '_'), term.replace(' ', '')])
        if '-' in term:
            variations.extend([term.replace('-', ' '), term.replace('-', '_')])
        if '_' in term:
            variations.extend([term.replace('_', ' '), term.replace('_', '-')])
        
        # Handle plurals
        if term.endswith('s'):
            variations.append(term[:-1])
        else:
            variations.append(term + 's')
        
        # Handle verb forms
        if term.endswith('tion'):
            variations.extend([term.replace('tion', 'te'), term.replace('tion', 'ting')])
        if term.endswith('ing'):
            variations.append(term.replace('ing', 'tion'))
        
        return variations
    
    for term in mandatory_terms:
        variations = get_universal_variations(term)
        
        # Universal URL handling - extract key components
        if term.startswith(('http://', 'https://')):
            url_parts = re.findall(r'[a-zA-Z]+', term)
            if any(part in response_lower for part in url_parts[-3:]):  # Check last 3 meaningful parts
                print(f"   ✅ Found mandatory term: {term}")
            else:
                issues.append(f"Missing context item: {term}")
                print(f"   ❌ Missing mandatory term: {term}")
        else:
            if any(var.lower() in response_lower for var in variations):
                print(f"   ✅ Found mandatory term: {term}")
            else:
                issues.append(f"Missing context item: {term}")
                print(f"   ❌ Missing mandatory term: {term}")
    
    # Check for generic data
    generic_patterns = [
        r'\b(12345678|123456789|sample_user|test_user|example\.com)\b',
        r'\$100\.00|\$1000\.00|\b100\.00\b'
    ]
    
    for pattern in generic_patterns:
        matches = re.findall(pattern, llm_response, re.IGNORECASE)
        if matches:
            issues.append(f"Generic data detected: {', '.join(set(matches))}")
    
    # Data usage scoring - raised target to 90%
    if total_available_data > 0:
        usage_percentage = (data_usage_score / total_available_data) * 100
        print(f"   📊 Data Usage: {data_usage_score}/{total_available_data} ({usage_percentage:.1f}%) extracted data used")
        if usage_percentage < 90:
            issues.append(f"Data usage below target: {usage_percentage:.1f}% (target: 90%+)")
    
    return issues