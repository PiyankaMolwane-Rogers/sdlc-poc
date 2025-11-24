"""
Advanced Azure Utils - Integration with Advanced Document Processor
Replaces simple text extraction with comprehensive page-by-page processing
"""

import os
from app.azure_blob_utils import azure_blob_download_as_pdf_path, normalize_azure_url
from app import app
from app.DocumentProcessor.advanced_document_processor import (
    AdvancedDocumentProcessor,
    RateLimiter
)


def read_file_azure_advanced(azure_url, enable_ocr=True, max_workers=3, chunk_size=3000):
    """
    Advanced file reader with comprehensive extraction
    
    Args:
        azure_url: Azure blob URL or local file path
        enable_ocr: Enable OCR for images/scanned pages (default: True)
        max_workers: Number of parallel workers (default: 3)
        chunk_size: Max characters per chunk (default: 3000)
    
    Returns:
        str: Combined content from all pages with text, images, tables
    """
    try:
        if not azure_url or azure_url in ["NA", "", None]:
            return None
        
        print(f"\n{'='*80}")
        print(f"🚀 [ADVANCED_AZURE_UTILS] Starting advanced file processing")
        print(f"📄 URL: {str(azure_url)[:100]}...")
        print(f"⚙️ OCR: {enable_ocr}, Workers: {max_workers}, Chunk: {chunk_size}")
        print(f"{'='*80}\n")
        
        # Normalize URL
        azure_url = normalize_azure_url(azure_url)
        
        # Create temp directory
        temp_folder = app.config.get('MODEL_TEMP_FOLDER')
        if not os.path.exists(temp_folder):
            os.makedirs(temp_folder)
        
        # Download file
        local_path = azure_blob_download_as_pdf_path(azure_url, temp_folder)
        print(f"📥 Downloaded to: {local_path}")
        
        if not local_path or not os.path.exists(local_path):
            print(f"❌ File not found after download")
            return None
        
        # Initialize advanced processor
        processor = AdvancedDocumentProcessor(
            max_workers=max_workers,
            chunk_size=chunk_size,
            enable_ocr=enable_ocr
        )
        
        # Process document page-by-page
        pages_content = processor.process_document(local_path)
        
        # Combine all content
        combined_content = processor.combine_pages_content(pages_content)
        
        print(f"\n{'='*80}")
        print(f"✅ [ADVANCED_AZURE_UTILS] Processing complete")
        print(f"📊 Total content length: {len(combined_content)} characters")
        print(f"📄 Pages/Elements processed: {len(pages_content)}")
        print(f"{'='*80}\n")
        
        # Cleanup temp file
        try:
            os.remove(local_path)
            print(f"🗑️ Cleaned up temp file")
        except:
            pass
        
        return combined_content
        
    except Exception as e:
        print(f"❌ [ADVANCED_AZURE_UTILS] Error: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return None


def read_file_azure_chunked(azure_url, enable_ocr=True, max_workers=3, chunk_size=3000):
    """
    Advanced file reader that returns content in chunks
    Useful for very large documents to avoid LLM token limits
    
    Args:
        azure_url: Azure blob URL or local file path
        enable_ocr: Enable OCR for images/scanned pages
        max_workers: Number of parallel workers
        chunk_size: Max characters per chunk
    
    Returns:
        List[str]: List of content chunks
    """
    try:
        # Get full content first
        full_content = read_file_azure_advanced(
            azure_url,
            enable_ocr=enable_ocr,
            max_workers=max_workers,
            chunk_size=chunk_size
        )
        
        if not full_content:
            return []
        
        # Initialize processor for chunking
        processor = AdvancedDocumentProcessor(chunk_size=chunk_size)
        
        # Split into chunks
        chunks = processor.chunk_content(full_content, max_chunk_size=chunk_size)
        
        print(f"📦 Content split into {len(chunks)} chunks for processing")
        
        return chunks
        
    except Exception as e:
        print(f"❌ Error in chunked reading: {e}")
        return []


def process_with_rate_limiting(llm_function, content_chunks, rate_limiter=None):
    """
    Process content chunks with rate limiting
    
    Args:
        llm_function: Function to call for each chunk (should accept content string)
        content_chunks: List of content chunks to process
        rate_limiter: RateLimiter instance (creates new if None)
    
    Returns:
        List of LLM responses in order
    """
    if rate_limiter is None:
        rate_limiter = RateLimiter(max_retries=3, base_delay=1.0)
    
    responses = []
    
    for i, chunk in enumerate(content_chunks):
        print(f"\n📤 Processing chunk {i+1}/{len(content_chunks)}")
        
        try:
            # Use rate limiter with retry
            response = rate_limiter.retry_with_backoff(llm_function, chunk)
            responses.append(response)
            print(f"✅ Chunk {i+1} processed successfully")
            
        except Exception as e:
            print(f"❌ Error processing chunk {i+1}: {e}")
            responses.append(f"[Error processing chunk {i+1}: {str(e)}]")
    
    return responses


def combine_llm_responses(responses: list) -> str:
    """
    Combine multiple LLM responses into single coherent output
    
    Args:
        responses: List of LLM response strings
    
    Returns:
        str: Combined response
    """
    if not responses:
        return ""
    
    if len(responses) == 1:
        return responses[0]
    
    # Combine with clear separators
    combined = ""
    for i, response in enumerate(responses):
        if response and not response.startswith("[Error"):
            combined += f"\n\n{'='*80}\n"
            combined += f"SECTION {i+1}\n"
            combined += f"{'='*80}\n\n"
            combined += response
    
    return combined


# Backward compatibility wrapper
def read_file_azure(azure_url, use_advanced=True, **kwargs):
    """
    Wrapper function for backward compatibility
    
    Args:
        azure_url: Azure blob URL
        use_advanced: Use advanced processor (default: True)
        **kwargs: Additional arguments for advanced processor
    
    Returns:
        str: Extracted content
    """
    if use_advanced:
        return read_file_azure_advanced(azure_url, **kwargs)
    else:
        # Fall back to simple extraction
        from app.DocumentProcessor.azure_utils import read_file_azure as simple_read
        return simple_read(azure_url)
