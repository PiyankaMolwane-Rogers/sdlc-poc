"""
Advanced Document Processor - Page-by-Page Extraction
Extracts text, images, tables from PDF/DOCX using FREE libraries
Handles large documents with chunking, parallel processing, and rate limiting
"""

import os
import io
import time
import asyncio
import concurrent.futures
from typing import List, Dict, Any, Tuple
from collections import OrderedDict
from hashlib import md5

# FREE libraries for document processing
try:
    import fitz  # PyMuPDF - FREE
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False
    print("⚠️ PyMuPDF not available. Install: pip install PyMuPDF")

try:
    from PIL import Image
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False
    print("⚠️ Pillow not available. Install: pip install Pillow")

try:
    import pytesseract
    OCR_AVAILABLE = True
    
    # Set Tesseract path - WORKSPACE RELATIVE PATH (works in AKS/Docker)
    import os
    
    # Get the workspace directory (project root)
    workspace_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # PRIORITY 1: Workspace Tesseract (for Docker/AKS deployment)
    workspace_tesseract = os.path.join(workspace_dir, 'tesseract', 'tesseract.exe')
    workspace_tessdata = os.path.join(workspace_dir, 'tessdata')
    
    # PRIORITY 2: Local machine paths (for development)
    local_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Tesseract-OCR\tesseract.exe',
        r'C:\Users\Molwane.Priyanka\AppData\Local\Programs\Tesseract-OCR\tesseract.exe',
    ]
    
    # Try workspace path FIRST (for AKS/Docker)
    tesseract_found = False
    
    if os.path.exists(workspace_tesseract):
        pytesseract.pytesseract.tesseract_cmd = workspace_tesseract
        if os.path.exists(workspace_tessdata):
            os.environ['TESSDATA_PREFIX'] = workspace_tessdata
            print(f"✅ [WORKSPACE] Tesseract found at: {workspace_tesseract}")
            print(f"✅ [WORKSPACE] Using tessdata: {workspace_tessdata}")
        else:
            print(f"✅ [WORKSPACE] Tesseract found at: {workspace_tesseract}")
        tesseract_found = True
    else:
        # Fallback to local machine paths (for development)
        for path in local_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                print(f"✅ [LOCAL] Tesseract found at: {path}")
                
                # Check for workspace tessdata even with local tesseract
                if os.path.exists(workspace_tessdata):
                    os.environ['TESSDATA_PREFIX'] = workspace_tessdata
                    print(f"✅ [LOCAL] Using workspace tessdata: {workspace_tessdata}")
                else:
                    print(f"✅ [LOCAL] Using default tessdata from installation")
                
                tesseract_found = True
                break
    
    if not tesseract_found:
        print("⚠️ Tesseract executable not found")
        print(f"   Expected workspace path: {workspace_tesseract}")
        print(f"   Please place tesseract.exe in: {os.path.join(workspace_dir, 'tesseract')}")
        print(f"   Or install Tesseract on local machine for development")
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️ pytesseract not available. Install: pip install pytesseract")

try:
    from docx import Document
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    print("⚠️ python-docx not available. Install: pip install python-docx")


