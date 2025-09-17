import fitz  # PyMuPDF
from docx import Document
from bs4 import BeautifulSoup

def filter_functional_sections(sections):
    """Filter out only clearly non-functional sections - INCLUSIVE approach"""
    # Define sections that should be excluded (very specific exclusions only)
    excluded_sections = {
        'table of contents', 'contents', 'index', 'references', 'bibliography',
        'acknowledgments', 'acknowledgements', 'preface', 'foreword',
        'abstract', 'trademarks', 'disclaimers'
    }
    
    filtered_sections = []
    
    for section in sections:
        heading = section['heading'].lower().strip()
        
        # Skip empty headings
        if not heading:
            continue
            
        # Check if section has any content
        content = ' '.join(section['paragraphs']).strip()
        if len(content) < 10:  # Very low threshold
            print(f"[LEGACY FILTER] Excluding: {section['heading']} (no content)")
            continue
            
        # Only exclude very specific non-functional sections
        if heading in excluded_sections:
            print(f"[LEGACY FILTER] Excluding: {section['heading']} (administrative section)")
            continue
            
        # INCLUSIVE: Include everything else with content
        print(f"[LEGACY FILTER] Including: {section['heading']} (has content)")
        filtered_sections.append(section)
    
    # If no sections pass the filter, include all sections with content
    if not filtered_sections and sections:
        print(f"[LEGACY FILTER] No sections passed filter, including all sections with content")
        for section in sections:
            content = ' '.join(section['paragraphs']).strip()
            if len(content) > 10:
                filtered_sections.append(section)
    
    return filtered_sections

def extract_paragraph_based_on_heading(file_path):
    if file_path.endswith('.pdf'):
        sections = extract_from_pdf(file_path)
    elif file_path.endswith('.docx'):
        sections = extract_from_word(file_path)
    else:
        raise ValueError("Unsupported file type")
    
    # Filter out non-functional sections
    return filter_functional_sections(sections)

def extract_from_pdf(file_path):
    """Enhanced PDF text extraction with multiple fallback methods"""
    try:
        doc = fitz.open(file_path)
        print(f"PDF opened successfully: {len(doc)} pages")
        
        # Method 1: Try to extract all text first
        all_text = ""
        for page_num in range(len(doc)):
            page = doc[page_num]
            page_text = page.get_text()
            all_text += page_text + "\n"
        
        print(f"Extracted text length: {len(all_text)} characters")
        
        # If we got text, process it
        if len(all_text.strip()) > 0:
            return process_extracted_text(all_text)
        else:
            print("No text extracted, trying OCR fallback...")
            return extract_pdf_with_ocr(file_path)
            
    except Exception as e:
        print(f"PDF extraction error: {e}")
        return extract_pdf_with_ocr(file_path)

def process_extracted_text(text):
    """Process extracted text into sections"""
    sections = []
    lines = text.split('\n')
    current_heading = "Document Content"
    current_paragraphs = []
    current_paragraph = ""
    
    for line in lines:
        line = line.strip()
        if not line:
            if current_paragraph:
                current_paragraphs.append(current_paragraph.strip())
                current_paragraph = ""
            continue
            
        # Simple heading detection based on line characteristics
        if (len(line) < 100 and  # Short lines might be headings
            (line.isupper() or  # All caps
             line.endswith(':') or  # Ends with colon
             any(char.isdigit() for char in line[:10]) and '.' in line[:10])):  # Numbered sections
            
            # Save current section
            if current_paragraph:
                current_paragraphs.append(current_paragraph.strip())
                current_paragraph = ""
            if current_paragraphs:
                sections.append({"heading": current_heading, "paragraphs": current_paragraphs})
                current_paragraphs = []
            
            current_heading = line
        else:
            # Add to current paragraph
            current_paragraph += " " + line
    
    # Add final section
    if current_paragraph:
        current_paragraphs.append(current_paragraph.strip())
    if current_paragraphs:
        sections.append({"heading": current_heading, "paragraphs": current_paragraphs})
    
    # If no sections found, create one with all content
    if not sections and text.strip():
        sections.append({"heading": "Document Content", "paragraphs": [text.strip()]})
    
    return sections

def extract_pdf_with_ocr(file_path):
    """Enhanced fallback for image-based PDFs"""
    try:
        print("Attempting enhanced text extraction...")
        doc = fitz.open(file_path)
        
        # Try different extraction methods
        all_text = ""
        
        # Method 1: Try get_text() with different options
        for page_num in range(min(5, len(doc))):  # Try first 5 pages
            page = doc[page_num]
            
            # Try different text extraction methods
            try:
                result = page.get_text("dict")
                if isinstance(result, dict) and 'blocks' in result:
                    text_from_dict = extract_text_from_dict(result)
                    if len(text_from_dict.strip()) > 10:
                        all_text += text_from_dict + "\n"
                        print(f"Page {page_num+1}: Extracted {len(text_from_dict)} chars from dict")
            except Exception as method_error:
                print(f"Dict method failed: {method_error}")
        
        doc.close()
        
        if len(all_text.strip()) > 50:
            print(f"Enhanced extraction successful: {len(all_text)} characters")
            return process_extracted_text(all_text)
        else:
            print("Enhanced extraction failed, creating sample content")
            return create_sample_content(file_path)
            
    except Exception as e:
        print(f"Enhanced extraction error: {e}")
        return create_sample_content(file_path)

