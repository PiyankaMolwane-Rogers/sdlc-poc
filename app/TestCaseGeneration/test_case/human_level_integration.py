"""
Human-Level Engine Integration Helper Functions

Add these functions to views.py or import from here
"""

import os
from pathlib import Path
import PyPDF2
import pandas as pd


def extract_text_from_file(file_path):
    """
    Extract text from ANY file type (PDF, Excel, Word, Text)
    
    Args:
        file_path: Path to file
    
    Returns:
        Plain text string
    """
    file_ext = Path(file_path).suffix.lower()
    
    try:
        if file_ext == '.pdf':
            return _extract_from_pdf(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            return _extract_from_excel(file_path)
        elif file_ext in ['.docx', '.doc']:
            return _extract_from_word(file_path)
        elif file_ext in ['.txt', '.md']:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            # Try as text
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
    except Exception as e:
        print(f"Error extracting text from {file_path}: {e}")
        return f"Error: Could not extract text from file"


def _extract_from_pdf(file_path):
    """Extract text from PDF"""
    text = ""
    try:
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"PDF extraction error: {e}")
        text = f"Error extracting PDF: {e}"
    return text


def _extract_from_excel(file_path):
    """Extract text from Excel"""
    text = ""
    try:
        df = pd.read_excel(file_path)
        # Convert all cells to text
        for col in df.columns:
            text += f"{col}:\n"
            text += "\n".join(str(val) for val in df[col].dropna()) + "\n\n"
    except Exception as e:
        print(f"Excel extraction error: {e}")
        text = f"Error extracting Excel: {e}"
    return text


def _extract_from_word(file_path):
    """Extract text from Word"""
    text = ""
    try:
        from docx import Document
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        print(f"Word extraction error: {e}")
        text = f"Error extracting Word: {e}"
    return text


def generate_with_human_engine(file_path, context, config):
    """
    Generate test cases using human-level engine
    
    Args:
        file_path: Path to HLD file
        context: Additional context
        config: Configuration dict
    
    Returns:
        Formatted output dict
    """
    from app.TestCaseGeneration.test_case.human_level_engine import HumanLevelPipeline
    from app.utils import json_response
    
    print("\n" + "="*80)
    print("[HUMAN-LEVEL ENGINE] Starting generation...")
    print("="*80)
    
    # Extract text from file
    print(f"[HUMAN-LEVEL ENGINE] Extracting text from: {file_path}")
    hld_text = extract_text_from_file(file_path)
    
    if "Error" in hld_text[:50]:
        print(f"[HUMAN-LEVEL ENGINE] Text extraction failed")
        return json_response(False, 500, {"error": "Text extraction failed"})
    
    print(f"[HUMAN-LEVEL ENGINE] Extracted {len(hld_text)} characters")
    
    # Run human-level pipeline
    pipeline = HumanLevelPipeline()
    results = pipeline.generate_test_cases(hld_text)
    
    # Check quality
    quality_score = results['summary']['average_quality_score']
    print(f"[HUMAN-LEVEL ENGINE] Quality score: {quality_score:.1f}%")
    
    # If quality is low and fallback enabled, use LLM
    quality_threshold = config.get('quality_threshold', 70)
    if quality_score < quality_threshold and config.get('fallback_to_llm', False):
        print(f"[HUMAN-LEVEL ENGINE] Quality below {quality_threshold}%, fallback to LLM not implemented yet")
        # TODO: Implement LLM fallback
    
    # Format output
    output_json = {
        "output_response": {
            "test_case_generation": results['excel_data'],
            "version_type": "hld",
            "quality_score": quality_score,
            "generation_method": "human_level_engine",
            "processing_info": results['summary']
        }
    }
    
    print("="*80)
    print("[HUMAN-LEVEL ENGINE] Generation complete!")
    print("="*80 + "\n")
    
    return json_response(True, 200, output_json)
