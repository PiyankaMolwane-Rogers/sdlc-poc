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
    """Process PDF files"""
    try:
        doc = fitz.open(file_path)
        sections = []
        current_heading = "Content"
        current_paragraphs = []
        
        for page in doc:
            try:
                page_dict = page.get_text("dict")
                blocks = page_dict.get("blocks", [])
                
                for block in blocks:
                    if block.get('type') == 0:
                        for line in block.get("lines", []):
                            for span in line.get("spans", []):
                                text = span.get("text", "").strip()
                                size = span.get("size", 10)
                                
                                if size > 12 or span.get("flags", 0) & 16:
                                    if current_paragraphs:
                                        sections.append({'heading': current_heading, 'paragraphs': current_paragraphs})
                                        current_paragraphs = []
                                    current_heading = text
                                else:
                                    if text:
                                        current_paragraphs.append(text)
            except:
                text = page.get_text()
                if text.strip():
                    current_paragraphs.extend(text.split('\n'))
        
        if current_paragraphs:
            sections.append({'heading': current_heading, 'paragraphs': current_paragraphs})
        
        doc.close()
        return sections if sections else [{'heading': 'Content', 'paragraphs': ['No content extracted']}]
        
    except Exception as e:
        return [{'heading': 'Error', 'paragraphs': [f'PDF processing failed: {str(e)}']}]

def _process_word(file_path):
    """Process Word documents"""
    try:
        doc = Document(file_path)
        sections = []
        current_heading = "Content"
        current_paragraphs = []
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            if para.style.name.startswith('Heading') or (para.runs and para.runs[0].bold):
                if current_paragraphs:
                    sections.append({'heading': current_heading, 'paragraphs': current_paragraphs})
                    current_paragraphs = []
                current_heading = text
            else:
                current_paragraphs.append(text)
        
        if current_paragraphs:
            sections.append({'heading': current_heading, 'paragraphs': current_paragraphs})
        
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
    """Universal document-driven section filtering - adapts to any domain"""
    if not sections:
        return sections
    
    print(f"🔍 ANALYZING {len(sections)} sections from input document...")
    
    context_instructions = parse_context_instructions(context)
    
    # If user specified sections, use those
    if context_instructions['sections']:
        filtered = _filter_by_sections(sections, context_instructions['sections'])
        print(f"✅ User-specified filtering: {len(filtered)} sections")
        return filtered
    
    # STEP 1: Analyze entire document to understand domain and content
    document_analysis = _analyze_document_content(sections)
    
    print(f"📋 DOCUMENT ANALYSIS:")
    print(f"   Domain: {document_analysis['domain']}")
    print(f"   Key Terms: {document_analysis['key_terms'][:5]}...")
    print(f"   Action Words: {document_analysis['action_words'][:5]}...")
    
    # STEP 2: Filter sections based on document analysis
    filtered = []
    for section in sections:
        heading = section.get('heading', '').strip()
        paragraphs = section.get('paragraphs', [])
        
        if not heading or not paragraphs:
            continue
        
        # Calculate testability score based on document content
        testability_score = _calculate_testability_score(
            section, document_analysis
        )
        
        if testability_score >= 0.3:  # 30% threshold
            print(f"✅ INCLUDED: '{heading}' - Score: {testability_score:.2f}")
            filtered.append(section)
        else:
            print(f"❌ EXCLUDED: '{heading}' - Score: {testability_score:.2f}")
    
    print(f"📊 ADAPTIVE FILTERING: {len(sections)} → {len(filtered)} sections")
    
    # Ensure minimum sections for processing
    if not filtered and sections:
        print("⚠️ No sections passed adaptive filter, using content-rich sections")
        filtered = _select_content_rich_sections(sections, 3)
    
    return filtered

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
    """Detect document domain from content analysis"""
    domain_indicators = {
        'software': ['api', 'system', 'application', 'software', 'database', 'interface'],
        'healthcare': ['patient', 'medical', 'health', 'clinical', 'treatment', 'diagnosis'],
        'finance': ['payment', 'account', 'transaction', 'banking', 'financial', 'money'],
        'manufacturing': ['product', 'quality', 'process', 'production', 'manufacturing', 'assembly'],
        'legal': ['contract', 'agreement', 'legal', 'compliance', 'regulation', 'policy'],
        'education': ['student', 'course', 'learning', 'education', 'academic', 'curriculum']
    }
    
    domain_scores = {}
    for domain, indicators in domain_indicators.items():
        score = sum(1 for indicator in indicators if indicator in text or indicator in key_terms)
        domain_scores[domain] = score
    
    detected_domain = max(domain_scores, key=domain_scores.get) if max(domain_scores.values()) > 0 else 'general'
    return detected_domain

