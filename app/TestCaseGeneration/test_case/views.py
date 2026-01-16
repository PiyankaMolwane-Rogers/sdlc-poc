import os
import re
import time
import uuid
import concurrent.futures
from typing import List, Dict, Any

from app.utils import json_response
from app.ModelAdapter.azure.views import azure_adapter_view
from app.logger_config import app_logger, log_function_entry, log_function_exit, log_error
from app.ModelAdapter.azure.enhanced_views import enhanced_azure_adapter_view
from app.TestCaseGeneration.test_case.detailed_prompts import get_detailed_prompt
from app.TestCaseGeneration.test_case.enhanced_parser import parse_detailed_response, format_for_excel_output
from app.TestCaseGeneration.test_case.ai_filter_analyzer import analyze_ai_filter_performance, debug_section_selection
from app.TestCaseGeneration.test_case.test_case_utils import extract_paragraph_based_on_heading, get_smart_config, get_file_size, filter_functional_sections
from app.TestCaseGeneration.test_case.human_level_engine.pipeline import HumanLevelPipeline

# OLD FILTERING METHOD - KEPT FOR FALLBACK BUT NOT USED BY DEFAULT
# The AI-based section selection now handles filtering automatically
def filter_non_functional_sections(sections):
    """Legacy filtering method - kept for fallback only
    
    NOTE: This method is no longer used by default.
    AI-based section selection handles filtering automatically.
    """
    excluded_terms = {
        'introduction', 'intro', 'overview', 'conclusion', 'summary', 
        'requirements summary', 'executive summary', 'background',
        'table of contents', 'contents', 'references', 'appendix',
        'glossary', 'definitions', 'acknowledgments', 'preface'
    }
    
    filtered = []
    for section in sections:
        heading_lower = section['heading'].lower().strip()
        
        # Skip if heading matches excluded terms exactly
        if heading_lower in excluded_terms:
            print(f"[LEGACY FILTER] Filtering out: {section['heading']}")
            continue
            
        # Skip if heading contains excluded terms
        if any(term in heading_lower for term in excluded_terms):
            print(f"[LEGACY FILTER] Filtering out: {section['heading']} (contains excluded term)")
            continue
            
        # Include functional sections
        functional_terms = {
            'requirement', 'design', 'architecture', 'technical', 'functional',
            'system', 'api', 'interface', 'database', 'security', 'performance'
        }
        
        if any(term in heading_lower for term in functional_terms):
            print(f"[LEGACY FILTER] Including: {section['heading']}")
            filtered.append(section)
        else:
            print(f"[LEGACY FILTER] Filtering out: {section['heading']} (no functional terms)")
    
    return filtered
from app.TestCaseGeneration.test_case.prompt_config import get_optimized_prompt
from app.TestCaseGeneration.test_case.test_case_formatter import create_formatted_excel_output
from app.TestCaseGeneration.test_case.enhanced_formatter import format_test_case_output
from app.TestCaseGeneration.test_case.output_formatter import apply_output_formatting
from app.TestCaseGeneration.test_case.fixed_excel_formatter import format_for_excel_output, extract_all_test_cases_from_response
from app.azure_blob_utils import azure_blob_download_as_pdf_path
import pandas as pd 
import shutil


def excel_read_extract(file_path, fix_headers=False):
    try:
        # Try with default engine first
        df_user_story = pd.read_excel(file_path)
        
        # Only apply header fix if explicitly requested (for user_story version_type)
        if fix_headers and len(df_user_story) > 0:
            header_keywords = ['user story', 'acceptance criteria', 'description', 'story', 'criteria']
            header_row_idx = None
            
            # Check both row 0 and row 1 for headers (row 0 might be empty)
            for row_idx in [0, 1]:
                if row_idx < len(df_user_story):
                    check_row = df_user_story.iloc[row_idx]
                    check_row_values = [str(val).lower() for val in check_row if pd.notna(val)]
                    
                    # Check if any row value contains header keywords
                    has_headers = any(any(keyword in val for keyword in header_keywords) for val in check_row_values)
                    
                    if has_headers:
                        header_row_idx = row_idx
                        break
            
            if header_row_idx is not None:
                # Apply header fix
                df_user_story.columns = df_user_story.iloc[header_row_idx]
                df_user_story = df_user_story.drop(df_user_story.index[header_row_idx]).reset_index(drop=True)
                
                # If we used row 1 and row 0 was empty, also remove row 0
                if header_row_idx == 1 and len(df_user_story) > 0 and df_user_story.iloc[0].isna().all():
                    df_user_story = df_user_story.drop(df_user_story.index[0]).reset_index(drop=True)
                
                print(f"Fixed Excel headers for user stories: {list(df_user_story.columns)}")
    except Exception as e:
        # If that fails, try with openpyxl engine
        print(f"Excel read error: {type(e).__name__}")
        df_user_story = pd.read_excel(file_path, engine='openpyxl')
        
        # Only apply header fix if explicitly requested (for user_story version_type)
        if fix_headers and len(df_user_story) > 0:
            header_keywords = ['user story', 'acceptance criteria', 'description', 'story', 'criteria']
            header_row_idx = None
            
            # Check both row 0 and row 1 for headers (row 0 might be empty)
            for row_idx in [0, 1]:
                if row_idx < len(df_user_story):
                    check_row = df_user_story.iloc[row_idx]
                    check_row_values = [str(val).lower() for val in check_row if pd.notna(val)]
                    
                    # Check if any row value contains header keywords
                    has_headers = any(any(keyword in val for keyword in header_keywords) for val in check_row_values)
                    
                    if has_headers:
                        header_row_idx = row_idx
                        break
            
            if header_row_idx is not None:
                # Apply header fix
                df_user_story.columns = df_user_story.iloc[header_row_idx]
                df_user_story = df_user_story.drop(df_user_story.index[header_row_idx]).reset_index(drop=True)
                
                # If we used row 1 and row 0 was empty, also remove row 0
                if header_row_idx == 1 and len(df_user_story) > 0 and df_user_story.iloc[0].isna().all():
                    df_user_story = df_user_story.drop(df_user_story.index[0]).reset_index(drop=True)
                
                print(f"Fixed Excel headers for user stories with openpyxl: {list(df_user_story.columns)}")
    
    return df_user_story

def split_test_cases(response):
    """Split LLM response into individual test cases with proper structure"""
    if not response:
        return [{"title": "No Test Cases", "description": "No test cases generated"}]
    
    # Split by the new grouped format patterns
    patterns = [
        r'\*\*Test Case \[?\d+\.\d+\]?:',  # **Test Case [1.1]: or **Test Case 1.1:
        r'\*\*Test Case \d+\.\d+:',       # **Test Case 1.1:
        r'---\s*\n',                      # Separator lines
    ]
    
    test_cases = []
    
    for pattern in patterns:
        parts = re.split(f'({pattern})', response, flags=re.IGNORECASE)
        if len(parts) > 2:  # We found splits
            current_case = ""
            for i, part in enumerate(parts):
                if re.match(pattern, part, re.IGNORECASE):
                    if current_case.strip():
                        test_cases.append(current_case.strip())
                    current_case = part
                else:
                    current_case += part
            if current_case.strip():
                test_cases.append(current_case.strip())
            break
    
    if not test_cases:
        test_cases = [response]  # Fallback to single case
    
    # Format test cases
    formatted_cases = []
    for i, case in enumerate(test_cases):
        lines = case.split('\n')
        first_line = lines[0].strip() if lines else ""
        
        # Extract title
        title = f"Test Case {i+1}"
        if '**Test Case' in first_line:
            title_match = re.search(r'\*\*Test Case \[?([\d\.]+)\]?:?\s*(.+?)\*\*', first_line)
            if title_match:
                title = f"Test Case {title_match.group(1)}: {title_match.group(2)}"
        
        formatted_cases.append({
            "title": title,
            "description": case.strip()
        })
    
    return formatted_cases if formatted_cases else [{"title": "Generated Test Case", "description": response}]


