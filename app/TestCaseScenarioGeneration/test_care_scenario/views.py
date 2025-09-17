import os
import time
import threading
import shutil
import uuid

from app.utils import json_response
from app.ModelAdapter.azure.views import azure_adapter_view
from app.azure_blob_utils import azure_blob_download_as_pdf_path
import pandas as pd
# from app.utils import extract_paragraph_based_on_heading  # This import is causing issues
from app import app

# Constants for different modes
QUICK_SCAN_LLM_TIMEOUT = 120  # 2 minutes for quick scans (increased from 30s)
DEEP_DIVE_LLM_TIMEOUT = 300 # 5 minutes for deep dives
QUICK_SCAN_MAX_PARAGRAPHS = 3

def call_llm_with_timeout(prompt, timeout):
    """Call Azure LLM with a specified timeout."""
    result = [None]
    error = [None]
    
    def target():
        try:
            result[0] = azure_adapter_view(prompt)
        except Exception as e:
            error[0] = type(e).__name__  # Only store error type
    
    thread = threading.Thread(target=target)
    thread.daemon = True  # Ensure thread dies with main process
    thread.start()
    thread.join(timeout)
    
    if thread.is_alive():
        print(f"LLM call timed out after {timeout} seconds")
        return "LLM call timed out. The document may be too large or complex for the current timeout setting."
    
    if error[0]:
        print(f"LLM call error: {error[0]}")
        return "Error occurred during LLM processing. Please try again."
        
    return result[0]

def get_task_status(task_id, tasks):
    """Safely get the status of a task."""
    return tasks.get(task_id, None)

# Removed parser - sending raw ML response directly

