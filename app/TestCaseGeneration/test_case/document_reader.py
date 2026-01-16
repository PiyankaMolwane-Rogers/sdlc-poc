"""
Full Document Reader for AI Processing
Reads entire document content without section extraction
"""

import fitz  # PyMuPDF
from docx import Document
import pandas as pd
import os
try:
    import pytesseract
    from PIL import Image
    import io
except ImportError:
    print("⚠️ OCR libraries not installed. Install with: pip install pytesseract pillow")

def read_full_document(file_path: str) -> str:
    """
    Read entire document content as single text string
    """
    try:
        if not os.path.exists(file_path):
            return f"Error: File not found - {file_path}"
        
        file_extension = file_path.lower().split('.')[-1]
        
        if file_extension == 'pdf':
            return _read_pdf_full(file_path)
        elif file_extension in ['docx', 'doc']:
            return _read_word_full(file_path)
        elif file_extension in ['xlsx', 'xls']:
            return _read_excel_full(file_path)
        elif file_extension == 'txt':
            return _read_text_full(file_path)
        else:
            # Try to read as text
            return _read_text_full(file_path)
            
    except Exception as e:
        print(f"❌ Error reading document: {e}")
        return f"Error reading document: {str(e)}"

def _read_pdf_full(file_path: str) -> str:
    """Universal 3-Step Analysis Framework PDF Reader - Enhanced for Company Environment"""
    try:
        doc = fitz.Document(file_path)
        print(f"📄 Processing full PDF: {len(doc)} pages")
        
        # STEP 1: Enhanced text extraction from ALL pages
        full_text = ""
        extracted_pages = 0
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            
            # Multiple extraction methods
            page_text = ""
            
            # Method 1: Standard text extraction
            text1 = page.get_text()
            if text1.strip():
                page_text += text1
            
            # Method 2: Text blocks extraction
            try:
                blocks = page.get_text("blocks")
                for block in blocks:
                    if len(block) >= 5 and block[4].strip():
                        page_text += " " + block[4]
            except:
                pass
            
            # Method 3: Dictionary extraction for structured content
            try:
                text_dict = page.get_text("dict")
                for block in text_dict.get("blocks", []):
                    if "lines" in block:
                        for line in block["lines"]:
                            for span in line.get("spans", []):
                                if span.get("text", "").strip():
                                    page_text += " " + span["text"]
            except:
                pass
            
            if page_text.strip():
                full_text += f"\n=== PAGE {page_num + 1} ===\n{page_text.strip()}\n"
                extracted_pages += 1
        
        doc.close()
        print(f"✅ Extracted text from {extracted_pages}/{len(doc)} pages")
        print(f"📊 Total extracted text length: {len(full_text)} chars")
        
        # FIX: Lower threshold from 100 to 50 chars AND return even minimal content
        if len(full_text.strip()) > 50:
            analyzed_content = _apply_universal_analysis_framework(full_text)
            print(f"✅ PDF analyzed: {len(analyzed_content)} chars with framework")
            return analyzed_content
        elif len(full_text.strip()) > 0:
            # FIX: Return whatever we extracted, don't use fallback
            print(f"⚠️ Minimal extraction ({len(full_text)} chars) but returning actual content")
            return full_text
        
        # FIX: Only use fallback if ZERO content extracted
        print("❌ ZERO content extracted - PDF may be image-only or corrupted")
        return f"ERROR: Could not extract any text from PDF. File may be image-based or corrupted. File: {os.path.basename(file_path)}"
        
    except Exception as e:
        print(f"❌ PDF extraction failed: {e}")
        return f"ERROR: PDF extraction failed: {str(e)}. File: {os.path.basename(file_path)}"

def _read_pdf_ocr_full(file_path: str) -> str:
    """Full OCR-based PDF extraction with Universal Analysis"""
    try:
        import pytesseract
        from PIL import Image
        import io
        import subprocess
        
        # FIX: Return error instead of fake content
        print("❌ OCR not available in this environment")
        return f"ERROR: OCR extraction not available. This PDF appears to be image-based. File: {os.path.basename(file_path)}"
        
        doc = fitz.Document(file_path)
        ocr_text = ""
        
        # Process ALL pages with progress tracking
        total_pages = len(doc)
        print(f"🔍 OCR processing {total_pages} pages...")
        
        for page_num in range(total_pages):
            if page_num % 10 == 0:
                print(f"📄 Processing page {page_num + 1}/{total_pages}")
                
            page = doc.load_page(page_num)
            mat = fitz.Matrix(2, 2)
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes("png")
            
            try:
                image = Image.open(io.BytesIO(img_data))
                page_text = pytesseract.image_to_string(image, lang='eng+fra', config='--psm 6')
                if page_text.strip():
                    ocr_text += f"\n=== PAGE {page_num + 1} ===\n{page_text}\n"
            except Exception as page_error:
                print(f"⚠️ Page {page_num + 1} OCR failed: {page_error}")
                continue
        
        doc.close()
        
        if len(ocr_text.strip()) > 50:
            # Apply Universal Analysis Framework to OCR text
            analyzed_content = _apply_universal_analysis_framework(ocr_text)
            print(f"✅ OCR analyzed: {len(analyzed_content)} chars with framework")
            return analyzed_content
        
        print("❌ OCR extracted insufficient text")
        return f"ERROR: OCR extraction failed - insufficient text extracted. File: {os.path.basename(file_path)}"
        
    except ImportError as e:
        print(f"❌ OCR libraries missing: {e}")
        return f"ERROR: OCR libraries not installed. Cannot process image-based PDFs. File: {os.path.basename(file_path)}"
    except Exception as e:
        print(f"❌ OCR failed: {e}")
        return f"ERROR: OCR processing failed: {str(e)}. File: {os.path.basename(file_path)}"

