"""
Anti-Hallucination Integration - Replace dummy data generation
"""
import os
import pandas as pd
import fitz  # PyMuPDF
from docx import Document
from .human_level_engine.anti_hallucination_pipeline import AntiHallucinationPipeline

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

def generate_with_anti_hallucination_engine(file_path, context="", config=None):
    """Generate test cases using anti-hallucination pipeline - NO DUMMY DATA"""
    try:
        # Extract text from file
        text = extract_text_from_file(file_path)
        if text.startswith("Error") or text.startswith("File not found"):
            return {"error": text, "fallback_to_llm": True}
        
        # Initialize anti-hallucination pipeline
        pipeline = AntiHallucinationPipeline()
        
        # Generate test cases using ONLY real data
        results = pipeline.generate_test_cases(text, context)
        
        # Check quality
        quality_score = results.get('quality_score', 0)
        threshold = config.get('quality_threshold', 70) if config else 70
        
        print(f"🚫 Anti-hallucination pipeline quality: {quality_score}%")
        print(f"📊 Real data used: {len(results.get('real_data_used', {}).get('system_names', []))} systems")
        print(f"🔍 Real APIs found: {len(results.get('real_data_used', {}).get('api_endpoints', []))}")
        print(f"📝 Real fields found: {len(results.get('real_data_used', {}).get('field_names', []))}")
        
        if quality_score >= threshold:
            return {
                "success": True,
                "test_cases": results.get('test_cases', []),
                "quality_score": quality_score,
                "method": "anti_hallucination",
                "real_data_used": results.get('real_data_used', {})
            }
        else:
            return {
                "success": False,
                "quality_score": quality_score,
                "fallback_to_llm": True,
                "reason": f"Quality score {quality_score} below threshold {threshold}",
                "real_data_used": results.get('real_data_used', {})
            }
            
    except Exception as e:
        return {
            "error": str(e),
            "fallback_to_llm": True,
            "method": "anti_hallucination_error"
        }

def should_use_anti_hallucination_engine(config, version_type):
    """Determine if anti-hallucination engine should be used"""
    if not config:
        return True  # Default to anti-hallucination engine
    
    # Check config settings
    use_anti_hallucination = config.get('use_anti_hallucination_engine', True)
    
    # Only use for HLD documents by default
    if version_type not in ['hld', 'sit']:
        return False
        
    return use_anti_hallucination