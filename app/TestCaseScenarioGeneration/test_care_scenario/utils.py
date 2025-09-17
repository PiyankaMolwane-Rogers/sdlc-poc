# This file is maintained for backward compatibility
# All functions now use universal_utils.py

from .universal_utils import extract_paragraph_based_on_heading

# Legacy function maintained for backward compatibility
def extract_from_pdf(file_path):
    """Legacy PDF extraction - now uses universal processor"""
    return extract_paragraph_based_on_heading(file_path)