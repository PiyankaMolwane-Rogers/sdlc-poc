import os
import time
import threading
import shutil
import uuid
import re
import concurrent.futures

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
    print(f"🕰️ Starting LLM call with {timeout}s timeout, prompt length: {len(prompt)}")
    
    result = [None]
    error = [None]
    
    def target():
        try:
            print(f"📞 Thread: Calling azure_adapter_view...")
            result[0] = azure_adapter_view(prompt)
            print(f"✅ Thread: azure_adapter_view completed, result length: {len(str(result[0])) if result[0] else 0}")
        except Exception as e:
            print(f"❌ Thread: azure_adapter_view failed: {e}")
            error[0] = str(e)  # Store full error for debugging
    
    thread = threading.Thread(target=target)
    thread.daemon = True  # Ensure thread dies with main process
    thread.start()
    print(f"🚀 Thread started, waiting {timeout} seconds...")
    thread.join(timeout)
    
    if thread.is_alive():
        print(f"⏰ LLM call timed out after {timeout} seconds")
        return "LLM call timed out. The document may be too large or complex for the current timeout setting."
    
    if error[0]:
        print(f"❌ LLM call failed with error: {error[0]}")
        return f"Error occurred during LLM processing: {error[0]}"
    
    print(f"✅ LLM call completed successfully, result: {type(result[0])}, length: {len(str(result[0])) if result[0] else 0}")
    return result[0]

def get_task_status(task_id, tasks):
    """Safely get the status of a task."""
    return tasks.get(task_id, None)

def inject_missing_mandatory_terms(response, context):
    """UNIVERSAL: Generate test cases for ANY missing terms from ANY context"""
    if not context or not response:
        return response
    
    from .universal_utils import extract_all_context_terms, extract_actual_data_from_content
    mandatory_terms = extract_all_context_terms(context)
    
    if not mandatory_terms:
        return response
    
    # Find missing terms with universal semantic matching
    missing_terms = []
    response_lower = response.lower()
    
    for term in mandatory_terms:
        # Universal semantic variations - no hardcoding
        variations = [term, term.replace(' ', '-'), term.replace('-', ' ')]
        if 'tion' in term: variations.extend([term.replace('tion', 'te'), term.replace('tion', 'ting')])
        if term.endswith('s'): variations.append(term[:-1])
        if not term.endswith('s'): variations.append(term + 's')
        
        if not any(var.lower() in response_lower for var in variations):
            missing_terms.append(term)
    
    if not missing_terms:
        return response
    
    # Extract actual data for universal test case generation
    extracted_data = extract_actual_data_from_content(context, "")
    
    # Generate universal test case for missing terms
    next_tc_num = len([line for line in response.split('\n') if 'Test Id' in line]) + 1
    
    injection = f"\n\n---\n\n### **Test Case {next_tc_num}: Context Requirements Validation**\n\n"
    injection += f"**Test Id**: TC{next_tc_num:03d}\n"
    injection += f"**Title**: Validate {', '.join(missing_terms[:3])} implementation\n"
    injection += "**Category**: Functional\n"
    injection += "**Impacted_System**: All Systems\n"
    injection += f"**Flow**: System validates implementation of {', '.join(missing_terms)}.\n"
    injection += "**Priority**: High\n"
    injection += "**Preconditions**: System operational with all requirements.\n"
    injection += f"**Test_Data**: {', '.join(missing_terms)}\n"
    injection += "**Steps**:\n"
    
    for i, term in enumerate(missing_terms, 1):
        injection += f"{i}. Validate {term} functionality.\n"
    
    injection += f"**Expected_Result**: All {len(missing_terms)} requirements properly implemented.\n"
    injection += "**Negative**: No\n"
    injection += "**Automation_Candidate**: Yes\n"
    injection += "**Traceability**: Context Requirements\n"
    
    return response + injection

# Removed parser - sending raw ML response directly