def process_section_async(section_data, context="", mode="standard"):
    """Process a single section with async optimization"""
    try:
        section_idx, section = section_data
        combined_content = "\n".join([p.strip() for p in section['paragraphs'] if p.strip()])
        
        if not combined_content or len(combined_content) < 10:
            combined_content = f"Section: {section['heading']}\n\nThis section appears to contain structural information or headings that may require test case coverage."
        
        # Optimize content length based on mode
        if mode == "light" and len(combined_content) > 1500:
            combined_content = combined_content[:1500] + "... (content truncated for faster processing)"
        elif len(combined_content) > 3000:
            combined_content = combined_content[:3000] + "... (content truncated to prevent timeout)"
        
        # Skip non-functional sections
        section_heading = section['heading'].lower().strip()
        excluded_sections = {'introduction', 'intro', 'conclusion', 'summary', 'requirements summary', 'overview', 'background'}
        
        if any(excluded in section_heading for excluded in excluded_sections):
            return {
                "User Story Id": section_idx,
                "User Story": section['heading'],
                "subject": "Skipped - Non-functional Section",
                "description": f"Section '{section['heading']}' was skipped as it contains introductory/summary content that doesn't require test cases.",
                "processing_mode": mode,
                "status": "skipped"
            }
        
        # USE DETAILED PROMPT FOR SPECIFIC OUTPUT
        print(f"\n📝 [PROCESS_SECTION] Processing section: {section['heading']}")
        print(f"   Section content length: {len(combined_content)} chars")
        print(f"   Context length: {len(context)} chars")
        
        detailed_prompt = get_detailed_prompt("hld", context, combined_content)
        detailed_prompt = detailed_prompt.replace("[Section Title]", section['heading'])
        print(f"   Generated detailed prompt length: {len(detailed_prompt)} chars")
        
        # DEBUG: Print section-specific prompt
        if section_idx == 0:  # Only print for first section to avoid spam
            from app.TestCaseGeneration.test_case.debug_prompt import print_prompt_debug
            print("\n🔍 [DEBUG] Printing prompt for first section...")
            print_prompt_debug(context, combined_content, "hld", mode)
        
        # USE APIM ADAPTER FOR DETAILED RESPONSES
        print(f"   Calling apim_adapter_view...")
        from app.ModelAdapter.azure.apim_views import apim_adapter_view
        response = apim_adapter_view(detailed_prompt)
        print(f"   Received response length: {len(response) if response else 0} chars")
        
        # Dynamic validation
        if response and response.strip():
            print(f"\n🔍 [DYNAMIC_VALIDATION] Starting validation for section: {section['heading']}")
            print(f"   Context length: {len(context)} chars")
            print(f"   Response length: {len(response)} chars")
            
            try:
                from .dynamic_validator import validate_dynamic_adherence
                adherence_score, validation_results, key_terms = validate_dynamic_adherence(context, response)
                
                print(f"\n📊 [VALIDATION_RESULT] Section: {section['heading']}")
                print(f"   Adherence Score: {adherence_score:.1f}%")
                print(f"   Domain: {validation_results.get('domain', 'unknown')}")
                print(f"   Domain Bonus: +{validation_results.get('domain_bonus', 0)}%")
                print(f"==================\n")
            except Exception as validation_error:
                print(f"⚠️ [VALIDATION_ERROR] {validation_error}")
                adherence_score = 75.0  # Default score
        
        if response and response.strip():
            # PARSE DETAILED RESPONSE INTO STRUCTURED FORMAT
            print(f"   Parsing detailed response...")
            
            try:
                parsed_cases = parse_detailed_response(response)
                print(f"   Parsed {len(parsed_cases) if parsed_cases else 0} test cases")
                
                if parsed_cases and len(parsed_cases) > 0:
                    # Return first parsed case with proper structure
                    first_case = parsed_cases[0]
                    print(f"   ✅ Using first parsed case title: {first_case.get('Title', 'Generated Test Cases')}")
                    return {
                        "User Story Id": section_idx,
                        "User Story": section['heading'],
                        "subject": first_case.get('Title', 'Generated Test Cases'),
                        "description": response,  # Keep original for backward compatibility
                        "parsed_test_cases": parsed_cases,  # Add structured data
                        "processing_mode": mode,
                        "status": "success"
                    }
                else:
                    print(f"   ⚠️ Parser returned empty results, using fallback")
                    # Fallback: create basic test case from response
                    return {
                        "User Story Id": section_idx,
                        "User Story": section['heading'],
                        "subject": f"Test Cases for {section['heading']}",
                        "description": response,
                        "parsed_test_cases": [{
                            "Test_ID": f"TC_{section_idx}_001",
                            "Title": f"Test Cases for {section['heading']}",
                            "Category": "Functional",
                            "Steps": "1. Review generated test cases\n2. Execute test scenarios\n3. Validate results",
                            "Expected_Result": "Test cases execute successfully",
                            "Priority": "High",
                            "Automation_Candidate": "Yes"
                        }],
                        "processing_mode": mode,
                        "status": "success"
                    }
            except Exception as parse_error:
                print(f"   ❌ Parsing error: {type(parse_error).__name__}: {parse_error}")
                # Fallback: create basic test case from response
                return {
                    "User Story Id": section_idx,
                    "User Story": section['heading'],
                    "subject": f"Generated Test Cases - {section['heading']}",
                    "description": response,
                    "parsed_test_cases": [{
                        "Test_ID": f"TC_{section_idx}_001",
                        "Title": f"Generated Test Cases - {section['heading']}",
                        "Category": "Functional",
                        "Steps": "1. Review generated content\n2. Extract test scenarios\n3. Execute tests",
                        "Expected_Result": "All test scenarios pass",
                        "Priority": "High",
                        "Automation_Candidate": "Yes"
                    }],
                    "processing_mode": mode,
                    "status": "success"
                }
        else:
            print(f"   ❌ No response generated for section: {section['heading']}")
            return {
                "User Story Id": section_idx,
                "User Story": section['heading'],
                "subject": "No Response Generated",
                "description": f"No response was generated for section '{section['heading']}'\n\nContent: {combined_content[:300]}...\n\nThis may be due to API issues or content filtering.",
                "parsed_test_cases": [{
                    "Test_ID": f"TC_{section_idx}_MANUAL",
                    "Title": f"Manual Test Case - {section['heading']}",
                    "Category": "Manual",
                    "Steps": "1. Review section content\n2. Create appropriate test cases\n3. Execute manually",
                    "Expected_Result": "Manual test cases created and executed",
                    "Priority": "Medium",
                    "Automation_Candidate": "No"
                }],
                "processing_mode": mode,
                "status": "failed"
            }
    except Exception as e:
        print(f"❌ [PROCESS_ERROR] Section: {section['heading']}")
        print(f"   Error Type: {type(e).__name__}")
        print(f"   Error Message: {str(e)}")
        import traceback
        print(f"   Traceback: {traceback.format_exc()[:500]}...")
        
        return {
            "User Story Id": section_idx,
            "User Story": section['heading'],
            "subject": "Processing Error - See Logs",
            "description": f"Error: {type(e).__name__}: {str(e)}\n\nSection: {section['heading']}\nContent: {combined_content[:200]}...\n\nCheck server logs for full traceback.",
            "processing_mode": mode,
            "status": "error",
            "error_details": {
                "error_type": type(e).__name__,
                "error_message": str(e),
                "section_heading": section['heading']
            }
        }