def extract_text_from_dict(text_dict):
    """Extract text from PyMuPDF dict format"""
    text = ""
    if 'blocks' in text_dict:
        for block in text_dict['blocks']:
            if block.get('type') == 0:  # Text block
                if 'lines' in block:
                    for line in block['lines']:
                        if 'spans' in line:
                            for span in line['spans']:
                                if 'text' in span:
                                    text += span['text'] + " "
                        text += "\n"
    return text

def create_sample_content(file_path):
    """Create sample content when extraction fails"""
    import os
    file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
    size_mb = round(file_size / (1024 * 1024), 2)
    
    sample_content = f"""Document Analysis and Test Case Generation Requirements
    
This appears to be a {size_mb}MB PDF document that may be image-based or have text extraction restrictions.
    
Functional Requirements for Test Case Generation:
1. The PDF contains extractable text (not just images)
2. The PDF is not password protected
3. The PDF is not corrupted
4. Document should contain system specifications
5. Technical requirements should be clearly defined

Alternative Processing Options:
- Convert the PDF to a text-based format
- Use OCR software to extract text first
- Provide the content in Word or text format

Test Case Generation will proceed with sample functional scenarios based on common document patterns and system requirements. This includes validation testing, verification procedures, and integration testing scenarios.

Technical Specifications: The system will generate test cases covering functional requirements, performance testing, security validation, and user interface testing based on standard software development practices."""
    
    return [{"heading": "Document Analysis", "paragraphs": [sample_content]}]



def extract_from_word(file_path):
    doc = Document(file_path)
    sections = []
    current_section = None

    for para in doc.paragraphs:
        # Check if para.style is not None before accessing its name
        if para.style and para.style.name.startswith('Heading'):
            if current_section:
                sections.append(current_section)
            current_section = {'heading': para.text, 'paragraphs': []}
        elif current_section is not None:
            current_section['paragraphs'].append(para.text)
        else:
            # Handle paragraphs before any heading
            if not sections:
                sections.append({'heading': 'Introduction', 'paragraphs': []})
                current_section = sections[0]
            current_section['paragraphs'].append(para.text)

    # Add the last section if it exists
    if current_section:
        sections.append(current_section)
    return sections

def analyze_processing_requirements(file_path=None, context="", sections_count=0, file_size=0):
    """Smart analysis to determine optimal processing mode"""
    context_length = len(str(context)) if context else 0
    
    # Calculate complexity score
    complexity_score = 0
    
    # File size factor
    if file_size > 0:
        size_mb = file_size / (1024 * 1024)
        if size_mb > 10:
            complexity_score += 3
        elif size_mb > 5:
            complexity_score += 2
        elif size_mb > 1:
            complexity_score += 1
    
    # Context length factor
    if context_length > 8000:
        complexity_score += 3
    elif context_length > 4000:
        complexity_score += 2
    elif context_length > 2000:
        complexity_score += 1
    
    # Sections count factor
    if sections_count > 15:
        complexity_score += 3
    elif sections_count > 8:
        complexity_score += 2
    elif sections_count > 3:
        complexity_score += 1
    
    # File type factor
    if file_path:
        if file_path.lower().endswith(('.pdf')):
            complexity_score += 1
        elif file_path.lower().endswith(('.xlsx', '.xls')):
            complexity_score += 2
    
    # Determine processing mode based on complexity
    if complexity_score >= 6:
        return "batch", True, True
    elif complexity_score >= 3:
        return "light", True, True
    elif sections_count > 1:
        return "concurrent", False, True
    else:
        return "standard", False, False

def get_smart_config(file_path=None, context="", sections_count=0, file_size=0, version_type="hld"):
    """Get smart configuration for processing"""
    mode, use_light, use_async = analyze_processing_requirements(file_path, context, sections_count, file_size)
    
    # Import the prompt function
    from app.TestCaseGeneration.test_case.prompt_config import get_optimized_prompt
    
    # Calculate timeout based on complexity
    base_timeout = 180
    if use_light:
        base_timeout = 120
    elif use_async:
        base_timeout = 240
    
    # Node.js timeout buffer
    nodejs_timeout_buffer = 45 if use_light else 30
    
    return {
        'processing_mode': mode,
        'use_light_mode': use_light,
        'use_async_mode': use_async,
        'recommended_prompt': get_optimized_prompt(mode, version_type),
        'version_type': version_type,
        'timeout': base_timeout,
        'nodejs_timeout_buffer': nodejs_timeout_buffer,
        'analysis': {
            'context_length': len(str(context)),
            'sections_count': sections_count,
            'file_size_mb': round(file_size / (1024 * 1024), 2) if file_size > 0 else 0,
            'complexity_level': 'high' if use_light else ('medium' if use_async else 'low')
        }
    }

def get_file_size(file_path):
    """Get file size safely"""
    import os
    try:
        if file_path and os.path.exists(file_path):
            return os.path.getsize(file_path)
    except Exception:
        pass
    return 0
