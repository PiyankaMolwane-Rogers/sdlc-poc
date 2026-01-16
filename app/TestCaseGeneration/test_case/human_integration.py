"""
Human-Level Engine Integration Helper
Minimal integration functions for test case generation API
"""
import os
import pandas as pd
import fitz  # PyMuPDF
from docx import Document

def extract_text_from_file(file_path):
    """Extract text from ANY file type (PDF, Excel, Word, Text)"""
    if not os.path.exists(file_path):
        return f"File not found: {file_path}"
    
    file_ext = file_path.lower().split('.')[-1]
    
    try:
        if file_ext == 'pdf':
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
            
        elif file_ext in ['xlsx', 'xls']:
            df = pd.read_excel(file_path)
            text = ""
            for col in df.columns:
                text += f"{col}:\n"
                text += "\n".join(df[col].astype(str).tolist())
                text += "\n\n"
            return text
            
        elif file_ext in ['docx', 'doc']:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
            
        else:  # Text files
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
                
    except Exception as e:
        return f"Error reading file: {str(e)}"

def generate_with_human_engine(file_path, context="", config=None):
    """Generate test cases using human-level engine"""
    try:
        # Extract text from file
        text = extract_text_from_file(file_path)
        if text.startswith("Error") or text.startswith("File not found"):
            return {"error": text, "fallback_to_llm": True}
        
        # Initialize pipeline
        pipeline = HumanLevelPipeline()
        
        # Generate test cases
        results = pipeline.generate_test_cases(text, context)
        
        # Check quality
        quality_score = results.get('quality_score', 0)
        threshold = config.get('quality_threshold', 70) if config else 70
        
        if quality_score >= threshold:
            return {
                "success": True,
                "test_cases": results.get('test_cases', []),
                "quality_score": quality_score,
                "method": "human_engine"
            }
        else:
            return {
                "success": False,
                "quality_score": quality_score,
                "fallback_to_llm": True,
                "reason": f"Quality score {quality_score} below threshold {threshold}"
            }
            
    except Exception as e:
        return {
            "error": str(e),
            "fallback_to_llm": True,
            "method": "human_engine_error"
        }

def should_use_human_engine(config, version_type):
    """Determine if human engine should be used"""
    if not config:
        return True  # Default to human engine
    
    # Check config settings
    use_human = config.get('use_human_engine', True)
    
    # Only use for HLD documents by default
    if version_type not in ['hld', 'sit']:
        return False
        
    return use_human