def test_case_scenario_generation_view(doc_folder_path, file_url, pdf_names, user_stories, context, llm_model, version_type, config, processing_params=None, task_id=None, tasks=None):
    """
    Generate test case scenarios from documents.
    Supports two modes:
    - 'quick': Fast, high-level analysis of a small part of the document.
    - 'deep': Slower, comprehensive analysis of the entire document, run as a background task.
    """
    print("\n" + "="*100)
    print("🎯 [CORE_PROCESSING] test_case_scenario_generation_view() MAIN FUNCTION ENTRY")
    print("="*100)
    print(f"⏰ [CORE_PROCESSING] Function start time: {time.strftime('%H:%M:%S')}")
    print(f"📁 [CORE_PROCESSING] Input parameters:")
    print(f"   doc_folder_path: {doc_folder_path}")
    print(f"   file_url type: {type(file_url)}, length: {len(file_url) if file_url else 0}")
    print(f"   version_type: {version_type}")
    print(f"   llm_model: {llm_model}")
    print(f"   context length: {len(str(context))} chars")
    print(f"   processing_params: {processing_params}")
    
    # Use the provided folder path (temp folder already created by caller)
    file_save_dir = doc_folder_path
    print(f"📁 [CORE_PROCESSING] Using file_save_dir: {file_save_dir}")

    try:
        # Determine analysis mode from processing params first
        light_mode = processing_params.get('light_mode', False) if processing_params else False
        analysis_mode = 'light' if light_mode else 'standard'
        
        start_time = time.time()
        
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
                file_path = os.path.join(file_save_dir, "dummy.txt")
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("This is a dummy file created because the original file could not be downloaded.")
                print(f"Created dummy file: {file_path}")
        
        if not file_path or not os.path.exists(file_path):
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
                from .batch_analyzer import analyze_document_pages_batch
                
                # NEW: Batch AI-powered page analysis (single API call)
                print("🤖 Starting BATCH AI page analysis...")
                ai_filtered_content = analyze_document_pages_batch(file_path, context)
                
                # ✅ AI PAGE ANALYZER COMPLETED - NOW TESTING DOCUMENT EXTRACTION
                print("\n" + "="*80)
                print("✅ AI PAGE ANALYZER COMPLETED SUCCESSFULLY")
                print(f"📊 Content extracted: {len(ai_filtered_content) if ai_filtered_content else 0} chars")
                print("🔄 NOW TESTING: extract_paragraph_based_on_heading()")
                print("="*80)
                
                # 🔄 NOW TESTING: extract_paragraph_based_on_heading()
                if ai_filtered_content:
                    # Create temporary file with AI-filtered content
                    import tempfile
                    temp_file = os.path.join(file_save_dir, "ai_filtered_content.txt")
                    with open(temp_file, 'w', encoding='utf-8') as f:
                        f.write(ai_filtered_content)
                    
                    print(f"📝 Calling extract_paragraph_based_on_heading() on AI-filtered content...")
                    # Extract sections from AI-filtered content
                    data_extracted = extract_paragraph_based_on_heading(temp_file)
                    print(f"✅ extract_paragraph_based_on_heading() completed: {len(data_extracted)} sections")
                else:
                    # Fallback to original extraction with full content preservation
                    print("⚠️ AI analysis returned no content, using full document extraction")
                    print(f"📝 Calling extract_paragraph_based_on_heading() on original file...")
                    data_extracted = extract_paragraph_based_on_heading(file_path)
                    print(f"✅ extract_paragraph_based_on_heading() completed: {len(data_extracted)} sections")
                
                # ✅ FULL PROCESSING MODE ENABLED
                print("\n" + "="*80)
                print("✅ FULL PROCESSING MODE: CONTINUING WITH TEST CASE GENERATION")
                print("="*80)
                print(f"📊 Document Extraction Results:")
                print(f"   Sections extracted: {len(data_extracted)}")
                
                if data_extracted:
                    print(f"   ✅ Document extraction SUCCESS")
                    print(f"   📄 Section preview:")
                    for i, section in enumerate(data_extracted[:3]):
                        heading = section.get('heading', 'No heading')
                        paragraphs = section.get('paragraphs', [])
                        print(f"     Section {i+1}: '{heading}' ({len(paragraphs)} paragraphs)")
                        if paragraphs:
                            preview = paragraphs[0][:100] if paragraphs[0] else "Empty"
                            print(f"       Content: {preview}...")
                
                    # 🚀 CONTINUE WITH FULL TEST CASE GENERATION
                    print(f"\n🚀 CONTINUING: Processing {len(data_extracted)} sections for test case generation...")
                    
                    # Filter functional sections
                    print(f"🔍 [PROCESSING] Filtering functional sections...")
                    filtered_sections = filter_functional_sections(data_extracted)
                    print(f"✅ [PROCESSING] Filtered to {len(filtered_sections)} functional sections")
                    
                    # 🚀 PARALLEL PROCESSING: Generate test cases for sections concurrently
                    import concurrent.futures
                    from .prompt_config import get_appropriate_prompt
                    from .universal_utils import enhance_prompt_with_context
                    
                    def process_section_parallel(section_data):
                        """Process single section in parallel"""
                        i, section = section_data
                        print(f"\n📝 [PARALLEL] Section {i+1}: {section.get('heading', 'No heading')}")
                        print(f"   Section data: {section}")
                        try:
                            # Get section content
                            section_content = "\n".join(section.get('paragraphs', []))
                            print(f"   Section content length: {len(section_content)}")
                            # Don't truncate - send full section content
                            # if len(section_content) > 3000:
                            #     print(f"   Truncating section content to 3000 chars")
                            #     section_content = section_content[:3000] + "..."

                            # --- NLP+LLM Extraction Integration ---
                            from .universal_utils import extract_all_terms_with_nlp
                            nlp_terms = extract_all_terms_with_nlp(context, section_content)
                            print(f"   NLP terms extracted: {nlp_terms}")

                            # Pass NLP+regex extracted terms to prompt construction
                            base_prompt = get_appropriate_prompt(context, section_content)
                            print(f"   Base prompt length: {len(base_prompt)}")
                            enhanced_prompt = enhance_prompt_with_context(base_prompt, context, section_content)
                            print(f"   Enhanced prompt length: {len(enhanced_prompt)}")
                            print(f"   Enhanced prompt preview: {enhanced_prompt[:500]}...\n")

                            print(f"🤖 [PARALLEL] Generating test cases for: {section.get('heading', 'Unknown')}")
                            response = call_llm_with_timeout(enhanced_prompt, llm_timeout)
                            print(f"   LLM response type: {type(response)}")
                            print(f"   LLM response length: {len(response) if response else 0}")
                            print(f"   LLM response preview: {str(response)[:500]}...\n")

                            if response and response.strip():
                                # Validate response for hallucination
                                from .response_validator import validate_test_case_response, fix_hallucinated_response
                                is_valid, validation_msg = validate_test_case_response(response, section_content)
                                print(f"   Validation status: {is_valid}, message: {validation_msg}")
                                if not is_valid:
                                    print(f"⚠️ [PARALLEL] Validation failed: {validation_msg}")
                                    print(f"🔧 [PARALLEL] Attempting to fix response...")
                                    response = fix_hallucinated_response(response, section_content, section.get('heading', 'Unknown'))
                                    print(f"✅ [PARALLEL] Response fixed")
                                print(f"✅ [PARALLEL] Generated {len(response)} chars for section {i+1}")
                                return {
                                    "raw_ml_response": response,
                                    "section": section.get('heading', f"Section {i+1}"),
                                    "response_length": len(response),
                                    "validation_status": "valid" if is_valid else "fixed",
                                    "nlp_terms": nlp_terms
                                }
                            else:
                                print(f"⚠️ [PARALLEL] No response for section {i+1}")
                                print(f"   Prompt sent to LLM: {enhanced_prompt[:1000]}...\n")
                                print(f"   Section content: {section_content[:1000]}...\n")
                                print(f"   NLP terms: {nlp_terms}")
                                return None
                        except Exception as e:
                            print(f"❌ [PARALLEL] Error processing section {i+1}: {e}")
                            import traceback
                            traceback.print_exc()
                            return None
                    
                    print(f"🚀 [PARALLEL] Starting parallel processing of {len(filtered_sections[:5])} sections...")
                    
                    # Process sections in parallel (max 3 concurrent threads)
                    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                        section_data = [(i, section) for i, section in enumerate(filtered_sections[:5])]
                        future_to_section = {executor.submit(process_section_parallel, data): data for data in section_data}
                        
                        for future in concurrent.futures.as_completed(future_to_section):
                            result = future.result()
                            if result:
                                final_response.append(result)
                    
                    print(f"✅ [PARALLEL] Parallel processing completed: {len(final_response)} responses generated")
                
                else:
                    print(f"   ❌ Document extraction returned NO SECTIONS")
                    final_response.append({
                        "raw_ml_response": "No sections could be extracted from the document.",
                        "section": "Error",
                        "response_length": 0
                    })
            except Exception as e:
                print(f"❌ CRITICAL ERROR in HLD processing: {e}")
                print(f"   Error type: {type(e).__name__}")
                import traceback
                print(f"   Traceback: {traceback.format_exc()[:500]}...")
                
                # Return error in test mode format
                return {
                    "raw_ml_responses": [{
                        "test_mode": "DOCUMENT_EXTRACTION_ERROR",
                        "error": str(e),
                        "error_type": type(e).__name__,
                        "traceback": traceback.format_exc()[:1000],
                        "status": "ERROR"
                    }]
                }
        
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
                final_response.append({"User Story Id": 0, "User Story": "Error", "subject": "Error Processing User Stories", "description": "Unable to process user stories. Please check the input format and try again."})
        
        print(f"🔍 Final response check: {len(final_response)} responses generated")
        if not final_response:
            print("⚠️ No responses generated, adding fallback")
            final_response.append({"User Story Id": 0, "User Story": "No Results", "subject": "No Test Cases Generated", "description": "No test cases could be generated from the provided content."})
        
        # ALWAYS return raw ML responses to Node
        output_json = {"raw_ml_responses": final_response}
        
        end_time = time.time()
        print(f"📊 FINAL SUMMARY:")
        print(f"   Processing time: {end_time - start_time:.2f} seconds")
        print(f"   Final responses: {len(final_response)}")
        print(f"   Output JSON keys: {list(output_json.keys())}")
        if final_response:
            for i, resp in enumerate(final_response):
                print(f"   Response {i+1}: {resp.get('response_length', 0)} chars, section: {resp.get('section', 'Unknown')}")
        
        # Return the output directly (async handling done by caller if needed)
        
        return output_json

    except Exception as e:
        print(f"❌ TOP-LEVEL ERROR: {e}")
        print(f"   Error type: {type(e).__name__}")
        import traceback
        print(f"   Full traceback: {traceback.format_exc()}")
        
        error_response = {"test_case_scenario_generation": [{"User Story Id": 0, "User Story": "Error", "subject": "Error Processing Request", "description": f"An error occurred while processing your request: {str(e)[:200]}. Please try again."}], "version_type": version_type}
        
        # Return error response directly
        return {"output_response": error_response}
    
    finally:
        # Cleanup handled by caller
        pass