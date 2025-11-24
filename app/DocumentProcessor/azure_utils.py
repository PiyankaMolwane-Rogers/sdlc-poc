"""Azure Blob Storage utilities for DocumentProcessor"""
import os
from app.azure_blob_utils import azure_blob_download_as_pdf_path, normalize_azure_url
from app import app

try:
    from pypdf import PdfReader
except ImportError:
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        PdfReader = None

try:
    from docx import Document
except ImportError:
    Document = None

def read_file_azure(azure_url):
    """Read file content from Azure Blob Storage and extract text from PDF"""
    try:
        if not azure_url or azure_url in ["NA", "", None]:
            return None
        
        print(f"\n📖 [read_file_azure] Reading file from: {azure_url}")
        
        # Normalize URL
        azure_url = normalize_azure_url(azure_url)
        
        # Create temp directory
        temp_folder = app.config.get('MODEL_TEMP_FOLDER')
        if not os.path.exists(temp_folder):
            os.makedirs(temp_folder)
        
        # Download file
        local_path = azure_blob_download_as_pdf_path(azure_url, temp_folder)
        print(f"📥 [read_file_azure] Downloaded to: {local_path}")
        
        # Read file content
        if local_path and os.path.exists(local_path):
            # Check file type and extract content accordingly
            if local_path.lower().endswith('.pdf'):
                print(f"📄 [read_file_azure] Extracting text from PDF...")
                if PdfReader is None:
                    print(f"❌ [read_file_azure] PDF reader not available")
                    return None
                
                # Extract text from PDF
                try:
                    reader = PdfReader(local_path)
                    content = ""
                    for page_num, page in enumerate(reader.pages):
                        text = page.extract_text()
                        content += text + "\n"
                        print(f"✅ [read_file_azure] Extracted page {page_num + 1}/{len(reader.pages)}")
                    
                    print(f"✅ [read_file_azure] Total text extracted: {len(content)} chars")
                except Exception as pdf_error:
                    print(f"❌ [read_file_azure] PDF extraction error: {pdf_error}")
                    return None
            
            elif local_path.lower().endswith(('.docx', '.doc')):
                print(f"📄 [read_file_azure] Extracting text from Word document...")
                if Document is None:
                    print(f"❌ [read_file_azure] python-docx not available. Install: pip install python-docx")
                    return None
                
                # Extract text from Word document
                try:
                    doc = Document(local_path)
                    content = ""
                    for para in doc.paragraphs:
                        content += para.text + "\n"
                    
                    # Also extract text from tables
                    for table in doc.tables:
                        for row in table.rows:
                            for cell in row.cells:
                                content += cell.text + "\n"
                    
                    print(f"✅ [read_file_azure] Total text extracted: {len(content)} chars")
                except Exception as docx_error:
                    print(f"❌ [read_file_azure] Word extraction error: {docx_error}")
                    return None
            
            else:
                # Read as text file
                print(f"📝 [read_file_azure] Reading as text file...")
                with open(local_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            
            # Cleanup
            try:
                os.remove(local_path)
                print(f"🗑️ [read_file_azure] Cleaned up temp file")
            except:
                pass
            
            return content
        return None
    except Exception as e:
        print(f"❌ [read_file_azure] Error reading file from Azure: {e}")
        return None
