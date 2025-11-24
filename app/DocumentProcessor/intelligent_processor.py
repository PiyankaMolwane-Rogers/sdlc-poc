"""
Intelligent Document Processor with OCR, Image Understanding, and LLM-based Content Filtering
Extracts ONLY real content from documents, removes unwanted elements like logos, headers, footers
"""

import os
from typing import List, Dict, Any
from app.DocumentProcessor.advanced_document_processor import AdvancedDocumentProcessor

class IntelligentDocumentProcessor:
    """
    Intelligent processor that:
    1. Extracts content from ANY document type (PDF, images, scanned docs, tables)
    2. Uses LLM to identify and remove unwanted content (logos, headers, footers, etc.)
    3. Returns ONLY functional content needed for document generation
    """
    
    def __init__(self, llm_function=None):
        """
        Initialize intelligent processor
        
        Args:
            llm_function: Function to call LLM for content analysis
        """
        self.llm_function = llm_function
        self.advanced_processor = AdvancedDocumentProcessor(
            max_workers=3,
            chunk_size=3000,
            enable_ocr=True
        )
    
    def process_document(self, file_path: str, context: str = "") -> Dict[str, Any]:
        """
        Main entry point - process document with intelligence
        
        Args:
            file_path: Path to document
            context: Additional context for processing
            
        Returns:
            Dict with cleaned content and metadata
        """
        print(f"\n{'='*80}")
        print(f"🧠 [INTELLIGENT_PROCESSOR] Starting intelligent document processing")
        print(f"📄 File: {os.path.basename(file_path)}")
        print(f"{'='*80}\n")
        
        # Step 1: Extract ALL content using advanced processor (with OCR)
        print("📥 Step 1: Extracting all content (text, images, tables, OCR)...")
        raw_pages = self.advanced_processor.process_document(file_path)
        print(f"✅ Extracted {len(raw_pages)} pages\n")
        
        # Step 2: Analyze and filter content using LLM
        print("🧠 Step 2: Analyzing content with LLM to remove unwanted elements...")
        filtered_pages = self._filter_unwanted_content(raw_pages, context)
        print(f"✅ Filtered to {len(filtered_pages)} pages with functional content\n")
        
        # Step 3: Combine and structure content
        print("📋 Step 3: Structuring final content...")
        final_content = self._structure_content(filtered_pages)
        print(f"✅ Final content: {len(final_content)} characters\n")
        
        result = {
            'content': final_content,
            'pages_processed': len(raw_pages),
            'pages_with_content': len(filtered_pages),
            'metadata': {
                'total_images': sum(len(p.get('images', [])) for p in raw_pages),
                'total_tables': sum(len(p.get('tables', [])) for p in raw_pages),
                'ocr_pages': sum(1 for p in raw_pages if p.get('has_scanned_content', False))
            }
        }
        
        print(f"📊 Processing Summary:")
        print(f"   Total pages: {result['pages_processed']}")
        print(f"   Pages with content: {result['pages_with_content']}")
        print(f"   Images processed: {result['metadata']['total_images']}")
        print(f"   Tables extracted: {result['metadata']['total_tables']}")
        print(f"   OCR pages: {result['metadata']['ocr_pages']}")
        print(f"   Final content length: {len(final_content)} chars\n")
        
        return result
    
    def _filter_unwanted_content(self, pages: List[Dict], context: str) -> List[Dict]:
        """
        Use LLM to intelligently filter out unwanted content
        """
        filtered_pages = []
        
        for page in pages:
            page_num = page.get('page_number', 0)
            text = page.get('text', '').strip()
            images = page.get('images', [])
            tables = page.get('tables', [])
            
            if not text and not images and not tables:
                print(f"   ⏭️ Page {page_num}: Empty, skipping")
                continue
            
            # Analyze page content with LLM
            analysis = self._analyze_page_content(text, images, tables, page_num, context)
            
            if analysis['is_functional']:
                filtered_page = {
                    'page_number': page_num,
                    'text': analysis['cleaned_text'],
                    'images': analysis['functional_images'],
                    'tables': analysis['functional_tables'],
                    'content_type': analysis['content_type']
                }
                filtered_pages.append(filtered_page)
                print(f"   ✅ Page {page_num}: {analysis['content_type']} - Kept")
            else:
                print(f"   ❌ Page {page_num}: {analysis['reason']} - Removed")
        
        return filtered_pages
    
    def _analyze_page_content(self, text: str, images: List, tables: List, 
                             page_num: int, context: str) -> Dict:
        """
        Analyze page content to determine if it's functional or unwanted
        """
        # Quick heuristic checks first (fast)
        if self._is_obviously_unwanted(text):
            return {
                'is_functional': False,
                'reason': 'Header/Footer/Copyright',
                'cleaned_text': '',
                'functional_images': [],
                'functional_tables': [],
                'content_type': 'unwanted'
            }
        
        # If LLM function available, use it for intelligent analysis
        if self.llm_function and len(text) > 50:
            return self._llm_analyze_content(text, images, tables, context)
        
        # Fallback: Basic analysis
        return self._basic_analyze_content(text, images, tables)
    
    def _is_obviously_unwanted(self, text: str) -> bool:
        """
        Quick check for obviously unwanted content
        """
        if not text or len(text.strip()) < 20:
            return True
        
        text_lower = text.lower().strip()
        
        # Unwanted patterns
        unwanted_patterns = [
            # Legal/Copyright
            'copyright ©', '© copyright', 'all rights reserved', 
            'confidential', 'proprietary', 'trademark',
            
            # Headers/Footers
            'page \\d+ of \\d+', '^\\d+$', 'page \\d+',
            
            # Document metadata
            'document id:', 'version:', 'date:', 'author:',
            'prepared by:', 'reviewed by:', 'approved by:',
            
            # Signatures
            'signature:', 'signed:', 'date signed:',
            
            # Watermarks
            'draft', 'confidential draft', 'internal use only'
        ]
        
        import re
        for pattern in unwanted_patterns:
            if re.search(pattern, text_lower):
                # Check if this is the ONLY content
                if len(text_lower) < 100:
                    return True
        
        return False
    
    def _llm_analyze_content(self, text: str, images: List, tables: List, 
                            context: str) -> Dict:
        """
        Use LLM to intelligently analyze content with DEEP understanding
        """
        # Build comprehensive analysis prompt
        prompt = f"""You are an expert document analyzer. Analyze this page and determine if it contains ACTUAL FUNCTIONAL CONTENT needed for technical implementation.

**Context**: {context if context else 'Technical document processing'}

**Page Content**:
{text[:2000]}

**Images**: {len(images)} image(s)
**Tables**: {len(tables)} table(s)

**CRITICAL ANALYSIS RULES**:

1. **UNWANTED Content** (Mark as UNWANTED):
   - Title pages, cover pages
   - Table of contents
   - Document revision history
   - Signature pages, acceptance forms
   - Copyright, trademarks, disclaimers
   - Headers, footers, page numbers
   - Company logos, watermarks
   - Empty forms with just field names

2. **FUNCTIONAL Content** (Mark as FUNCTIONAL):
   - Actual requirements ("The system must...", "User shall...")
   - Technical specifications with details
   - API endpoints with URLs, parameters
   - Cookie names, domains, configurations
   - Implementation steps, procedures
   - Business logic, workflows
   - Data models, schemas
   - Code examples, configurations

**ANALYZE THIS PAGE**:
- Does it contain ACTUAL implementation details?
- Does it have specific technical data (URLs, cookie names, configurations)?
- Or is it just metadata (title, TOC, history, legal text)?

**Response Format** (JSON only):
{{
    "classification": "FUNCTIONAL" or "UNWANTED",
    "reason": "Specific reason based on content analysis",
    "content_type": "requirements|specifications|implementation|metadata|legal|unwanted",
    "key_elements": ["specific", "technical", "elements", "found"],
    "has_implementation_details": true/false
}}

Respond ONLY with valid JSON."""

        try:
            response = self.llm_function(prompt)
            
            # Parse LLM response
            import json
            import re
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())
                
                is_functional = analysis.get('classification', 'UNWANTED') == 'FUNCTIONAL'
                has_implementation = analysis.get('has_implementation_details', False)
                
                # Double-check: Even if classified as functional, verify it has real details
                if is_functional and not has_implementation:
                    # Re-classify as unwanted if no implementation details
                    is_functional = False
                    analysis['reason'] = "No actual implementation details found"
                
                return {
                    'is_functional': is_functional,
                    'reason': analysis.get('reason', 'LLM analysis'),
                    'cleaned_text': text.strip(),
                    'functional_images': images if is_functional else [],
                    'functional_tables': tables if is_functional else [],
                    'content_type': analysis.get('content_type', 'unknown'),
                    'key_elements': analysis.get('key_elements', [])
                }
        except Exception as e:
            print(f"   ⚠️ LLM analysis failed: {e}, using basic analysis")
        
        # Fallback to basic analysis
        return self._basic_analyze_content(text, images, tables)
    
    def _basic_analyze_content(self, text: str, images: List, tables: List) -> Dict:
        """
        Basic content analysis without LLM
        """
        text_lower = text.lower()
        
        # Functional indicators
        functional_keywords = [
            'requirement', 'specification', 'feature', 'function', 'api', 'endpoint',
            'process', 'workflow', 'data', 'model', 'interface', 'system', 'component',
            'shall', 'must', 'should', 'will', 'can', 'may',
            'request', 'response', 'payload', 'parameter', 'field', 'attribute',
            'business', 'user', 'customer', 'transaction', 'operation'
        ]
        
        functional_score = sum(1 for kw in functional_keywords if kw in text_lower)
        
        # Unwanted indicators
        unwanted_keywords = [
            'copyright', 'trademark', 'confidential', 'proprietary',
            'signature', 'signed by', 'approved by', 'page number'
        ]
        
        unwanted_score = sum(1 for kw in unwanted_keywords if kw in text_lower)
        
        # Decision
        is_functional = (functional_score > unwanted_score) and (len(text) > 50 or tables or images)
        
        # Determine content type
        content_type = 'unknown'
        if 'api' in text_lower or 'endpoint' in text_lower:
            content_type = 'api_docs'
        elif 'requirement' in text_lower:
            content_type = 'requirements'
        elif 'data' in text_lower or 'model' in text_lower:
            content_type = 'data_model'
        elif 'process' in text_lower or 'workflow' in text_lower:
            content_type = 'business_process'
        elif is_functional:
            content_type = 'specifications'
        else:
            content_type = 'unwanted'
        
        return {
            'is_functional': is_functional,
            'reason': f'Functional score: {functional_score}, Unwanted score: {unwanted_score}',
            'cleaned_text': text,
            'functional_images': images if is_functional else [],
            'functional_tables': tables if is_functional else [],
            'content_type': content_type
        }
    
    def _structure_content(self, filtered_pages: List[Dict]) -> str:
        """
        Structure filtered content into final format
        """
        structured_content = []
        
        for page in filtered_pages:
            page_num = page.get('page_number', 0)
            text = page.get('text', '')
            images = page.get('images', [])
            tables = page.get('tables', [])
            content_type = page.get('content_type', 'unknown')
            
            # Add page header
            structured_content.append(f"\n{'='*80}")
            structured_content.append(f"PAGE {page_num} - {content_type.upper()}")
            structured_content.append(f"{'='*80}\n")
            
            # Add text content
            if text:
                structured_content.append(text)
                structured_content.append("")
            
            # Add image OCR content
            for img in images:
                img_text = img.get('text_in_image', '').strip()
                if img_text:
                    structured_content.append(f"\n[IMAGE {img['index']} CONTENT]:")
                    structured_content.append(img_text)
                    structured_content.append("")
            
            # Add table content
            for table in tables:
                table_data = table.get('data', '')
                if table_data:
                    structured_content.append(f"\n[TABLE {table['index']}]:")
                    structured_content.append(table_data)
                    structured_content.append("")
        
        return '\n'.join(structured_content)


def process_document_intelligently(file_path: str, context: str = "", 
                                   llm_function=None) -> Dict[str, Any]:
    """
    Convenience function to process document with intelligence
    
    Args:
        file_path: Path to document
        context: Additional context
        llm_function: Optional LLM function for content analysis
        
    Returns:
        Dict with processed content and metadata
    """
    processor = IntelligentDocumentProcessor(llm_function=llm_function)
    return processor.process_document(file_path, context)
