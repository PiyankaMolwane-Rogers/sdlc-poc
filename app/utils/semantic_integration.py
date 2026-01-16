"""
Simple integration wrapper for semantic processor
Add this import to any API that needs semantic processing
"""

from app.utils.semantic_processor import smart_document_handler, process_large_document

def apply_semantic_processing(document_text, llm_function, config, purpose="general"):
    """
    Simple wrapper to apply semantic processing to any document
    
    Usage in any API:
        from app.utils.semantic_integration import apply_semantic_processing
        
        processed = apply_semantic_processing(
            document_text=my_document,
            llm_function=self._llm_for_chunking,
            config=config,
            purpose='hld'  # or 'brd', 'test_cases', 'user_stories', 'epics'
        )
    """
    return smart_document_handler(document_text, llm_function, config, purpose)
