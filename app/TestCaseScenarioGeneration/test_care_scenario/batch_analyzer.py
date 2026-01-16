"""
Batch AI Page Analyzer - Single API call for all pages
"""
import os
import fitz  # PyMuPDF
from app.ModelAdapter.azure.views import azure_adapter_view

def analyze_document_pages_batch(file_path, context=""):
    """Analyze all document pages in a single batch API call"""
    print(f"\n🚀 [BATCH_ANALYZER] analyze_document_pages_batch() CALLED")
    print(f"📁 [BATCH_ANALYZER] File: {file_path}")
    print(f"📝 [BATCH_ANALYZER] Context length: {len(context)} chars")
    
    try:
        # Extract all pages content
        print(f"📄 [BATCH_ANALYZER] Extracting all pages...")
        all_pages_content = ""
        page_count = 0
        
        if file_path.lower().endswith('.pdf'):
            doc = fitz.Document(file_path)
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                page_text = page.get_text()
                if page_text.strip():
                    all_pages_content += f"\n\n=== PAGE {page_num + 1} ===\n{page_text}"
                    page_count += 1
            doc.close()
        elif file_path.lower().endswith('.docx'):
            # Use python-docx for Word documents
            from docx import Document
            doc = Document(file_path)
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            all_pages_content = "\n\n=== DOCUMENT CONTENT ===\n" + "\n".join(paragraphs)
            page_count = len(paragraphs)
        else:
            # For plain text files
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                all_pages_content = f"\n\n=== DOCUMENT CONTENT ===\n{content}"
                page_count = 1
        
        print(f"📊 [BATCH_ANALYZER] Extracted {page_count} pages, total: {len(all_pages_content)} chars")
        
        # Create batch analysis prompt
        batch_prompt = f"""
BATCH DOCUMENT ANALYSIS FOR TEST CASE GENERATION

CONTEXT: {context}

ANALYZE ALL PAGES BELOW AND EXTRACT ONLY USEFUL CONTENT:

{all_pages_content}

TASK: 
1. Identify pages/sections with testable content (requirements, functionality, processes)
2. Skip administrative/legal boilerplate pages
3. Combine all useful content into single response

RETURN FORMAT:
USEFUL_CONTENT:
[Combined content from all useful pages - include specific requirements, processes, functionality that can be tested]

ANALYSIS_SUMMARY:
- Total pages analyzed: {page_count}
- Useful pages: [list page numbers]
- Skipped pages: [list page numbers with reasons]
- Key testable areas: [list main functional areas found]
"""
        
        print(f"🤖 [BATCH_ANALYZER] Calling azure_adapter_view with batch prompt...")
        print(f"📏 [BATCH_ANALYZER] Batch prompt length: {len(batch_prompt)} chars")
        
        # Single API call for all pages
        response = azure_adapter_view(batch_prompt)
        
        print(f"✅ [BATCH_ANALYZER] Batch analysis completed")
        print(f"📊 [BATCH_ANALYZER] Response length: {len(response) if response else 0} chars")
        
        if response and "USEFUL_CONTENT:" in response:
            # Extract useful content from response
            useful_content = response.split("USEFUL_CONTENT:")[1].split("ANALYSIS_SUMMARY:")[0].strip()
            print(f"📋 [BATCH_ANALYZER] Extracted useful content: {len(useful_content)} chars")
            return useful_content
        else:
            print(f"⚠️ [BATCH_ANALYZER] No useful content found in response")
            return all_pages_content  # Fallback to all content
            
    except Exception as e:
        print(f"❌ [BATCH_ANALYZER] Error: {e}")
        # Fallback: try to extract content based on file type
        try:
            if file_path.lower().endswith('.docx'):
                from docx import Document
                doc = Document(file_path)
                fallback_content = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])[:10000]
            else:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    fallback_content = f.read()[:10000]
            print(f"🔄 [BATCH_ANALYZER] Using fallback content: {len(fallback_content)} chars")
            return fallback_content
        except:
            return "Error reading document content"