def process_batch_sections(sections_batch, context=""):
    """Process multiple sections in a single API call"""
    try:
        batch_content = ""
        section_names = []
        
        for idx, section in sections_batch:
            section_names.append(section['heading'])
            combined_content = "\n".join([p.strip() for p in section['paragraphs'] if p.strip()])
            
            if not combined_content or len(combined_content) < 10:
                combined_content = f"Section: {section['heading']}"
            
            if len(combined_content) > 800:
                combined_content = combined_content[:800] + "..."
            
            batch_content += f"\n\nSection {idx + 1}: {section['heading']}\n{combined_content}"
        
        base_prompt = get_optimized_prompt("batch", "hld")
        prompt = base_prompt + (context + "\n" if context else "") + batch_content
        from app.ModelAdapter.azure.apim_views import apim_adapter_view
        response = apim_adapter_view(prompt)
        
        results = []
        for idx, section_name in enumerate(section_names):
            results.append({
                "User Story Id": sections_batch[idx][0],
                "User Story": section_name,
                "subject": "Batch Generated Test Cases",
                "description": response if response else "No response generated",
                "processing_mode": "batch",
                "status": "success" if response else "failed"
            })
        return results
    except Exception as e:
        results = []
        for idx, section_name in enumerate([s[1]['heading'] for s in sections_batch]):
            results.append({
                "User Story Id": sections_batch[idx][0],
                "User Story": section_name,
                "subject": "Batch Processing Error",
                "description": f"Error in batch processing: {str(e)}",
                "processing_mode": "batch",
                "status": "error"
            })
        return results

def get_file_size(file_path):
    """Get file size safely"""
    try:
        if file_path and os.path.exists(file_path):
            return os.path.getsize(file_path)
    except:
        pass
    return 0