def _create_enhanced_fallback_content(file_path: str) -> str:
    """DEPRECATED: This function should NOT be used - it creates hallucinated content"""
    import os
    file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
    
    # FIX: Return ERROR message instead of fake content
    error_content = f"""
ERROR: PDF TEXT EXTRACTION FAILED

File: {os.path.basename(file_path)}
Size: {file_size:.2f} MB

This PDF could not be processed because:
1. It may be image-based (scanned document) requiring OCR
2. It may be corrupted or password-protected
3. Text extraction returned insufficient content

ACTION REQUIRED:
- Verify the PDF file is text-based (not scanned)
- Try re-uploading the document
- Contact support if issue persists

NOTE: Test case generation requires readable text content from the HLD document.
"""
    return error_content

def _read_word_full(file_path: str) -> str:
    """Read entire Word document content"""
    try:
        doc = Document(file_path)
        full_text = ""
        
        for paragraph in doc.paragraphs:
            full_text += paragraph.text + "\n"
        
        return full_text.strip()
        
    except Exception as e:
        return f"Error reading Word document: {str(e)}"

def _read_excel_full(file_path: str) -> str:
    """Read entire Excel content"""
    try:
        # Try different engines
        try:
            df = pd.read_excel(file_path)
        except:
            df = pd.read_excel(file_path, engine='openpyxl')
        
        full_text = ""
        
        # Add column headers
        full_text += "Columns: " + ", ".join(str(col) for col in df.columns) + "\n\n"
        
        # Add all data
        for index, row in df.iterrows():
            row_text = " | ".join(str(value) for value in row.values if pd.notna(value))
            if row_text.strip():
                full_text += row_text + "\n"
        
        return full_text.strip()
        
    except Exception as e:
        return f"Error reading Excel: {str(e)}"

def _apply_universal_analysis_framework(content: str) -> str:
    """Universal 3-Step Analysis Framework for Document Processing"""
    
    # STEP 1: Identify Document Intent and Structure
    doc_analysis = "\n=== UNIVERSAL ANALYSIS FRAMEWORK ===\n"
    doc_analysis += "\n🎯 STEP 1: DOCUMENT INTENT & STRUCTURE\n"
    
    # Detect document type
    content_lower = content.lower()
    if any(keyword in content_lower for keyword in ['api', 'endpoint', 'architecture', 'technical design', 'hld', 'lld']):
        doc_analysis += "📋 Document Type: Technical Design Document (HLD/LLD)\n"
    elif any(keyword in content_lower for keyword in ['business requirements', 'user story', 'brd', 'functional requirements']):
        doc_analysis += "📋 Document Type: Business Requirements Document (BRD)\n"
    elif any(keyword in content_lower for keyword in ['user manual', 'guide', 'instructions', 'how to']):
        doc_analysis += "📋 Document Type: User Manual/Guide\n"
    else:
        doc_analysis += "📋 Document Type: Mixed/General Document\n"
    
    # STEP 2: Categorize Information (The Filtering Process)
    doc_analysis += "\n🔍 STEP 2: INFORMATION CATEGORIZATION\n"
    
    categories = {
        'Functional Requirements': ['system shall', 'user can', 'implement', 'feature', 'function'],
        'Data & Validation Rules': ['must be valid', 'maximum length', 'required field', 'format', 'validation'],
        'Business Rules & Logic': ['if then', 'only when', 'cannot', 'allowed', 'rule', 'condition'],
        'Interfaces & Integrations': ['api', 'endpoint', 'sends data', 'receives from', 'integration'],
        'Security & Permissions': ['user role', 'admin', 'access', 'permissions', 'authentication'],
        'Non-Functional Requirements': ['performance', 'response time', 'seconds', 'load', 'scalability']
    }
    
    for category, keywords in categories.items():
        matches = sum(1 for keyword in keywords if keyword in content_lower)
        if matches > 0:
            doc_analysis += f"✅ {category}: {matches} indicators found\n"
    
    # STEP 3: Test Generation Mapping
    doc_analysis += "\n🧪 STEP 3: TEST CASE DERIVATION STRATEGY\n"
    doc_analysis += "• Functional Requirements → Positive & Negative Tests\n"
    doc_analysis += "• Data Rules → Boundary & Format Validation Tests\n"
    doc_analysis += "• Business Rules → Rule Violation Tests\n"
    doc_analysis += "• Security → Permission-Based Tests\n"
    doc_analysis += "• Performance → Load & Response Time Tests\n"
    
    doc_analysis += "\n=== ORIGINAL DOCUMENT CONTENT ===\n"
    
    return doc_analysis + "\n" + content

def _read_text_full(file_path: str) -> str:
    """Read entire text file content"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        return f"Error reading text file: {str(e)}"