class AdvancedDocumentProcessor:
    """
    Advanced document processor with page-by-page extraction
    Maintains order, handles rate limits, uses parallel processing
    """
    
    def __init__(self, max_workers=3, chunk_size=3000, enable_ocr=False):
        """
        Initialize processor
        
        Args:
            max_workers: Number of parallel workers (default: 3)
            chunk_size: Max characters per chunk for LLM (default: 3000)
            enable_ocr: Enable OCR for images/scanned pages (default: False - DISABLED)
        """
        self.max_workers = max_workers
        self.chunk_size = chunk_size
        self.enable_ocr = enable_ocr  # OCR DISABLED by default
        self.processed_images = set()  # Track processed images to avoid duplicates
        
    def process_document(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Main entry point - process any document type
        Returns ordered list of page contents
        """
        print(f"\n{'='*80}")
        print(f"🚀 [ADVANCED_PROCESSOR] Starting document processing")
        print(f"📄 File: {os.path.basename(file_path)}")
        print(f"⚙️ Workers: {self.max_workers}, Chunk size: {self.chunk_size}, OCR: {self.enable_ocr}")
        print(f"{'='*80}\n")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_ext = file_path.lower().split('.')[-1]
        
        if file_ext == 'pdf':
            return self._process_pdf(file_path)
        elif file_ext in ['docx', 'doc']:
            return self._process_docx(file_path)
        elif file_ext == 'txt':
            return self._process_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    def _process_pdf(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Process PDF page-by-page with parallel processing"""
        if not PYMUPDF_AVAILABLE:
            raise ImportError("PyMuPDF is required for PDF processing")
        
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        print(f"📚 PDF has {total_pages} pages")
        
        # Process pages in parallel while maintaining order
        pages_content = [None] * total_pages  # Pre-allocate list to maintain order
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all pages for processing
            future_to_page = {
                executor.submit(self._process_pdf_page, doc, page_num): page_num
                for page_num in range(total_pages)
            }
            
            # Collect results in order
            for future in concurrent.futures.as_completed(future_to_page):
                page_num = future_to_page[future]
                try:
                    page_content = future.result()
                    pages_content[page_num] = page_content  # Maintain order
                    print(f"✅ Page {page_num + 1}/{total_pages} processed")
                except Exception as e:
                    print(f"❌ Error processing page {page_num + 1}: {e}")
                    pages_content[page_num] = {
                        'page_number': page_num + 1,
                        'text': f"[Error processing page: {str(e)}]",
                        'images': [],
                        'tables': [],
                        'has_scanned_content': False
                    }
        
        doc.close()
        print(f"✅ All {total_pages} pages processed\n")
        return pages_content
    
    def _process_pdf_page(self, doc, page_num: int) -> Dict[str, Any]:
        """Process single PDF page - extracts text, images, tables"""
        page = doc[page_num]
        page_content = {
            'page_number': page_num + 1,
            'text': '',
            'images': [],
            'tables': [],
            'has_scanned_content': False
        }
        
        # ===== STEP 1: Extract Text (Multiple Methods) =====
        text_methods = []
        
        # Method 1: Standard text extraction
        text1 = page.get_text()
        text_methods.append(text1)
        
        # Method 2: Text blocks
        try:
            blocks = page.get_text("blocks")
            text2 = " ".join([block[4] for block in blocks if len(block) >= 5])
            text_methods.append(text2)
        except:
            pass
        
        # Method 3: Dictionary extraction
        try:
            text_dict = page.get_text("dict")
            text3_parts = []
            for block in text_dict.get("blocks", []):
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line.get("spans", []):
                            if span.get("text", "").strip():
                                text3_parts.append(span["text"])
            text3 = " ".join(text3_parts)
            text_methods.append(text3)
        except:
            pass
        
        # Use the longest extracted text
        extracted_text = max(text_methods, key=len) if text_methods else ""
        
        # Use extracted text directly (OCR disabled)
        page_content['text'] = extracted_text
        
        # Mark if page has little text (but don't OCR)
        if len(extracted_text.strip()) < 50:
            page_content['has_scanned_content'] = True
        
        # ===== STEP 2: Extract Images =====
        try:
            image_list = page.get_images(full=True)
            for img_index, img in enumerate(image_list):
                try:
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    
                    if base_image:
                        img_bytes = base_image["image"]
                        img_hash = md5(img_bytes).hexdigest()
                        
                        # Skip duplicate images
                        if img_hash in self.processed_images:
                            continue
                        self.processed_images.add(img_hash)
                        
                        # Skip OCR - just record image presence
                        page_content['images'].append({
                            'index': img_index + 1,
                            'text_in_image': '',  # OCR disabled
                            'hash': img_hash
                        })
                except Exception as e:
                    print(f"⚠️ Error extracting image {img_index + 1} from page {page_num + 1}: {e}")
        except Exception as e:
            print(f"⚠️ Error getting images from page {page_num + 1}: {e}")
        
        # ===== STEP 3: Extract Tables =====
        try:
            # Method 1: PyMuPDF table detection (if available)
            try:
                tabs = page.find_tables()
                for table_idx, table in enumerate(tabs):
                    table_data = table.extract()
                    if table_data:
                        # Convert to markdown-like format
                        table_text = self._table_to_text(table_data)
                        page_content['tables'].append({
                            'index': table_idx + 1,
                            'data': table_text,
                            'rows': len(table_data),
                            'cols': len(table_data[0]) if table_data else 0
                        })
            except:
                pass
            
            # Method 2: Text-based table detection (fallback)
            if not page_content['tables']:
                table_lines = self._detect_text_tables(extracted_text)
                if table_lines:
                    page_content['tables'].append({
                        'index': 1,
                        'data': '\n'.join(table_lines),
                        'rows': len(table_lines),
                        'cols': 'unknown'
                    })
        except Exception as e:
            print(f"⚠️ Error extracting tables from page {page_num + 1}: {e}")
        
        return page_content
    
    def _process_docx(self, docx_path: str) -> List[Dict[str, Any]]:
        """Process DOCX document"""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx is required for DOCX processing")
        
        doc = Document(docx_path)
        all_content = []
        element_num = 0
        
        print(f"📚 Processing DOCX with {len(doc.element.body)} elements")
        
        for element in doc.element.body:
            element_num += 1
            
            # Text paragraphs
            if isinstance(element, CT_P):
                para = Paragraph(element, doc)
                if para.text.strip():
                    all_content.append({
                        'type': 'text',
                        'element_number': element_num,
                        'content': para.text,
                        'images': [],
                        'tables': []
                    })
            
            # Tables
            elif isinstance(element, CT_Tbl):
                table = Table(element, doc)
                table_data = []
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data.append(row_data)
                
                table_text = self._table_to_text(table_data)
                all_content.append({
                    'type': 'table',
                    'element_number': element_num,
                    'content': table_text,
                    'images': [],
                    'tables': [{
                        'index': 1,
                        'data': table_text,
                        'rows': len(table_data),
                        'cols': len(table_data[0]) if table_data else 0
                    }]
                })
        
        # Extract images from DOCX
        image_num = 0
        for rel in doc.part.rels.values():
            if "image" in rel.target_ref:
                image_num += 1
                image_data = rel.target_part.blob
                
                # Skip OCR - just record image presence
                all_content.append({
                    'type': 'image',
                    'element_number': element_num + image_num,
                    'content': f"[Image {image_num}]",
                    'images': [{
                        'index': image_num,
                        'text_in_image': '',  # OCR disabled
                        'hash': md5(image_data).hexdigest()
                    }],
                    'tables': []
                })
        
        print(f"✅ DOCX processed: {len(all_content)} elements\n")
        return all_content
    
    def _process_text(self, text_path: str) -> List[Dict[str, Any]]:
        """Process plain text file"""
        with open(text_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        return [{
            'page_number': 1,
            'text': content,
            'images': [],
            'tables': [],
            'has_scanned_content': False
        }]
    
    def _table_to_text(self, table_data: List[List[str]]) -> str:
        """Convert table data to readable text format"""
        if not table_data:
            return ""
        
        # Simple markdown-like table format
        lines = []
        for row in table_data:
            lines.append(" | ".join(str(cell) for cell in row))
        
        return "\n".join(lines)
    
    def _detect_text_tables(self, text: str) -> List[str]:
        """Detect table-like structures in text"""
        lines = text.split('\n')
        table_lines = []
        
        for line in lines:
            # Detect lines with multiple spaces/tabs (table-like)
            if line.count('  ') > 2 or line.count('\t') > 1:
                table_lines.append(line)
        
        return table_lines if len(table_lines) > 2 else []
    
    def combine_pages_content(self, pages_content: List[Dict[str, Any]]) -> str:
        """
        Combine all pages content into single string
        Maintains order and includes all extracted information
        """
        combined = ""
        
        for page in pages_content:
            if 'page_number' in page:
                # PDF format
                combined += f"\n\n{'='*80}\n"
                combined += f"PAGE {page['page_number']}\n"
                combined += f"{'='*80}\n\n"
                
                # Add text
                if page['text']:
                    combined += page['text'] + "\n"
                
                # Add image descriptions
                for img in page['images']:
                    if img['text_in_image']:
                        combined += f"\n[IMAGE {img['index']} CONTENT]: {img['text_in_image']}\n"
                
                # Add tables
                for table in page['tables']:
                    combined += f"\n[TABLE {table['index']}]:\n{table['data']}\n"
            
            elif 'element_number' in page:
                # DOCX format
                combined += f"\n[ELEMENT {page['element_number']}]: "
                combined += page['content'] + "\n"
                
                # Add image descriptions
                for img in page['images']:
                    if img['text_in_image']:
                        combined += f"[IMAGE CONTENT]: {img['text_in_image']}\n"
                
                # Add tables
                for table in page['tables']:
                    combined += f"[TABLE]:\n{table['data']}\n"
        
        return combined
    
    def chunk_content(self, content: str, max_chunk_size: int = None) -> List[str]:
        """
        Split content into chunks for LLM processing
        Maintains context and avoids breaking mid-sentence
        """
        if max_chunk_size is None:
            max_chunk_size = self.chunk_size
        
        if len(content) <= max_chunk_size:
            return [content]
        
        chunks = []
        current_chunk = ""
        
        # Split by pages first
        pages = content.split("="*80)
        
        for page in pages:
            if len(current_chunk) + len(page) <= max_chunk_size:
                current_chunk += "="*80 + page
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = "="*80 + page
        
        if current_chunk:
            chunks.append(current_chunk)
        
        print(f"📦 Content split into {len(chunks)} chunks")
        return chunks


# Rate limiting helper
class RateLimiter:
    """Simple rate limiter with exponential backoff"""
    
    def __init__(self, max_retries=3, base_delay=1.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.call_times = []
        self.min_interval = 1.0  # Minimum 1 second between calls
    
    def wait_if_needed(self):
        """Wait if we're calling too frequently"""
        now = time.time()
        
        # Remove old call times (older than 60 seconds)
        self.call_times = [t for t in self.call_times if now - t < 60]
        
        # If we have recent calls, wait
        if self.call_times:
            time_since_last = now - self.call_times[-1]
            if time_since_last < self.min_interval:
                wait_time = self.min_interval - time_since_last
                print(f"⏳ Rate limiting: waiting {wait_time:.2f}s")
                time.sleep(wait_time)
        
        self.call_times.append(time.time())
    
    def retry_with_backoff(self, func, *args, **kwargs):
        """Retry function with exponential backoff"""
        for attempt in range(self.max_retries):
            try:
                self.wait_if_needed()
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise
                
                wait_time = self.base_delay * (2 ** attempt)
                print(f"⚠️ Attempt {attempt + 1} failed: {e}")
                print(f"⏳ Retrying in {wait_time}s...")
                time.sleep(wait_time)
