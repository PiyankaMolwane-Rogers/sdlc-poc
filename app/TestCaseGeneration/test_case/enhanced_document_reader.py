"""
Enhanced Document Reader with URL Fetching
Integrates URL fetching into existing document reading flow
"""

import os
import pandas as pd
import fitz  # PyMuPDF
from docx import Document
from .url_fetcher import UniversalURLFetcher

class EnhancedDocumentReader:
    """Document reader that fetches URL content automatically"""
    
    def __init__(self, enable_url_fetching=True):
        self.enable_url_fetching = enable_url_fetching
        self.url_fetcher = UniversalURLFetcher() if enable_url_fetching else None
    
    def extract_text_with_urls(self, file_path: str) -> str:
        """Extract text from file and fetch any URLs found"""
        print(f"\n📖 [ENHANCED_READER] Reading file: {file_path}")
        
        # Step 1: Extract base text from file
        base_text = self._extract_base_text(file_path)
        if base_text.startswith("Error"):
            return base_text
        
        print(f"   📄 Base text extracted: {len(base_text)} chars")
        
        # Step 2: Check for URLs and fetch if enabled
        if self.enable_url_fetching and self.url_fetcher:
            if self._has_urls(base_text):
                print(f"   🔗 URLs detected, fetching content...")
                enhanced_text = self.url_fetcher.extract_and_fetch_urls(base_text)
                print(f"   ✅ Enhanced text ready: {len(enhanced_text)} chars")
                return enhanced_text
            else:
                print(f"   ℹ️ No URLs found in document")
        
        return base_text
    
    def _extract_base_text(self, file_path: str) -> str:
        """Extract text from file (existing logic)"""
        if not os.path.exists(file_path):
            return f"Error: File not found: {file_path}"
        
        file_ext = file_path.lower().split('.')[-1]
        
        try:
            if file_ext == 'pdf':
                return self._extract_pdf_text(file_path)
            elif file_ext in ['xlsx', 'xls']:
                return self._extract_excel_text(file_path)
            elif file_ext in ['docx', 'doc']:
                return self._extract_word_text(file_path)
            else:  # Text files
                return self._extract_text_file(file_path)
                
        except Exception as e:
            return f"Error reading file: {str(e)}"
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF"""
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    
    def _extract_excel_text(self, file_path: str) -> str:
        """Extract text from Excel"""
        df = pd.read_excel(file_path)
        text = ""
        for col in df.columns:
            text += f"{col}:\n"
            text += "\n".join(df[col].astype(str).tolist())
            text += "\n\n"
        return text
    
    def _extract_word_text(self, file_path: str) -> str:
        """Extract text from Word document"""
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    def _extract_text_file(self, file_path: str) -> str:
        """Extract text from text file"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    def _has_urls(self, text: str) -> bool:
        """Check if text contains URLs"""
        import re
        url_pattern = r'https?://[^\s<>"\']+|www\.[^\s<>"\']+|ftp://[^\s<>"\']+|sharepoint[^\s]*'
        return bool(re.search(url_pattern, text, re.IGNORECASE))
    
    def get_url_stats(self) -> dict:
        """Get statistics about URL fetching"""
        if self.url_fetcher:
            return {
                'cache_size': len(self.url_fetcher.cache),
                'cached_urls': list(self.url_fetcher.cache.keys())
            }
        return {'url_fetching': 'disabled'}