def _calculate_testability_score(section, document_analysis):
    """Calculate how suitable a section is for test case generation"""
    heading = section.get('heading', '').lower()
    content = ' '.join(section.get('paragraphs', [])).lower()
    
    score = 0.0
    
    # 1. Check for document-specific key terms (dynamic)
    key_term_matches = sum(1 for term in document_analysis['key_terms'][:20] if term in content)
    score += (key_term_matches / 20) * 0.4  # 40% weight
    
    # 2. Check for action words from document (dynamic)
    action_matches = sum(1 for action in document_analysis['action_words'] if action in content)
    score += (action_matches / max(len(document_analysis['action_words']), 1)) * 0.3  # 30% weight
    
    # 3. Check for universal testable patterns
    testable_patterns = [
        r'\bshall\b', r'\bmust\b', r'\bshould\b', r'\bwill\b',
        r'\brequire\b', r'\bensure\b', r'\bvalidate\b', r'\bverify\b',
        r'\bcheck\b', r'\btest\b', r'\bprocess\b', r'\bhandle\b'
    ]
    pattern_matches = sum(1 for pattern in testable_patterns if re.search(pattern, content))
    score += (pattern_matches / len(testable_patterns)) * 0.2  # 20% weight
    
    # 4. Penalize clearly non-testable sections
    non_testable_indicators = ['introduction', 'overview', 'summary', 'conclusion', 'appendix', 'glossary', 'references']
    if any(indicator in heading for indicator in non_testable_indicators):
        score *= 0.1  # Heavy penalty
    
    # 5. Boost sections with rich content
    content_richness = len(content.split()) / 100  # Normalize by word count
    score += min(content_richness, 0.1)  # 10% weight, capped
    
    return min(score, 1.0)  # Cap at 1.0

def _select_content_rich_sections(sections, count):
    """Select sections with most content as fallback"""
    scored_sections = []
    for section in sections:
        content_length = sum(len(p) for p in section.get('paragraphs', []))
        scored_sections.append((section, content_length))
    
    # Sort by content length and take top sections
    scored_sections.sort(key=lambda x: x[1], reverse=True)
    return [section for section, _ in scored_sections[:count]]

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

def enhance_prompt_with_context(base_prompt, context, content):
    """Enhance prompt with context and make it document-specific"""
    context_instructions = parse_context_instructions(context)
    
    # Extract key terms from context for specific test generation
    key_terms = []
    if context:
        # Extract technical terms
        tech_terms = ['oauth', 'hmac', 'psd2', 'api gateway', 'soap', 'rest', 'json', 'encryption', 'tls', 'ssl']
        found_terms = [term for term in tech_terms if term.lower() in context.lower()]
        key_terms.extend(found_terms)
    
    enhancements = [
        "**DOCUMENT-SPECIFIC REQUIREMENTS:**",
        "- Extract and use ACTUAL API endpoints from the document",
        "- Use REAL system names, components, and services mentioned",
        "- Include SPECIFIC data fields, formats, and structures from content",
        "- Reference ACTUAL business processes and workflows described",
        "- Use REAL validation rules and business logic from document",
        "- NO demo data, placeholders, or generic examples"
    ]
    
    # Check for test ID format in context
    import re
    test_id_pattern = re.search(r'test\s+id\s+format[:\s]+(\w+)', context.lower())
    if test_id_pattern:
        format_spec = test_id_pattern.group(1)
        enhancements.append(f"**TEST ID FORMAT:** Use format: {format_spec}")
    
    if key_terms:
        enhancements.append(f"**MANDATORY TECHNICAL COVERAGE:** Include: {', '.join(key_terms)}")
    
    if context_instructions['languages']:
        enhancements.append(f"**LANGUAGE REQUIREMENTS:** Test for {', '.join(context_instructions['languages'])} support")
    
    if context_instructions['focus_areas']:
        enhancements.append(f"**PRIORITY FOCUS:** Emphasize {', '.join(context_instructions['focus_areas'])}")
    
    if context_instructions['sections']:
        enhancements.append(f"**SECTION FOCUS:** Analyze sections {', '.join(context_instructions['sections'])}")
    
    enhancement_text = '\n'.join(enhancements)
    
    enhanced_prompt = f"""{base_prompt}

{enhancement_text}

**CONTEXT/REQUIREMENTS:**
{context}

**DOCUMENT CONTENT TO ANALYZE:**
{content}"""
    
    return enhanced_prompt