def test_case_scenario_generation_view(doc_folder_path, file_url, pdf_names, user_stories, context, llm_model, version_type, config, processing_params=None, task_id=None, tasks=None):
    """
    Generate test case scenarios from documents.
    Supports two modes:
    - 'quick': Fast, high-level analysis of a small part of the document.
    - 'deep': Slower, comprehensive analysis of the entire document, run as a background task.
    """
    # Use the provided folder path (temp folder already created by caller)
    file_save_dir = doc_folder_path

    try:
        # Determine analysis mode from processing params first
        light_mode = processing_params.get('light_mode', False) if processing_params else False
        analysis_mode = 'light' if light_mode else 'standard'
        
        start_time = time.time()
        print(f"Starting test case generation at {start_time} in '{analysis_mode}' mode.")
        
        from app.azure_blob_utils import normalize_azure_url
        
        final_response = []
        file_path = None
        
        if file_url and len(file_url) > 0:
            try:
                url = normalize_azure_url(file_url[0])
                print(f"Downloading file using Azure Blob Storage: {url}")
                file_path = azure_blob_download_as_pdf_path(url, file_save_dir, 
                                                          pdf_names[0] if pdf_names and len(pdf_names) > 0 else None)
            except Exception as e:
                print(f"Error downloading file: {type(e).__name__}")
                file_path = os.path.join(file_save_dir, "dummy.txt")
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("This is a dummy file created because the original file could not be downloaded.")
                print(f"Created dummy file: {file_path}")
        
        if not file_path or not os.path.exists(file_path):
            print("File not found or could not be downloaded")
            raise FileNotFoundError("The specified file could not be found or downloaded.")

        # Set parameters based on processing params and smart config
        if processing_params and 'timeout' in processing_params:
            llm_timeout = processing_params['timeout']
        else:
            llm_timeout = config.get('smart_limits', {}).get('timeout', QUICK_SCAN_LLM_TIMEOUT)
        
        if version_type == 'hld':
            try:
                # Use universal utilities
                from .universal_utils import extract_paragraph_based_on_heading, filter_functional_sections
                
                # Extract all sections first
                data_extracted = extract_paragraph_based_on_heading(file_path)
                if not data_extracted:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    data_extracted = [{'heading': 'Full Document Content', 'paragraphs': [content]}]
                
                # SMART FILTERING: Context-aware section filtering
                print(f"\n🔍 SMART SECTION FILTERING:")
                print(f"   Before filtering: {len(data_extracted)} sections")
                print(f"   Context: {context[:100]}..." if context else "   No context provided")
                data_extracted = filter_functional_sections(data_extracted, context)
                print(f"   After filtering: {len(data_extracted)} sections")
                
                # Process fewer sections in light mode for speed
                sections_to_process = data_extracted[:1] if light_mode else data_extracted

                for section in sections_to_process:
                    heading = section.get('heading', "Section")
                    print(f"Processing section: {heading}")
                    
                    paragraphs = section.get('paragraphs', [])
                    # Limit paragraphs in light mode for faster processing
                    if light_mode and paragraphs:
                        paragraphs = paragraphs[:QUICK_SCAN_MAX_PARAGRAPHS]

                    if paragraphs:
                        combined_para = "\n\n".join(paragraphs)
                        # Use universal prompt enhancement
                        from .prompt_config import get_appropriate_prompt
                        from .universal_utils import enhance_prompt_with_context
                        
                        # Get universal prompt and enhance with context
                        base_prompt = get_appropriate_prompt(context, combined_para)
                        enhanced_prompt = enhance_prompt_with_context(
                            base_prompt, context, f"**DOCUMENT SECTION - {heading}:**\n{combined_para}"
                        )
                        
                        print(f"   📋 Enhanced prompt length: {len(enhanced_prompt)} chars")
                        prompt = enhanced_prompt
                        
                        print(f"\n=== PROMPT BEING USED ===")
                        print(f"Prompt length: {len(prompt)} characters")
                        print(f"Prompt preview: {prompt[:500]}...")
                        print(f"========================\n")
                        
                        response = call_llm_with_timeout(prompt, llm_timeout)
                        
                        print(f"\n=== LLM RESPONSE ===")
                        print(f"Response length: {len(response) if response else 0} characters")
                        if response:
                            print(f"Response preview: {response[:500]}...")
                            required_fields = ['Test Id', 'Title', 'Category', 'Impacted_System', 'Flow', 'Priority', 'Preconditions', 'Test_Data', 'Steps', 'Expected_Result', 'Negative', 'Automation_Candidate', 'Traceability']
                            fields_found = [field for field in required_fields if field in response]
                            print(f"Fields found: {len(fields_found)}/{len(required_fields)} - {fields_found}")
                        print(f"==================\n")
                        
                        if response:
                            # ALWAYS send raw ML response to Node - NO PROCESSING
                            final_response.append({
                                "raw_ml_response": response,
                                "section": heading,
                                "response_length": len(response)
                            })
            except Exception as e:
                print(f"Error processing HLD document: {type(e).__name__}")
                final_response.append({"User Story Id": 0, "User Story": "Error", "subject": "Error Processing Document", "description": "Unable to process HLD document. Please check the file format and try again."})
        
        elif version_type == 'user_story':
            try:
                if not file_path.lower().endswith(('.xlsx', '.xls', '.csv')):
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # Limit content in light mode for faster processing
                    content_to_process = content[:5000] if light_mode else content[:10000]
                    # Use universal prompt enhancement
                    from .prompt_config import get_appropriate_prompt
                    from .universal_utils import enhance_prompt_with_context
                    
                    base_prompt = get_appropriate_prompt(context, content_to_process)
                    prompt = enhance_prompt_with_context(base_prompt, context, content_to_process)
                    
                    response = call_llm_with_timeout(prompt, llm_timeout)
                    
                    if response:
                        final_response.append({
                            "raw_ml_response": response,
                            "section": "User Story from Text File",
                            "response_length": len(response)
                        })
                else:
                    df = pd.read_excel(file_path)
                    if 'description' not in df.columns and len(df.columns) > 0:
                        df['description'] = df[df.columns[0]]
                    if 'subject' not in df.columns:
                        df['subject'] = [f"Subject {i+1}" for i in range(len(df))]
                    
                    # Process fewer rows in light mode
                    rows_to_process = df.head(1).iterrows() if light_mode else df.head(3).iterrows()

                    for index, row in rows_to_process:
                        description = row['description']
                        subject = row['subject']
                        
                        # Use universal prompt enhancement
                        from .prompt_config import get_appropriate_prompt
                        from .universal_utils import enhance_prompt_with_context
                        
                        base_prompt = get_appropriate_prompt(context, description)
                        prompt = enhance_prompt_with_context(base_prompt, context, f"**USER STORY:**\n{description}")
                        
                        response = call_llm_with_timeout(prompt, llm_timeout)
                        
                        if response:
                            final_response.append({
                                "raw_ml_response": response,
                                "section": subject,
                                "response_length": len(response)
                            })
            except Exception as e:
                print(f"Error processing user stories: {type(e).__name__}")
                final_response.append({"User Story Id": 0, "User Story": "Error", "subject": "Error Processing User Stories", "description": "Unable to process user stories. Please check the input format and try again."})
        
        if not final_response:
            final_response.append({"User Story Id": 0, "User Story": "No Results", "subject": "No Test Cases Generated", "description": "No test cases could be generated from the provided content."})
        
        # ALWAYS return raw ML responses to Node
        output_json = {"raw_ml_responses": final_response}
        
        end_time = time.time()
        print(f"Test case generation completed in {end_time - start_time:.2f} seconds")
        
        # Return the output directly (async handling done by caller if needed)
        
        return output_json

    except Exception as e:
        print(f"Error in test_case_scenario_generation_view: {type(e).__name__}")
        error_response = {"test_case_scenario_generation": [{"User Story Id": 0, "User Story": "Error", "subject": "Error Processing Request", "description": "An error occurred while processing your request. Please try again."}], "version_type": version_type}
        
        # Return error response directly

        return {"output_response": error_response}
    
    finally:
        # Cleanup handled by caller
        pass