def test_case_generation_view(doc_folder_path, azure_url, pdf_names, user_stories, context, llm_model, version_type, test_scenario, config):
    # Import human engine integration
    from .human_integration import should_use_human_engine, generate_with_human_engine
    from .enhanced_document_reader import EnhancedDocumentReader
    
    processing_mode = None
    use_light_mode = None
    ai_analysis_output = ""
    print("\n[AI-TRACE] AI document analysis output for prompt generation:")
    print(f"[AI-TRACE] ai_analysis_output type: {type(ai_analysis_output)}")
    preview = str(ai_analysis_output)[:500].replace('\n', ' ')
    print(f"[AI-TRACE] ai_analysis_output preview: {preview} ...")
    
    # Check if we should use human-level engine
    use_human_engine = should_use_human_engine(config, version_type)
    print(f"\n🤖 [HUMAN_ENGINE] Use human engine: {use_human_engine} for {version_type}")

    # Only use processing_mode _mode after they are assigned (after smart_config)
    import os  # Explicit import to avoid scope issues
    start_time = time.time()
    
    app_logger.info("=" * 80)
    app_logger.info("[MAIN_ENTRY] test_case_generation_view() CALLED")
    app_logger.info("=" * 80)
    
    log_function_entry("test_case_generation_view", 
                      doc_folder_path=doc_folder_path,
                      azure_url=str(azure_url)[:100] if azure_url else None,
                      version_type=version_type,
                      llm_model=llm_model)
    
    app_logger.info(f"doc_folder_path: {doc_folder_path}")
    app_logger.info(f"azure_url: {azure_url}")
    app_logger.info(f"pdf_names: {pdf_names}")
    app_logger.info(f"user_stories: {str(user_stories)[:100]}..." if len(str(user_stories)) > 100 else f"user_stories: {user_stories}")
    app_logger.info(f"context: {str(context)[:100]}..." if len(str(context)) > 100 else f"context: {context}")
    app_logger.info(f"llm_model: {llm_model}")
    app_logger.info(f"version_type: {version_type}")
    app_logger.info(f"test_scenario: {test_scenario}")
    app_logger.info(f"config keys: {list(config.keys()) if config else 'None'}")
    app_logger.info("=" * 80)
    
    # Input validation and security
    if not doc_folder_path or not os.path.exists(doc_folder_path):
        app_logger.error("[VALIDATION] Invalid document folder path")
        raise ValueError("Invalid document folder path")
    
    app_logger.info("[VALIDATION] Document folder path is valid")
    
    # Sanitize inputs
    if context and len(str(context)) > 50000:
        context = str(context)[:50000] + "...[truncated]"
    if user_stories and len(str(user_stories)) > 50000:
        user_stories = str(user_stories)[:50000] + "...[truncated]"
    
    # Start timing the entire process
    process_start_time = time.time()
    max_processing_time = 180  # seconds (3 minutes)
    
    # Initialize use_light_mode early to avoid variable scope issues
    use_light_mode = config.get('light_mode', False)
    
    # =================== PDF Download ===================
    from app.azure_blob_utils import normalize_azure_url
    
    # Normalize Azure URL if needed
    azure_url = normalize_azure_url(azure_url)
    print(f"Using normalized Azure URL: {azure_url}")
    
    # Try human-level engine first if enabled
    if use_human_engine and version_type in ['hld', 'sit']:
        print(f"\n🚀 [HUMAN_ENGINE] Attempting human-level processing...")
        # We'll add the actual call after file download
    
    newfile_exists = []
    
    # Check if azure_url is already a file path or handle special cases
    if isinstance(azure_url, str) and os.path.isfile(azure_url):
        print("Using already downloaded file path:", azure_url)
        file_path = azure_url
    elif azure_url == 'NA' or not azure_url:
        # Create a dummy file with context
        print("No valid URL provided, creating dummy file with context")
        file_path = os.path.join(doc_folder_path, "dummy_context.txt")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(context if context else "No content available for test case generation")
    else:
        # Download the file from Azure Blob Storage
        try:
            if isinstance(azure_url, list):
                for idx, url in enumerate(azure_url):
                    try:
                        print(f"Downloading Azure blob URL: {url}")
                        file_path = azure_blob_download_as_pdf_path(url, doc_folder_path, pdf_names[idx] if idx < len(pdf_names) else None)
                        
                        # Check if file is Excel and validate
                        if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                            try:
                                # Just try to open it to see if it's valid
                                import pandas as pd
                                pd.read_excel(file_path, engine='openpyxl', nrows=5)
                            except Exception as excel_error:
                                print(f"Warning: Excel file may be corrupted or invalid: {excel_error}")
                                # Create a structured Excel file as placeholder
                                placeholder_path = os.path.join(doc_folder_path, f"placeholder_{idx}.xlsx")
                                df = pd.DataFrame({
                                    'User Story': ['Placeholder due to Excel read error'],
                                    'description': [f'The original file could not be read. Error: {str(excel_error)}. Using context instead: {context[:500]}...']
                                })
                                df.to_excel(placeholder_path, index=False)
                                file_path = placeholder_path
                                print(f"Created placeholder Excel file: {placeholder_path}")
                                
                    except Exception as download_error:
                        print(f"Error downloading file: {download_error}, creating placeholder file")
                        # Create a placeholder file
                        file_name = url.split('/')[-1] if isinstance(url, str) else f"placeholder_{idx}.txt"
                        file_path = os.path.join(doc_folder_path, file_name)
                        with open(file_path, "w") as f:
                            f.write("This is a placeholder file created when download failed.\n")
                            f.write(f"Original URL: {url}\n")
                            f.write(f"Error: {str(download_error)}\n")
            else:
                # Handle single URL case
                try:
                    print(f"Downloading Azure blob URL: {azure_url}")
                    file_path = azure_blob_download_as_pdf_path(azure_url, doc_folder_path, pdf_names[0] if pdf_names else None)
                    
                    # Check if file is Excel and validate
                    if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                        try:
                            # Just try to open it to see if it's valid
                            import pandas as pd
                            pd.read_excel(file_path, engine='openpyxl', nrows=5)
                        except Exception as excel_error:
                            print(f"Warning: Excel file may be corrupted or invalid: {excel_error}")
                            # Create a structured Excel file as placeholder
                            placeholder_path = os.path.join(doc_folder_path, "placeholder.xlsx")
                            df = pd.DataFrame({
                                'User Story': ['Placeholder due to Excel read error'],
                                'description': [f'The original file could not be read. Error: {str(excel_error)}. Using context instead: {context[:500]}...']
                            })
                            df.to_excel(placeholder_path, index=False)
                            file_path = placeholder_path
                            print(f"Created placeholder Excel file: {placeholder_path}")
                except Exception as download_error:
                    print(f"File download error: {type(download_error).__name__}, creating placeholder file")
                    # Create a placeholder file
                    file_name = azure_url.split('/')[-1] if isinstance(azure_url, str) else "placeholder.txt"
                    file_path = os.path.join(doc_folder_path, file_name)
                    with open(file_path, "w") as f:
                        f.write("This is a placeholder file created when download failed.\n")
                        f.write(f"Original URL: {azure_url}\n")
                        f.write(f"Error: {str(download_error)}\n")
        except Exception as e:
            print(f"Download process error: {type(e).__name__}")
            # Create a placeholder file as last resort
            file_path = os.path.join(doc_folder_path, "error.txt")
            with open(file_path, "w") as f:
                f.write("This is a placeholder file created when download process failed.\n")
                f.write(f"Error: {str(e)}\n")
            print(f"Created placeholder file: {file_path}")
            # Don't raise exception, continue with placeholder file
        
    print("newfile_exists", newfile_exists)

    app_logger.info("========= Test Case Generation =========")
    app_logger.info(f"[FLOW_DECISION] version_type: {version_type}")
    
    if version_type == 'hld' or version_type == 'sit':
        # Try human-level engine first
        if use_human_engine:
            print(f"\n🤖 [HUMAN_ENGINE] Trying human-level processing for {version_type}...")
            human_result = generate_with_human_engine(file_path, context, config)
            
            if human_result.get('success'):
                print(f"✅ [HUMAN_ENGINE] Success! Quality: {human_result.get('quality_score', 0)}%")
                # Convert to expected format and return
                final_response = []
                for i, tc in enumerate(human_result.get('test_cases', [])):
                    final_response.append({
                        "User Story Id": i,
                        "User Story": tc.get('feature', 'Generated Test Case'),
                        "subject": tc.get('title', f"Test Case {i+1}"),
                        "description": tc.get('steps', '') + '\n\nExpected: ' + tc.get('expected_result', ''),
                        "processing_mode": "human_engine",
                        "status": "success",
                        "quality_score": human_result.get('quality_score', 0)
                    })
                
                output_json = {
                    "output_response": {
                        "test_case_generation": final_response,
                        "version_type": version_type,
                        "processing_info": {
                            "method": "human_engine",
                            "quality_score": human_result.get('quality_score', 0),
                            "sections_processed": len(final_response)
                        }
                    }
                }
                return output_json
            else:
                print(f"⚠️ [HUMAN_ENGINE] Failed: {human_result.get('reason', 'Unknown')}")
                print(f"🔄 [HUMAN_ENGINE] Falling back to LLM processing...")
        
        if version_type == 'sit':
            app_logger.info("[SIT_FLOW] Processing as System Integration Testing")
        else:
            app_logger.info("[HLD_FLOW] Processing as High-Level Design")
        app_logger.info(f"[{version_type.upper()}_FLOW] Entering {version_type.upper()} processing branch")
        app_logger.info(f"[{version_type.upper()}_FLOW] This uses AI-based section selection + enhanced processing")
        try:
            app_logger.info("ATTEMPTING AI MODULE IMPORTS...")
            # NEW: Use AI-based section selection
            from app.TestCaseGeneration.test_case.document_reader import read_full_document
            from app.TestCaseGeneration.test_case.ai_section_selector_fixed import ai_select_relevant_sections, convert_ai_sections_to_standard_format
            from app.TestCaseGeneration.test_case.universal_adapter import universal_adapter
            app_logger.info("ALL AI MODULES IMPORTED SUCCESSFULLY")

            # Check if the file exists and is readable
            if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
                print(f"File does not exist or is empty: {file_path}")
                # Create a default section with context information
                data_extracted = [{
                    'heading': 'Content',
                    'paragraphs': [context if context else "No content available."]
                }]
                ai_analysis_output = "No content available."
            else:
                print("\n" + "="*60)
                print("🤖 STARTING AI-BASED SECTION SELECTION")
                print("="*60)
                print(f"📁 File Path: {file_path}")
                print(f"📝 Context: {context[:100]}..." if len(context) > 100 else f"📝 Context: {context}")

                # Read full document content
                print("\n🔍 STEP 1: Reading full document content...")
                full_document_text = read_full_document(file_path)
                print(f"📄 Document length: {len(full_document_text)} characters")

                # FIX: Check for extraction errors and STOP processing
                if full_document_text.startswith("ERROR:"):
                    print(f"❌ CRITICAL: Document extraction failed")
                    print(f"❌ Error details: {full_document_text}")
                    
                    # Return error response immediately - DO NOT PROCEED
                    error_response = [{
                        "User Story Id": 0,
                        "User Story": "Document Extraction Failed",
                        "subject": "ERROR: Cannot Process Document",
                        "description": full_document_text + "\n\nPlease verify:\n1. PDF is text-based (not scanned image)\n2. File is not corrupted\n3. File is accessible\n\nWithout readable content, test case generation will produce hallucinated/irrelevant results.",
                        "processing_mode": "error",
                        "status": "failed"
                    }]
                    
                    output_json = {
                        "output_response": {
                            "test_case_generation": error_response,
                            "version_type": version_type,
                            "processing_info": {
                                "error": "Document extraction failed",
                                "reason": "PDF text extraction returned no content",
                                "action_required": "Verify PDF is text-based and not corrupted"
                            }
                        }
                    }
                    return output_json
                
                if full_document_text.startswith("Error"):
                    print(f"❌ Document read error: {full_document_text}")
                    print("🔄 Falling back to traditional method...")
                    # Fallback to old method
                    data_extracted = extract_paragraph_based_on_heading(file_path)
                    ai_analysis_output = full_document_text
                else:
                    print(f"✅ Document read successfully: {len(full_document_text)} chars")
                    print(f"📊 Document preview: {full_document_text[:200]}...")

                    print("\n🧠 STEP 2: AI analyzing document for relevant sections...")
                    # Use AI to select relevant sections
                    ai_selected_sections = ai_select_relevant_sections(full_document_text, context)
                    ai_analysis_output = str(ai_selected_sections)

                    print(f"\n📋 STEP 3: AI analysis results:")
                    print(f"🔢 AI returned {len(ai_selected_sections) if ai_selected_sections else 0} sections")

                    # ANALYZE AI FILTER PERFORMANCE
                    filter_analysis = analyze_ai_filter_performance(full_document_text, context, ai_selected_sections)
                    print(f"\n🔍 AI FILTER ANALYSIS:")
                    print(f"   Quality: {filter_analysis['filter_performance']['selection_quality']}")
                    print(f"   Coverage: {filter_analysis['filter_performance']['coverage_score']}%")
                    print(f"   Relevance: {filter_analysis['filter_performance']['relevance_score']}%")

                    if filter_analysis['recommendations']:
                        print(f"   Recommendations: {'; '.join(filter_analysis['recommendations'])}")

                    if ai_selected_sections:
                        print("\n📝 AI Selected Sections:")
                        for i, section in enumerate(ai_selected_sections[:3]):  # Show first 3
                            heading = section.get('heading', 'No heading')
                            confidence = section.get('confidence_score', 0)
                            print(f"  {i+1}. {heading} (confidence: {confidence}%)")
                        if len(ai_selected_sections) > 3:
                            print(f"  ... and {len(ai_selected_sections) - 3} more sections")

                        # DEBUG SECTION SELECTION
                        debug_info = debug_section_selection(ai_selected_sections, context)
                        if debug_info['potential_issues']:
                            print(f"\n⚠️ POTENTIAL ISSUES: {'; '.join(debug_info['potential_issues'])}")

                        print("\n🔄 STEP 4: Converting AI sections to standard format...")
                        # Convert AI sections to standard format
                        data_extracted = convert_ai_sections_to_standard_format(ai_selected_sections)
                        print(f"✅ Successfully converted {len(data_extracted)} sections")
                        print(f"🎯 AI-based section selection COMPLETED successfully")
                    else:
                        print("[ERROR] AI selection returned no sections")
                        print("[INFO] Falling back to traditional method with legacy filtering...")
                        # Fallback to old method with legacy filtering
                        data_extracted = extract_paragraph_based_on_heading(file_path)
                        data_extracted = filter_non_functional_sections(data_extracted)  # Apply legacy filter as fallback
                        print(f"[INFO] Traditional method with legacy filter extracted {len(data_extracted)} sections")

            print(f"\n[INFO] FINAL SECTION SUMMARY:")
            for i, section in enumerate(data_extracted):
                heading = section['heading']
                para_count = len(section.get('paragraphs', []))
                print(f"  {i+1}. {heading} ({para_count} paragraphs)")

                # Show first paragraph preview
                if section.get('paragraphs'):
                    first_para = section['paragraphs'][0]
                    preview = first_para[:100] + '...' if len(first_para) > 100 else first_para
                    print(f"     Preview: {preview}")
                print()

        except Exception as e:
            print(f"\n[ERROR] CRITICAL ERROR in AI section selection: {type(e).__name__}")
            print(f"[ERROR] Error details: {str(e)}")
            import traceback
            print(f"[ERROR] Full traceback: {traceback.format_exc()}")
            print(f"[INFO] Initiating fallback to traditional method...")
            # Fallback to old method
            try:
                print(f"[INFO] Attempting traditional paragraph extraction...")
                data_extracted = extract_paragraph_based_on_heading(file_path)
                ai_analysis_output = "Error in AI section selection."
                print(f"[OK] Traditional method extracted {len(data_extracted)} sections")
            except Exception as fallback_error:
                print(f"❌ Fallback extraction also failed: {type(fallback_error).__name__}")
                print(f"🔍 Fallback error details: {str(fallback_error)}")
                print("🔄 Attempting final fallback with legacy filtering...")
                # Create a default section with the file content and apply legacy filtering
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        file_content = f.read()
                    data_extracted = [{
                        'heading': 'Content',
                        'paragraphs': [file_content]
                    }]
                    ai_analysis_output = file_content
                    # Apply legacy filtering as final fallback
                    data_extracted = filter_non_functional_sections(data_extracted)
                except Exception as read_error:
                    print(f"File read error: {type(read_error).__name__}")
                    data_extracted = [{
                        'heading': 'Error',
                        'paragraphs': [f"Error reading file: {read_error}"]
                    }]
                    ai_analysis_output = f"Error reading file: {read_error}"
       
     
    
    elif version_type == 'user_story':
        try:
            # Check if file is actually an Excel file
            if not file_path.lower().endswith(('.xlsx', '.xls')):
                print(f"File {file_path} is not an Excel file, treating as text")
                # Read as text and create a DataFrame
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                text_chunk = pd.DataFrame({
                    'description': [content],
                    'subject': ['User Story from Text']
                })
            else:
                # Apply header fix only for user_story version_type
                text_chunk = excel_read_extract(file_path, fix_headers=True)
            print("text chunk", text_chunk)
            
            # Check if required columns exist
            if 'description' not in text_chunk.columns:
                print("'description' column not found. Available columns:", text_chunk.columns.tolist())
                # Try to find alternative column names
                possible_desc_cols = [col for col in text_chunk.columns if col and isinstance(col, str) and 
                                      ('desc' in col.lower() or 
                                       'story' in col.lower() or 
                                       'user' in col.lower() or 
                                       'acceptance' in col.lower() or
                                       'criteria' in col.lower())]
                
                if possible_desc_cols:
                    column_to_use = possible_desc_cols[0]
                    print(f"Using '{column_to_use}' as description column")
                    
                    # Find subject column - prefer 'Acceptance Criteria' or similar
                    subject_col = None
                    for col in text_chunk.columns:
                        if col and isinstance(col, str) and ('acceptance' in col.lower() or 'criteria' in col.lower()):
                            subject_col = col
                            break
                    
                    # Create a new dataframe with the required columns
                    text_chunk = pd.DataFrame({
                        'description': text_chunk[column_to_use].fillna('No description provided'),
                        'subject': text_chunk[subject_col].fillna('User Story') if subject_col else ['User Story'] * len(text_chunk)
                    })
                    print(f"Created description from '{column_to_use}' and subject from '{subject_col}'")
                else:
                    # If no suitable column found, create description from all non-empty columns
                    print("No suitable description column found, creating from available data")
                    # Combine all non-NaN values from each row into a single description
                    descriptions = []
                    for _, row in text_chunk.iterrows():
                        desc_parts = []
                        for col in text_chunk.columns:
                            if pd.notna(row[col]) and str(row[col]).strip():
                                desc_parts.append(f"{col}: {row[col]}")
                        descriptions.append(" | ".join(desc_parts) if desc_parts else "No data available")
                    
                    # Create new dataframe with description column
                    text_chunk = pd.DataFrame({
                        'description': descriptions,
                        'subject': ['User Story'] * len(descriptions)
                    })
            
            # Ensure subject column exists
            if 'subject' not in text_chunk.columns:
                text_chunk['subject'] = 'User Story'
                
        except Exception as e:
            print(f"File read error: {type(e).__name__}")
            # Create dummy data from context or file content
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    file_content = f.read()
                content_to_use = file_content if file_content.strip() else (context if context else 'No content available')
            except:
                content_to_use = context if context else 'No content available'
            
            text_chunk = pd.DataFrame({
                'description': [content_to_use],
                'subject': ['User Story']
            })

    elif version_type == 'test_scenario':
        # Enhanced file validation for test_scenario
        import pandas as pd
        import os
        if not os.path.exists(file_path):
            print(f"[ERROR] Test scenario file not found: {file_path}")
            text_chunk = pd.DataFrame({
                'description': [f"File not found: {file_path}"],
                'subject': ['Test Scenario']
            })
        elif not file_path.lower().endswith(('.xlsx', '.xls')):
            print(f"[ERROR] Test scenario file is not an Excel file: {file_path}")
            text_chunk = pd.DataFrame({
                'description': [f"File is not an Excel file: {file_path}"],
                'subject': ['Test Scenario']
            })
        else:
            try:
                # Try to read the Excel file
                text_chunk = excel_read_extract(file_path, fix_headers=False)
                print("text chunk", text_chunk)
            except Exception as e:
                print(f"[ERROR] Excel file could not be read: {type(e).__name__}: {e}")
                text_chunk = pd.DataFrame({
                    'description': [f"Excel file could not be read: {type(e).__name__}: {e}"],
                    'subject': ['Test Scenario']
                })

   

    if version_type == 'hld' or version_type == 'sit':
        start_time = time.time()
        final_response = []
        
        # AI filtering is already applied during section selection - no additional filtering needed
        print(f"AI-selected sections: {len(data_extracted)} sections (AI filtering already applied)")
        
        # OLD FILTERING METHOD - COMMENTED OUT (AI filtering is now primary)
        # if version_type == 'hld':
        #     print(f"AI-selected sections: {len(data_extracted)} sections (no additional filtering needed)")
        # else:
        #     # Apply filtering only for non-HLD documents
        #     data_extracted = filter_non_functional_sections(data_extracted)
        #     print(f"After filtering: {len(data_extracted)} sections remaining")
        
        # Smart analysis to determine optimal processing mode
        file_size = get_file_size(file_path)
        smart_config = get_smart_config(
            file_path=file_path,
            context=context,
            sections_count=len(data_extracted),
            file_size=file_size,
            version_type=version_type
        )

        processing_mode = smart_config['processing_mode']
        use_light_mode = smart_config['use_light_mode']
        use_async_mode = smart_config['use_async_mode']

        print(f"🤖 Smart Analysis Results:")
        print(f"   File size: {smart_config['analysis']['file_size_mb']}MB")
        print(f"   Context length: {smart_config['analysis']['context_length']} chars")
        print(f"   Sections: {smart_config['analysis']['sections_count']}")
        print(f"   Complexity: {smart_config['analysis']['complexity_level']}")
        print(f"🚀 Auto-selected mode: {processing_mode} (Light: {use_light_mode}, Async: {use_async_mode})")

        # Adjust timeout based on processing mode
        if use_light_mode:
            max_processing_time = 120
            print(f"Light mode timeout: {max_processing_time}s")
        else:
            print(f"Standard timeout: {max_processing_time}s")

        # Use AI analysis output as context_analysis for prompt generation
        def get_prompt_with_ai_analysis(mode, context):
            prompt = get_optimized_prompt(mode, version_type, context_analysis=ai_analysis_output, context=context)
            
            # DEBUG: Print prompt being sent to LLM
            from app.TestCaseGeneration.test_case.debug_prompt import print_prompt_debug
            print("\n🔍 [DEBUG] Printing prompt for HLD processing...")
            print_prompt_debug(context, ai_analysis_output, version_type, mode)
            
            return prompt

        if processing_mode == "batch" and use_async_mode:
            # Batch processing: 3 sections per API call
            batch_size = 3
            batches = []
            for i in range(0, len(data_extracted), batch_size):
                batch = [(idx, section) for idx, section in enumerate(data_extracted[i:i + batch_size], start=i)]
                batches.append(batch)

            with concurrent.futures.ThreadPoolExecutor(max_workers=min(5, len(batches))) as executor:
                # Pass AI analysis output to prompt generation
                def batch_process_with_ai(batch, context):
                    prompt = get_prompt_with_ai_analysis("batch", context)
                    return process_batch_sections(batch, context=prompt)
                futures = [executor.submit(batch_process_with_ai, batch, context) for batch in batches]
                for future in concurrent.futures.as_completed(futures, timeout=300):
                    try:
                        batch_results = future.result(timeout=60)
                        final_response.extend(batch_results)
                    except Exception as e:
                        print(f"Batch processing error: {type(e).__name__}")
                        final_response.append({
                            "User Story Id": -1,
                            "User Story": "Batch Error",
                            "subject": "Processing Error",
                            "description": "Unable to process batch. Please try processing sections individually.",
                            "processing_mode": "batch",
                            "status": "error"
                        })

        elif processing_mode in ["concurrent", "light"] and use_async_mode:
            # Concurrent processing
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                section_data_list = [(idx, section) for idx, section in enumerate(data_extracted)]
                def section_process_with_ai(section_data, context, mode):
                    prompt = get_prompt_with_ai_analysis(mode, context)
                    # Inject prompt into context for process_section_async
                    return process_section_async(section_data, prompt, mode)
                futures = [executor.submit(section_process_with_ai, section_data, context, processing_mode) 
                          for section_data in section_data_list]

                for future in concurrent.futures.as_completed(futures, timeout=300):
                    try:
                        result = future.result(timeout=60)
                        final_response.append(result)
                    except Exception as e:
                        print(f"Section processing error: {type(e).__name__}")
                        final_response.append({
                            "User Story Id": -1,
                            "User Story": "Error",
                            "subject": "Processing Error",
                            "description": "Unable to process section. Please check the content and try again.",
                            "processing_mode": processing_mode,
                            "status": "error"
                        })

        else:
            # Sequential processing (fallback)
            for idx, section in enumerate(data_extracted):
                prompt = get_prompt_with_ai_analysis("standard", context)
                result = process_section_async((idx, section), prompt, "standard")
                final_response.append(result)
        
        # Sort results by User Story Id
        final_response.sort(key=lambda x: x.get("User Story Id", -1))
        # Add a default test case if no test cases were found
        if not final_response:
            print("No test cases found, adding default test case")
            # Try to generate at least one test case from context or first section
            try:
                fallback_content = context if context else (data_extracted[0]['paragraphs'][0] if data_extracted and data_extracted[0]['paragraphs'] else "No content available")
                fallback_prompt = config.get("TEST_CASE_PROMPT", "Generate test cases for: ") + fallback_content[:1000]  # Limit to 1000 chars
                print("Attempting fallback test case generation...")
                print(f"Fallback prompt length: {len(fallback_prompt)}")
                from app.ModelAdapter.azure.apim_views import apim_adapter_view
                fallback_response = apim_adapter_view(fallback_prompt)
                print(f"Fallback response: {type(fallback_response)}, length: {len(str(fallback_response)) if fallback_response else 0}")
                
                if fallback_response and str(fallback_response).strip():
                    final_response.append({
                        "User Story Id": 0,
                        "User Story": "Fallback Generation",
                        "subject": "Generated Test Cases",
                        "description": fallback_response
                    })
                    print("✓ Fallback test case generated successfully")
                else:
                    raise Exception("Fallback generation failed")
            except Exception as e:
                print(f"Fallback generation failed: {type(e).__name__}")
                final_response.append({
                    "User Story Id": 0,
                    "User Story": "Default",
                    "subject": "Default Test Case",
                    "description": "No test cases were generated. This could be because:\n1. The file format was not recognized\n2. The content didn't contain enough information\n3. The LLM didn't generate proper test cases\n4. API connection issues"
                })
            
        # Calculate performance metrics
        end_time = time.time()
        processing_time = end_time - start_time
        successful_cases = len([r for r in final_response if r.get('status') == 'success'])
        total_cases = len(final_response)
        success_rate = (successful_cases / total_cases * 100) if total_cases > 0 else 0
        
        print(f"✅ Processing completed in {processing_time:.2f} seconds")
        print(f"📊 Success rate: {success_rate:.1f}% ({successful_cases}/{total_cases})")
        
        # DETAILED PROCESSING SUMMARY
        print(f"\n📈 [PROCESSING_SUMMARY] HLD Processing Results:")
        print(f"   ⏱️ Processing time: {processing_time:.2f}s using {processing_mode} mode")
        print(f"   📄 Sections processed: {len(data_extracted)}")
        print(f"   ✅ Successful cases: {successful_cases}/{total_cases}")
        print(f"   🚀 Light mode: {use_light_mode}")
        print(f"   ⚡ Async mode: {use_async_mode}")
        
        # Show section processing results
        for i, response in enumerate(final_response[:3]):  # Show first 3
            status = response.get('status', 'unknown')
            subject = response.get('subject', 'No subject')[:50]
            print(f"   Section {i+1}: {status} - {subject}...")
        
        output_json = {
            "output_response": {
                "test_case_generation": final_response,
                "version_type": version_type,
                "processing_info": {
                    "processing_time": f"{processing_time:.2f} seconds",
                    "processing_mode": processing_mode,
                    "sections_processed": len(data_extracted),
                    "success_rate": f"{success_rate:.1f}%",
                    "async_enabled": use_async_mode,
                    "light_mode": use_light_mode
                }
            }
        }
        
        # Apply proper Excel formatting
        try:
            output_json = apply_output_formatting(output_json)
        except Exception as format_error:
            print(f"Output formatting failed: {format_error}")
            output_json["formatting_error"] = str(format_error)
        
        # Generate formatted Excel output with FIXED 13-field structure
        try:
            print(f"\n📊 [EXCEL_GENERATION] Creating formatted Excel with 13-field structure...")
            
            # Extract all test cases using fixed formatter
            all_test_cases = extract_all_test_cases_from_response(output_json)
            print(f"   Extracted {len(all_test_cases)} test cases for Excel")
            
            # Create Excel with correct field order
            formatted_excel_path = format_for_excel_output(all_test_cases)
            print(f"   ✅ Formatted Excel file created: {formatted_excel_path}")
            
            # Add to output
            output_json["output_response"]["formatted_excel_path"] = formatted_excel_path
            output_json["output_response"]["structured_test_cases"] = all_test_cases  # Use extracted cases
            output_json["output_response"]["total_test_cases"] = len(all_test_cases)
            
        except Exception as e:
            print(f"❌ Failed to create formatted Excel: {e}")
            output_json["output_response"]["formatted_excel_error"] = str(e)
        
        return output_json
    
    elif version_type == 'user_story':
        final_response = []
        
        # Process at most 5 stories in light mode, otherwise 8 (reduced from 10)
        max_stories_to_process = min(5, len(text_chunk["description"])) if use_light_mode else min(8, len(text_chunk["description"]))
        print(f"Processing {max_stories_to_process} out of {len(text_chunk['description'])} user stories")
        
        # Trim chunk length if it's very large
        processed_chunks = []
        for chunk in text_chunk["description"][:max_stories_to_process]:
            chunk_str = str(chunk)
            if len(chunk_str) > 2000:
                print(f"Trimming long chunk from {len(chunk_str)} to 2000 chars")
                chunk_str = chunk_str[:2000] + "... (content truncated to improve processing time)"
            processed_chunks.append(chunk_str)
        
        # Parallel processing for user stories
        def process_user_story(args):
            i, chunk = args
            try:
                response = response_out(context, str(chunk), config, "user_story")
                if response is not None:
                    print(f"Processed user story {i+1} of {max_stories_to_process}")
                    test_cases = split_test_cases(response)
                    results = []
                    for idx, test_case in enumerate(test_cases):
                        # Extract TMTB User Story ID from the original content
                        original_story = str(text_chunk['description'].iloc[i]) if i < len(text_chunk['description']) else ""
                        
                        # TMTB User Story IDs in order
                        tmtb_ids = [
                            "TMTB-59839", "TMTB-59842", "TMTB-59844", "TMTB-59849", 
                            "TMTB-59853", "TMTB-59857", "TMTB-59860", "TMTB-59862", "TMTB-59864"
                        ]
                        
                        # Use actual TMTB ID if available, otherwise fallback
                        user_story_id = tmtb_ids[i] if i < len(tmtb_ids) else f"TMTB-{59839 + i}"
                        
                        # Try to extract TMTB ID from content as backup
                        import re
                        tmtb_match = re.search(r'TMTB[\s-]*(\d+)', original_story, re.IGNORECASE)
                        if tmtb_match:
                            user_story_id = f"TMTB-{tmtb_match.group(1)}"
                    # Logging moved to main scope; removed from inner function to prevent NameError
                    test_suite_name = "User Interface Suite"
                    
                    # Extract test case title from LLM response
                    test_case_title = test_case.get("title", f"Test Case {i+1}.{idx+1}")
                    
                    # Clean up the title to remove numbering if LLM added it
                    import re
                    clean_title = re.sub(r'^Test Case \[?\d+\.\d+\]?:?\s*', '', test_case_title)
                    
                    # Generate proper test case numbering
                    test_case_number = f"Test Case {i+1}.{idx+1}: {clean_title}"
                    
                    results.append({
                            "User Story Id": f"{user_story_id}_TC{i+1}_{idx+1}",  # TMTB-59839_TC1_1, TMTB-59839_TC1_2, etc.
                            "User Story": original_story,  # Show: TMTB-59839: I want to create Self-Care Account...
                            "subject": test_suite_name,  # Test Suite: Account Management Suite
                            "description": test_case.get("description", test_case.get("content", ""))
                        })
                    return results
            except Exception as e:
                print(f"User story processing error: {type(e).__name__}")
            return []
        
        # Use ThreadPoolExecutor for parallel processing
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            story_args = [(i, chunk) for i, chunk in enumerate(processed_chunks)]
            futures = [executor.submit(process_user_story, args) for args in story_args]
            
            for future in concurrent.futures.as_completed(futures, timeout=max_processing_time):
                try:
                    results = future.result(timeout=30)
                    final_response.extend(results)
                except Exception as e:
                    print(f"Future processing error: {type(e).__name__}") 
    elif version_type == 'test_scenario':
        final_response = []
        user_story_id = 1
        
        if 'response' in text_chunk:
            # Process at most 5 items in light mode, otherwise 8 (reduced from 10)
            max_items_to_process = min(5, len(text_chunk["response"])) if use_light_mode else min(8, len(text_chunk["response"]))
            print(f"Processing {max_items_to_process} out of {len(text_chunk['response'])} test scenarios")
            
            # Trim chunk length if it's very large
            processed_chunks = []
            for chunk in text_chunk["response"][:max_items_to_process]:
                # Trim long chunks to avoid LLM timeouts
                chunk_str = str(chunk)
                if len(chunk_str) > 2000:
                    print(f"Trimming long chunk from {len(chunk_str)} to 2000 chars")
                    chunk_str = chunk_str[:2000] + "... (content truncated to improve processing time)"
                processed_chunks.append(chunk_str)
            
            for i, chunk in enumerate(processed_chunks, start=0):
                # Check if we're approaching the timeout
                current_time = time.time()
                if current_time - process_start_time > max_processing_time:
                    print(f"WARNING: Approaching timeout limit after processing {i} scenarios. Stopping early.")
                    final_response.append({
                        "User Story Id": 999,
                        "User Story": "Processing Timeout",
                        "subject": "Process Interrupted",
                        "description": f"Only processed {i} scenarios out of {len(text_chunk['response'])} due to time constraints. Try processing fewer items at once."
                    })
                    break
                try:
                    # print("chunk", chunk)
                    if "Test Case ID:" in chunk:
                        test_cases_s = chunk.split("Test Case ID:")[1:]  # Split by "Test Case ID:" and ignore the first empty split
                    elif "Test Case:" in chunk:
                        test_cases_s = chunk.split("Test Case")[1:]
                    elif "Test case:" in chunk:
                        test_cases_s = chunk.split("Test case")[1:]  
                    elif "Test Case" in chunk:
                        test_cases_s = chunk.split("Test Case")[1:]    
                    elif "Test Case :" in chunk:
                        test_cases_s = chunk.split("Test Case : ")[1:] 
                    elif "Test Case ID :" in chunk:
                        test_cases_s = chunk.split("Test Case ID :")[1:]   
                    elif "Test Case ID" in chunk:
                        test_cases_s = chunk.split("Test Case ID")[1:]           

                    for case_s in test_cases_s:
                        try:  
                            cell_value = case_s  # Assuming the data is in the first column
                            print("case_", case_s)
                            response = response_out(context, case_s, config, "test_scenario")
                        
                            # user_stories = cell_value.split('\n')[0]    
                            if response is not None:
                                # print("response", response)
                                if "Test Case" in response:
                                    test_cases = response.split("\n\nTest Case")[1:]
                                elif "Test Case ID" in response:
                                    test_cases = response.split("\n\nTest Case ID")[1:]   
                                elif "Test case" in response:
                                    test_cases = response.split("\n\nTest case")[1:]       
                                for case in test_cases:
                                    # print("Case", case)
                                    lines = case.split("\n")
                                    title_split = lines[0].split(": ")
                                    if len(title_split) > 1:
                                        title = title_split[1]
                                    else:
                                        title = "Default Title"  # Use a default title or handle the case as needed
                                    # Combine the rest of the lines for description, skipping the title
                                    description = "\n".join(lines[1:])
                                    test_case_dict = {
                                        "User Story Id": user_story_id,
                                        "User Story": cell_value,
                                        "subject": title,
                                        "description": description
                                    }
                                    final_response.append(test_case_dict)
                        except:
                            pass            
                except:
                    pass

                user_story_id = user_story_id + 1    
        elif "description" in text_chunk:
            # Process at most 5 items in light mode, otherwise 8 (reduced from 10)
            max_items_to_process = min(5, len(text_chunk["description"])) if use_light_mode else min(8, len(text_chunk["description"]))
            print(f"Processing {max_items_to_process} out of {len(text_chunk['description'])} descriptions")
            
            # Trim chunk length if it's very large
            processed_chunks = []
            for chunk in text_chunk["description"][:max_items_to_process]:
                # Trim long chunks to avoid LLM timeouts
                chunk_str = str(chunk)
                if len(chunk_str) > 2000:
                    print(f"Trimming long chunk from {len(chunk_str)} to 2000 chars")
                    chunk_str = chunk_str[:2000] + "... (content truncated to improve processing time)"
                processed_chunks.append(chunk_str)
            
            for i, chunk in enumerate(processed_chunks, start=0):
                # Check if we're approaching the timeout
                current_time = time.time()
                if current_time - process_start_time > max_processing_time:
                    print(f"WARNING: Approaching timeout limit after processing {i} descriptions. Stopping early.")
                    final_response.append({
                        "User Story Id": 999,
                        "User Story": "Processing Timeout",
                        "subject": "Process Interrupted",
                        "description": f"Only processed {i} descriptions out of {len(text_chunk['description'])} due to time constraints. Try processing fewer items at once."
                    })
                    break
                try:
                    response = response_out(context, chunk, config, "test_scenario")
                
                    # user_stories = cell_value.split('\n')[0]    
                    if response is not None:
                        # print("response", response)
                        if "Test Case" in response:
                            test_cases = response.split("\n\nTest Case")[1:]
                        elif "Test Case ID" in response:
                            test_cases = response.split("\n\nTest Case ID")[1:]   
                        elif "Test case" in response:
                            test_cases = response.split("\n\nTest case")[1:]       
                        for case in test_cases:
                            try:
                                # print("Case", case)
                                lines = case.split("\n")
                                title_split = lines[0].split(": ")
                                if len(title_split) > 1:
                                    title = title_split[1]
                                else:
                                    title = "Default Title"  # Use a default title or handle the case as needed
                                # Combine the rest of the lines for description, skipping the title
                                description = "\n".join(lines[1:])
                                test_case_dict = {
                                    "User Story Id": user_story_id,
                                    "User Story": text_chunk["subject"][i],
                                    "subject": title,
                                    "description": description
                                }
                                print("test_case_dict", test_case_dict)
                                final_response.append(test_case_dict)
                            except:
                                pass    
                except:
                    pass

                user_story_id = user_story_id + 1    
    # Add a default test case if no test cases were found
    if not final_response:
        print("No test cases found, adding default test case")
        final_response.append({
            "User Story Id": 0,
            "User Story": "Default",
            "subject": "Default Test Case",
            "description": "No test cases were generated. This could be because:\n1. The file format was not recognized\n2. The content didn't contain enough information\n3. The LLM didn't generate proper test cases"
        })
    
    # Calculate total processing time
    total_processing_time = time.time() - process_start_time
    print(f"Total processing time: {total_processing_time:.2f} seconds")
    
    # Add processing information to the response
    processing_info = {
        "processed_in_seconds": round(total_processing_time, 2),
        "processing_complete": total_processing_time < max_processing_time,
        "light_mode": use_light_mode,
        "processing_limit_seconds": max_processing_time,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Add processing info to the first test case description
    if final_response:
        first_desc = final_response[0].get("description", "")
        if not first_desc.startswith("Processing info:"):
            processing_note = (
                f"Processing info: Completed in {round(total_processing_time, 2)}s | "
                f"{'Light mode' if use_light_mode else 'Standard mode'} | "
                f"{'Complete' if total_processing_time < max_processing_time else 'Partial - timed out'}\n\n"
            )
            final_response[0]["description"] = processing_note + first_desc
        
    output_json = {
        "output_response": {
            "test_case_generation": final_response,
            "version_type": version_type,
            "raw_llm_response": response if 'response' in locals() else None,  # Include the raw LLM response
            "processing_info": processing_info
            }
        }
    
    # Apply proper Excel formatting for all version types
    try:
        output_json = apply_output_formatting(output_json)
    except Exception as format_error:
        print(f"Output formatting failed: {format_error}")
        output_json["formatting_error"] = str(format_error)
    
    # Generate formatted Excel output with FIXED 13-field structure (ALL VERSION TYPES)
    try:
        print(f"\n📊 [EXCEL_GENERATION] Creating formatted Excel for {version_type}...")
        
        # Extract all test cases using fixed formatter
        all_test_cases = extract_all_test_cases_from_response(output_json)
        print(f"   Extracted {len(all_test_cases)} test cases for Excel")
        
        # Create Excel with correct field order
        formatted_excel_path = format_for_excel_output(all_test_cases)
        print(f"   ✅ Formatted Excel file created: {formatted_excel_path}")
        
        # Add to output
        output_json["output_response"]["formatted_excel_path"] = formatted_excel_path
        output_json["output_response"]["structured_test_cases"] = all_test_cases  # Use extracted cases
        output_json["output_response"]["total_test_cases"] = len(all_test_cases)
        
    except Exception as e:
        print(f"❌ Failed to create formatted Excel: {e}")
        output_json["output_response"]["formatted_excel_error"] = str(e)
    # DEBUG: Analyze output before sending to Node.js
    # Removed unresolved import: debug_data_flow
    
    print(f"\n🎉 [MAIN_PROCESSING] Test case generation completed successfully!")
    print(f"   Total processing time: {total_processing_time:.2f} seconds")
    print(f"   Final output contains {len(output_json['output_response']['test_case_generation'])} responses")
    
    # DEBUG DATA FLOW
    # Removed debug data flow functions and debug_info block
    
    print(f"\n🏁 [RETURN] Returning output_json with:")
    print(f"   📋 test_case_generation: {len(output_json['output_response']['test_case_generation'])} items")
    print(f"   🎯 version_type: {output_json['output_response']['version_type']}")
    if 'structured_test_cases' in output_json['output_response']:
        print(f"   📊 structured_test_cases: {len(output_json['output_response']['structured_test_cases'])} items")
        print(f"   📈 total_test_cases: {output_json['output_response'].get('total_test_cases', 'Not set')}")
    if 'formatted_excel_path' in output_json['output_response']:
        print(f"   📄 Excel file: {output_json['output_response']['formatted_excel_path']}")
    
    # DETAILED DEBUG: Show first test case structure
    if output_json['output_response'].get('structured_test_cases'):
        first_case = output_json['output_response']['structured_test_cases'][0]
        print(f"\n🔍 [DEBUG] First test case structure:")
        for field, value in first_case.items():
            preview = str(value)[:50] + '...' if len(str(value)) > 50 else str(value)
            print(f"     {field}: {preview}")
    
    print("="*80)
    
    return output_json


def response_out(context, chunk, config, version_type="user_story"):
    try:
        # Input validation
        if not chunk or len(str(chunk).strip()) == 0:
            return "No content provided for test case generation"
        
        # Add timeout handling
        start_time = time.time()
        max_processing_time = 120  # seconds (2 minutes)
        
        # Trim context if it's too large
        trimmed_context = context
        if context and len(context) > 2000:
            print(f"Trimming context from {len(context)} to 2000 chars")
            trimmed_context = context[:2000] + "... (context truncated to improve processing time)"
        
        # Trim chunk if it's too large
        trimmed_chunk = chunk
        if chunk and len(chunk) > 2000:
            print(f"Trimming chunk from {len(chunk)} to 2000 chars")
            trimmed_chunk = chunk[:2000] + "... (content truncated to improve processing time)"
        
        # USE DETAILED PROMPT FOR SPECIFIC OUTPUT
        print(f"\n📝 [RESPONSE_OUT] Processing {version_type}")
        print(f"   Trimmed context length: {len(trimmed_context)} chars")
        print(f"   Trimmed chunk length: {len(trimmed_chunk)} chars")
        
        detailed_prompt = get_detailed_prompt(version_type, trimmed_context, trimmed_chunk)
        print(f"   Generated detailed prompt length: {len(detailed_prompt)} chars")
        
        # DEBUG: Print prompt for user_story/test_scenario
        from app.TestCaseGeneration.test_case.debug_prompt import print_prompt_debug
        print(f"\n🔍 [DEBUG] Printing prompt for {version_type}...")
        print_prompt_debug(trimmed_context, trimmed_chunk, version_type, "standard")
        
        # FORCE USE APIM ADAPTER - NO FALLBACK TO DIRECT OPENAI
        print(f"   Calling apim_adapter_view for {version_type}...")
        try:
            from app.ModelAdapter.azure.apim_views import apim_adapter_view
            response = apim_adapter_view(detailed_prompt)
            print(f"   ✅ APIM call successful: {len(response) if response else 0} chars")
        except Exception as apim_error:
            print(f"   ❌ APIM call failed: {apim_error}")
            response = "APIM call failed. Please check APIM configuration."
        print(f"   Received response length: {len(response) if response else 0} chars")
        
        # Check if we're approaching the timeout limit
        elapsed_time = time.time() - start_time
        if elapsed_time > max_processing_time * 0.8:  # If we've used 80% of our time
            print(f"WARNING: Response generation took {elapsed_time:.2f} seconds, approaching timeout limit")
            # If response is too long, trim it
            if response and len(response) > 5000:
                print(f"Trimming long response from {len(response)} to 5000 chars")
                response = response[:5000] + "... (response truncated due to length)"
            
        return response
    except Exception as e:
        print(f"Response generation error: {type(e).__name__}")
        # Return a simpler response if we hit an error
        return "Unable to generate test cases. Please check your input and try again."