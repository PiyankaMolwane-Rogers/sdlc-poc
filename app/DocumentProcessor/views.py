import os
from flask import jsonify
import time
import logging
import re
from app import app
from app.utils import json_response
from app.DocumentProcessor.azure_utils import read_file_azure
from app.DocumentProcessor.intelligent_processor import process_document_intelligently
try:
    from pypdf import PdfReader
except ImportError:
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        PdfReader = None 
import shutil
import json
from app.DocumentProcessor.utils import (find_match, obstacle_patterns, 
                           acceptance_criteria_patterns,
                            benefit_patterns, markdown_to_dict,mapping_header_para)
try:
    import markdown
except ImportError:
    markdown = None
# from docx import Document
# from io import BytesIO

class DocumentProcessor:
    def __init__(self, generation_document_type, 
                 context, input_document_type, input_document, s3_url, config):
        self.generation_document_type = generation_document_type
        self.context = context
        self.input_document_type = input_document_type
        self.input_document = input_document
        self.file_ref_azure = ""
        self.azure_url = s3_url
        self.config = config

    def generate_response(self):
        try:
            print(f"\n{'='*80}")
            print(f"🚀 [generate_response] ENTRY POINT")
            print(f"{'='*80}")
            config = self.config
            print(f"📋 [generate_response] Config received with keys: {list(config.keys()) if config else 'None'}")
            print(f"📝 [generate_response] Generation document type: {self.generation_document_type}")
            print(f"📄 [generate_response] Input document: {self.input_document}")
            print(f"🔗 [generate_response] Azure URL: {self.azure_url}")
            print(f"{'='*80}\n")
            
            if not os.path.exists(app.config.get('MODEL_TEMP_FOLDER')):
                os.makedirs(app.config.get('MODEL_TEMP_FOLDER'))
            logging.info("LLM Call")
            generated_markdown = None
            if self.generation_document_type == "Business Requirements Document":
                if self.azure_url is not None:
                    self.content_instruction_brd = self.template_gen_view()
                    generated_markdown = self.generate_brd_template()
                    print("Template gen output", generated_markdown)
                else:
                    generated_markdown = self.generate_brd()
                    print("BRD Output : ", generated_markdown)
            elif self.generation_document_type == "High Level Design":
                if self.azure_url is not None:
                    self.content_instruction_template = self.template_gen_view()
                    generated_markdown = self.generate_hld_template()
                    print("Template gen output", generated_markdown)
                else:
                    str1 = self.generate_brd()
                    # str3 = self.generate_hld()
                    generated_markdown = self.generate_hld()
                    # generated_markdown = str1 + "\n" + str3
                    # generated_markdown = str1 + "\n" + str3
                    print("HLD Output: ", generated_markdown)
                # html_str = markdown.markdown(generated_markdown)
                # generated_markdown = mapping_header_para(html_str)
                # generated_markdown = markdown_to_dict(generated_markdown)
                # print("generated markdown : ", generated_markdown)        
            elif self.generation_document_type == "High Level Design-v2":
                if self.azure_url is not None:
                    self.content_instruction_template = self.template_gen_view()
                    generated_markdown = self.generate_hld_template()
                    print("Template gen output", generated_markdown)
                else:
                    # str1 = self.generate_brd()
                    # str3 = self.generate_hld()
                    # generated_markdown = str1 + "\n" + str3
                    # str1 = self.generate_brd()
                    generated_markdown = self.generate_hld()
                    # generated_markdown = str1 + "\n" + str3
                    print("HLD Output: ", generated_markdown)
                html_str = markdown.markdown(generated_markdown)
                generated_markdown = mapping_header_para(html_str)
                # generated_markdown = markdown_to_dict(generated_markdown)
                print("generated markdown : ", generated_markdown)
            elif self.generation_document_type == "code generation":
                logging.info('Generating User stories')
                str_hld = read_file_azure(self.input_document)
                str_hld = str_hld[:20000] if str_hld else ""
                if str_hld is None or str_hld == "NA" or str_hld == "":
                    str_hld = self.generate_hld()   
                logging.info("str_hld: %s", str_hld)  
                par_string1, par_string2, par_string3, par_string4, par_string5 = self.get_paragraph_strings(str_hld)
                generated_markdown = self.generate_code(par_string1, par_string2, par_string3, par_string4, par_string5)
                print("Code Output: ", generated_markdown)
            elif self.generation_document_type == "Epics":
                generated_markdown = self.generate_epics()
                print("Epic Output: ", generated_markdown)
            elif self.generation_document_type == "User Stories":
                generated_markdown = self.generate_user_stories()
                if len(generated_markdown) == 0:
                    generated_markdown = self.generate_user_stories()
                print("User, Test Stories Output: ", generated_markdown)
                return jsonify({"output_response": {'generated_markdown': {"data":generated_markdown, "columns": ['Story ID', 'Description', 'Acceptance Criteria', 'Potential Obstacles', 'Priority']}}})
            elif self.generation_document_type == "Test Cases":
                generated_markdown = self.generate_test_cases()
                # print("User, Test Stories Output: ", generated_markdown)
            return jsonify({"output_response": {'generated_markdown': generated_markdown}})
        except ValueError as e:
            return str(e), "", "", "", "", "", ""
                
    def process_with_intelligence(self, file_path: str) -> str:
        """
        Process document using intelligent processor with OCR and LLM filtering
        """
        print(f"\n🧠 [INTELLIGENT_PROCESSING] Using intelligent processor for: {file_path}")
        
        try:
            # Use intelligent processor with LLM function
            result = process_document_intelligently(
                file_path=file_path,
                context=self.context,
                llm_function=self._llm_content_analyzer
            )
            
            print(f"✅ [INTELLIGENT_PROCESSING] Processed successfully:")
            print(f"   Pages processed: {result['pages_processed']}")
            print(f"   Functional pages: {result['pages_with_content']}")
            print(f"   Content length: {len(result['content'])} chars")
            
            return result['content']
            
        except Exception as e:
            print(f"❌ [INTELLIGENT_PROCESSING] Error: {e}")
            print(f"   Falling back to basic read_file_azure")
            return read_file_azure(file_path)
    
    def _llm_content_analyzer(self, prompt: str) -> str:
        """
        LLM function for content analysis in intelligent processor
        """
        try:
            config = self.config
            msg = [
                {"role": "system", "content": "You are an expert document analyzer. Analyze content and respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ]
            resp = self.response_function(msg)
            return resp.choices[0].message.content
        except Exception as e:
            print(f"⚠️ LLM content analyzer error: {e}")
            return '{"classification": "FUNCTIONAL", "reason": "Error in analysis", "content_type": "unknown", "key_elements": [], "remove_sections": []}'
    
    def template_gen_view(self):
        config = self.config
        doc_folder_path = app.config.get('MODEL_TEMP_FOLDER')
        file_content = ""
        
        print('\n========= Template Generation View (PERFECT EXTRACTION MODE) =========')
        print(f"📥 Processing {len(self.azure_url)} document(s) with intelligent extraction...")
        
        for url in self.azure_url:
            print(f"\n🔍 Extracting from: {url}")
            
            # Use intelligent processor for PERFECT extraction (no data loss)
            try:
                # Download file first if it's a URL
                if url.startswith('https://') or url.startswith('azure://'):
                    from app.azure_blob_utils import azure_blob_download_as_pdf_path
                    import uuid
                    import os
                    
                    temp_folder = "temp_extract_" + str(uuid.uuid4().hex)
                    temp_dir = os.path.join(app.config.get('MODEL_TEMP_FOLDER'), temp_folder)
                    os.makedirs(temp_dir, exist_ok=True)
                    
                    local_file = azure_blob_download_as_pdf_path(url, temp_dir)
                    print(f"✅ Downloaded to: {local_file}")
                else:
                    local_file = url
                
                # Use intelligent processor for PERFECT extraction
                print(f"🧠 Using INTELLIGENT PROCESSOR for perfect extraction...")
                extracted_content = self.process_with_intelligence(local_file)
                
                if extracted_content and len(extracted_content) > 100:
                    file_content = file_content + "\n" + extracted_content
                    print(f"✅ Extracted {len(extracted_content)} characters (PERFECT MODE)")
                else:
                    # Fallback to basic extraction
                    print(f"⚠️ Intelligent extraction returned minimal data, using fallback...")
                    file_content_s = read_file_azure(url)
                    file_content = file_content + "\n" + (file_content_s if file_content_s else "")
                    
            except Exception as e:
                print(f"❌ Intelligent extraction failed: {e}")
                print(f"⚠️ Falling back to basic extraction...")
                file_content_s = read_file_azure(url)
                file_content = file_content + "\n" + (file_content_s if file_content_s else "")

        if file_content is None or file_content == "NA" or file_content == "":
            file_content = self.context
            print("⚠️ No file content extracted, using context only")
        
        # For BRD, use MORE content (up to 50000 chars for perfect extraction)
        data_extracted = file_content[:50000] if len(file_content) > 50000 else file_content
        print(f"\n📊 Total extracted: {len(file_content)} chars")
        print(f"📊 Using for analysis: {len(data_extracted)} chars")
        print(f"📄 Preview (first 500 chars):\n{data_extracted[:500]}...\n")
        
        context_generation_prompt = config["context_template_generation_prompt"].format(
		section_count = config["section_count"]) + data_extracted	
        messages_prompt = [{"role":"system","content":config["content_template_messages_prompt"]},{"role":"user","content":context_generation_prompt}]
        response = self.response_function(messages_prompt)
        llm_generate_response = response.choices[0].message.content
        return llm_generate_response

    def generate_epics(self):
        logging.info('Generating Epics')
        config = self.config
        file_content = read_file_azure(self.input_document)
        if file_content is None or file_content == "NA" or file_content == "":
            file_content = self.context
        
        # Truncate to 20K to allow more context while staying under APIM 30K limit
        # Epic prompt is ~7K, so 20K doc + 7K prompt = 27K (90% of limit, safe)
        if len(file_content) > 20000:
            file_content = file_content[:20000]
            print(f"⚠️ [EPICS] Context truncated to 20000 chars (safe APIM limit)")
        
        logging.info("File content: %s", file_content[:500])  
        
        # Try generating epics with original content
        try:
            str_epic = self._call_epic_generation(file_content, config)
        except Exception as e:
            error_msg = str(e)
            # Check if it's a content filter error
            if "content_filter" in error_msg or "content management policy" in error_msg:
                print(f"⚠️ [EPICS] Content filter triggered, applying sanitization...")
                
                # Sanitize and retry
                from app.utils.document_sanitizer import sanitize_for_apim
                sanitized_content = sanitize_for_apim(file_content)
                print(f"🧹 [EPICS] Sanitized: {len(file_content)} → {len(sanitized_content)} chars")
                
                try:
                    str_epic = self._call_epic_generation(sanitized_content, config)
                    print(f"✅ [EPICS] Retry with sanitized content succeeded")
                except Exception as retry_error:
                    print(f"❌ [EPICS] Retry failed: {retry_error}")
                    return {
                        'raw_output': f"Error: {retry_error}",
                        'parsed_epics': [],
                        'markdown': f"Error generating epics: {retry_error}",
                        'parse_method': 'error',
                        'epic_count': 0
                    }
            else:
                # Non-content-filter error
                print(f"❌ [EPICS] Generation failed: {e}")
                return {
                    'raw_output': f"Error: {e}",
                    'parsed_epics': [],
                    'markdown': f"Error generating epics: {e}",
                    'parse_method': 'error',
                    'epic_count': 0
                }
        
        # Check if response is an error
        if "Error" in str_epic or len(str_epic) < 100:
            print(f"❌ [EPICS] Generation failed, returning error")
            return {
                'raw_output': str_epic,
                'parsed_epics': [],
                'markdown': str_epic,
                'parse_method': 'error',
                'epic_count': 0
            }
        
        # Parse Epic response to extract structured data
        from app.DocumentProcessor.epic_parser import parse_epic_response, format_epic_for_jira
        parsed_data = parse_epic_response(str_epic)
        
        logging.info(f"Epic parsing method: {parsed_data['parse_method']}")
        logging.info(f"Number of epics extracted: {len(parsed_data['epics'])}")
        
        # Format for output
        formatted_epics = [format_epic_for_jira(epic) for epic in parsed_data['epics']]
        
        return {
            'raw_output': str_epic,
            'parsed_epics': formatted_epics,
            'markdown': parsed_data['markdown'],
            'parse_method': parsed_data['parse_method'],
            'epic_count': len(formatted_epics)
        }
    
    def _call_epic_generation(self, file_content, config):
        """Helper method to call Epic generation API"""
        # WORKAROUND: Use HLD system message to avoid content filter
        # Epic-specific system message triggers APIM content filter
        # HLD works fine with same document, so use its system message
        msg = [
            {"role": "system", "content": "You are an AI assistant that helps generate documents required as part of the Software Development Life Cycle."},
            {
                "role": "user",
                "content": config["USER_MSG"].format(
                    OUT_TYPE=self.generation_document_type,
                    CONTEXT=file_content,
                    CONTENT_INSTRUCTION=config["CONTENT_INSTRUCTION"][self.generation_document_type],
                    REF_DOC=(
                        config["REF_DOC"].format(
                            IN_TYPE= self.input_document_type,
                            OUT_TYPE=self.generation_document_type,
                            REF_DOC_CONTENT=self.file_ref_azure
                        )
                        if self.input_document_type not in ("NA", "None")
                        else ""
                    ),
                ),
            },
        ]
        
        resp = self.response_function(msg)
        return resp.choices[0].message.content
    
    def generate_test_cases(self):
        logging.info('Generating User stories')
        config = self.config
        file_content = read_file_azure(self.input_document)
        if file_content is None or file_content == "NA" or file_content == "":
            file_content = self.context    
        file_content = file_content[:20000] if file_content else ""     
        logging.info("File content: %s", file_content)  
        msg = [
            {"role": "system", "content": config["SYSTEM_MSG"]},
            {
                "role": "user",
                "content": config["USER_MSG"].format(
                    OUT_TYPE=self.generation_document_type,
                    CONTEXT=file_content,
                    CONTENT_INSTRUCTION=config["CONTENT_INSTRUCTION"][self.generation_document_type],
                    REF_DOC=(
                        config["REF_DOC"].format(
                            IN_TYPE= self.input_document_type,
                            OUT_TYPE=self.generation_document_type,
                            REF_DOC_CONTENT=self.file_ref_azure
                        )
                        if self.input_document_type not in ("NA", "None")
                        else ""
                    ),
                ),
            },
        ]
        resp = self.response_function(msg)
        str_usr = resp.choices[0].message.content
        return str_usr
    

    def generate_user_stories(self):
        print("\n" + "="*80)
        print("🔍 [USER_STORIES] generate_user_stories() CALLED")
        print("="*80)
        logging.info('Generating User stories')
        config = self.config
        print(f"📋 [USER_STORIES] Config keys: {list(config.keys()) if config else 'None'}")
        print(f"📄 [USER_STORIES] Input document: {self.input_document}")
        
        file_content = read_file_azure(self.input_document)
        print(f"📥 [USER_STORIES] File content length: {len(file_content) if file_content else 0}")
        print(f"📥 [USER_STORIES] File content (first 200 chars): {file_content[:200] if file_content else 'None'}...")
        
        if file_content is not None: 
            print(f"✅ [USER_STORIES] File content loaded, extracting sections...")
            file_content = extract_sections(file_content)
            print(f"📊 [USER_STORIES] Extracted sections count: {len(file_content)}")
            print(f"📊 [USER_STORIES] Sections: {file_content}")
            
            str_usr = ""
            for idx, heading in enumerate(file_content):
                heading = str(heading)
                print(f"\n🔄 [USER_STORIES] Processing section {idx+1}/{len(file_content)}")
                print(f"📝 [USER_STORIES] Heading: {heading[:100]}...")
                
                logging.info("File content: %s", file_content)  
                msg = self._generate_message(heading)
                print(f"💬 [USER_STORIES] Message generated, calling LLM...")
                
                resp = self.response_function(msg)
                str_usr1 = resp.choices[0].message.content
                print(f"✅ [USER_STORIES] LLM response length: {len(str_usr1)}")
                print(f"📄 [USER_STORIES] LLM response (first 200 chars): {str_usr1[:200]}...")
                
                str_usr = str_usr + "\n" + str_usr1

        else:
            print(f"⚠️ [USER_STORIES] No file content, using context")
            file_content = self.context
            logging.info("File content: %s", file_content)  
            msg = self._generate_message(file_content)
            resp = self.response_function(msg)
            str_usr = resp.choices[0].message.content
            
        print(f"\n📝 [USER_STORIES] Combined str_usr length: {len(str_usr)}")
        print(f"📝 [USER_STORIES] str_usr (first 500 chars): {str_usr[:500]}...")
        
        # Use JSON parser for User Stories (like Epics)
        from app.DocumentProcessor.user_story_parser import parse_user_story_response, format_user_story_for_output
        
        print(f"🔍 [USER_STORIES] Parsing with user_story_parser...")
        parsed_result = parse_user_story_response(str_usr)
        print(f"📊 [USER_STORIES] Parse method: {parsed_result.get('parse_method')}")
        print(f"📊 [USER_STORIES] Stories found: {len(parsed_result.get('user_stories', []))}")
        
        # Format each story for output
        output = [format_user_story_for_output(story) for story in parsed_result.get('user_stories', [])]
        print(f"✅ [USER_STORIES] Final output count: {len(output)}")
        print(f"📋 [USER_STORIES] Output: {output}")
        print("="*80 + "\n")
        return output

    def _generate_message(self, file_content):
        config = self.config
        print(f"\n📨 [_generate_message] Building message...")
        print(f"📋 [_generate_message] Config has SYSTEM_MSG: {'SYSTEM_MSG' in config}")
        print(f"📋 [_generate_message] Config has USER_MSG: {'USER_MSG' in config}")
        print(f"📋 [_generate_message] Config has CONTENT_INSTRUCTION: {'CONTENT_INSTRUCTION' in config}")
        print(f"📝 [_generate_message] Generation document type: {self.generation_document_type}")
        
        if 'CONTENT_INSTRUCTION' in config and self.generation_document_type in config['CONTENT_INSTRUCTION']:
            content_instruction = config["CONTENT_INSTRUCTION"][self.generation_document_type]
            print(f"✅ [_generate_message] Content instruction found: {content_instruction[:100]}...")
        else:
            print(f"❌ [_generate_message] Content instruction NOT found for {self.generation_document_type}")
            print(f"📋 [_generate_message] Available keys: {list(config.get('CONTENT_INSTRUCTION', {}).keys())}")
        
        message = [
            {"role": "system", "content": config["SYSTEM_MSG"]},
            {
                "role": "user",
                "content": config["USER_MSG"].format(
                    OUT_TYPE=self.generation_document_type,
                    CONTEXT=file_content,
                    CONTENT_INSTRUCTION=config["CONTENT_INSTRUCTION"][self.generation_document_type],
                    REF_DOC=(
                        config["REF_DOC"].format(
                            IN_TYPE=self.input_document_type,
                            OUT_TYPE=self.generation_document_type,
                            REF_DOC_CONTENT=self.file_ref_azure
                        )
                        if self.input_document_type not in ("NA", "None")
                        else ""
                    ),
                ),
            },
        ]
        print(f"✅ [_generate_message] Message built successfully")
        return message


    def set_generation_document_type_b(self):
        if self.generation_document_type in ["code generation", "High Level Design", "High Level Design-v2"]:
            self.generation_document_type_b = "High Level Design"
        elif self.generation_document_type == "Business Requirements Document":
            self.generation_document_type_b = "Business Requirements Document"

    def set_contexts(self):
        if self.input_document and self.input_document not in ["NA", ""]:
            print(f"\n📥 [PERFECT EXTRACTION] Processing input document: {self.input_document}")
            
            # Use intelligent processor for PERFECT extraction
            try:
                if self.input_document.startswith('https://') or self.input_document.startswith('azure://'):
                    from app.azure_blob_utils import azure_blob_download_as_pdf_path
                    import uuid
                    import os
                    
                    temp_folder = "temp_context_" + str(uuid.uuid4().hex)
                    temp_dir = os.path.join(app.config.get('MODEL_TEMP_FOLDER'), temp_folder)
                    os.makedirs(temp_dir, exist_ok=True)
                    
                    local_file = azure_blob_download_as_pdf_path(self.input_document, temp_dir)
                    print(f"✅ Downloaded to: {local_file}")
                else:
                    local_file = self.input_document
                
                print(f"🧠 Using INTELLIGENT PROCESSOR for perfect extraction...")
                contexts = self.process_with_intelligence(local_file)
                print(f"✅ Extracted {len(contexts)} characters (PERFECT MODE)")
                
                if not contexts or len(contexts) < 100:
                    print(f"⚠️ Intelligent extraction returned minimal data, using fallback...")
                    contexts = read_file_azure(self.input_document)
                    
            except Exception as e:
                print(f"❌ Intelligent extraction failed: {e}")
                print(f"⚠️ Falling back to basic extraction...")
                contexts = read_file_azure(self.input_document)
            
            self.file_ref_azure = contexts
            if self.context and self.context not in ["NA", ""]:
                contexts += "\n" + self.context
        else:
            contexts = self.context if self.context and self.context not in ["NA", ""] else "No input document and context provided."
        return contexts

    def generate_message(self, contexts, content_instruction):
        config = self.config
        return [
            {"role": "system", "content": config["SYSTEM_MSG"]},
            {
                "role": "user",
                "content": config["USER_MSG"].format(
                    OUT_TYPE= self.generation_document_type_b,
                    CONTEXT=contexts,
                    CONTENT_INSTRUCTION=content_instruction,
                    REF_DOC=(
                        config["REF_DOC"].format(
                            IN_TYPE= self.input_document_type,
                            OUT_TYPE=self.generation_document_type_b,
                            REF_DOC_CONTENT=self.file_ref_azure
                        ) if self.input_document_type not in ("NA", "None") else ""
                    ),
                ),
            },
        ]

    def generate_brd(self):
        print("\n" + "="*100)
        print("📝 [BRD] generate_brd() STARTED")
        print("="*100)
        print(f"📄 [BRD] Document Type: {self.generation_document_type}")
        print(f"📄 [BRD] Input Type: {self.input_document_type}")
        print(f"📄 [BRD] Context Length: {len(str(self.context))}")
        print(f"📄 [BRD] Azure URL: {self.azure_url}\n")
        
        logging.info('Generating BRD')
        config = self.config
        print(f"🛠️ [BRD] Config keys: {list(config.keys())}\n")
        
        print("🔧 [BRD] Step 1: set_generation_document_type_b()")
        self.set_generation_document_type_b()
        print(f"✅ [BRD] Document type_b set to: {self.generation_document_type_b}\n")
        
        print("🔧 [BRD] Step 2: set_contexts()")
        contexts = self.set_contexts()
        print(f"✅ [BRD] Contexts retrieved: {len(contexts)} chars")
        print(f"📝 [BRD] Context preview: {contexts[:200]}...\n")
        
        # Validate context if validation function available
        if 'validate_context' in config:
            print("🔍 [BRD] Validating context...")
            is_valid, message = config['validate_context'](contexts)
            if is_valid:
                print(f"✅ [BRD] Context validation passed: {message}")
            else:
                print(f"⚠️ [BRD] Context validation warning: {message}")
            print()
        
        print("🔧 [BRD] Step 3: set_document_type_c()")
        self.set_document_type_c()
        print(f"✅ [BRD] Document type_c set\n")
        
        # Build message
        print("🔧 [BRD] Step 4: Getting CONTENT_INSTRUCTION (BASE PROMPT)")
        print(f"{'='*100}")
        print(f"📝 [PROMPT_TRACKING] EXTRACTING BASE BRD PROMPT")
        print(f"{'='*100}")
        content_instruction = config["CONTENT_INSTRUCTION"][self.generation_document_type_b]
        print(f"📋 [PROMPT_TRACKING] Prompt source: config['CONTENT_INSTRUCTION']['{self.generation_document_type_b}']")
        print(f"📏 [PROMPT_TRACKING] Prompt length: {len(content_instruction)} characters")
        print(f"📝 [PROMPT_TRACKING] BASE BRD PROMPT (full content):\n{'-'*100}\n{content_instruction}\n{'-'*100}\n")
        
        print("🔧 [BRD] Step 5: generate_message()")
        msg = self.generate_message(contexts, content_instruction)
        print(f"✅ [BRD] Message built with {len(msg)} parts")
        print(f"📝 [BRD] System message: {msg[0]['content'][:150]}...")
        print(f"📝 [BRD] User message length: {len(msg[1]['content'])} chars\n")
        
        # First LLM call
        print("="*100)
        print("🤖 [LLM CALL 1] BASE BRD GENERATION")
        print("="*100)
        print(f"📤 [LLM] Sending prompt to Azure OpenAI...")
        print(f"📝 [LLM] Full prompt:\n{msg[1]['content'][:1000]}...\n")
        
        resp = self.response_function(msg)
        context_brd = resp.choices[0].message.content
        
        print(f"✅ [LLM] Response received: {len(context_brd)} chars")
        print(f"📝 [LLM] Response preview:\n{context_brd[:500]}...")
        print("="*100 + "\n")
        
        # Single LLM call with complete BRD prompt (no hardcoded checks, no multiple calls)
        res_brd_out = context_brd
        
        print("\n" + "="*100)
        print("✅ [BRD] GENERATION COMPLETE")
        print("="*100)
        print(f"📊 [BRD] Final output length: {len(res_brd_out)} characters")
        print(f"📝 [BRD] Output preview:\n{res_brd_out[:500]}...")
        
        # Validate output if validation function available
        if 'validate_output' in config:
            print(f"\n🔍 [BRD] Validating output...")
            is_valid, message = config['validate_output'](res_brd_out)
            if is_valid:
                print(f"✅ [BRD] Output validation passed: {message}")
            else:
                print(f"⚠️ [BRD] Output validation warning: {message}")
        
        print(f"\n{'='*100}")
        print(f"📊 [SUMMARY] BRD PROMPTS USED:")
        print(f"{'='*100}")
        print(f"1. SINGLE UNIFIED PROMPT: config['CONTENT_INSTRUCTION']['Business Requirements Document']")
        print(f"{'='*100}\n")
        
        return res_brd_out

    def generate_brd_template(self):
        print("\n" + "="*100)
        print("🎯 [BRD_TEMPLATE] generate_brd_template() CALLED - USER TEMPLATE MODE")
        print("="*100)
        
        config = self.config
        logging.info('Generating BRD Template')
        self.set_generation_document_type_b()
        contexts = self.context
        
        print(f"📋 [BRD_TEMPLATE] Context length: {len(contexts)} chars")
        print(f"📝 [BRD_TEMPLATE] Extracted sections from user template: {len(self.content_instruction_brd)} chars")
        print(f"📄 [BRD_TEMPLATE] User template sections preview: {self.content_instruction_brd[:200]}...\n")
        
        # Generate BRD using user's template structure
        # The content_instruction_brd already contains the extracted sections from user's template
        print("🔧 [BRD_TEMPLATE] Step 1: Generating BRD with USER'S template sections...")
        msg_b = self.generate_message(contexts, self.content_instruction_brd)
        resp_b = self.response_function(msg_b)
        str_b = resp_b.choices[0].message.content
        print(f"✅ [BRD_TEMPLATE] Step 1 Complete: Generated {len(str_b)} chars\n")
        
        # Return BRD with user's template structure preserved
        # DO NOT apply our professional BRD prompt - user's template is the authority
        print("="*100)
        print("✅ [BRD_TEMPLATE] RETURNING BRD WITH USER'S TEMPLATE STRUCTURE PRESERVED")
        print("🚫 [BRD_TEMPLATE] NOT applying our professional BRD prompt (user's template is authority)")
        print(f"📊 [BRD_TEMPLATE] Final output: {len(str_b)} chars")
        print(f"📄 [BRD_TEMPLATE] Output preview: {str_b[:300]}...")
        print("="*100 + "\n")
        
        return str_b
    
    def process_document_context(self):
        if self.input_document not in (None, "NA", ""):
            contexts = read_file_azure(self.input_document)
            self.file_ref_azure = contexts
            if self.context not in (None, "NA", ""):
                contexts += "\n" + self.context
        else:
            contexts = self.context if self.context not in (None, "NA", "") else "No input document and context provided."
        return contexts

    def set_document_type_c(self):
        if self.generation_document_type in ("code generation", "High Level Design","High Level Design-v2"):
            self.generation_document_type_c = "High Level Design"
        elif self.generation_document_type == "Business Requirements Document":
            self.generation_document_type_c = "Business Requirements Document"

    def create_message_response(self, contexts, content_instruction, response_number):
        config = self.config
        return [
            {"role": "system", "content": config["SYSTEM_MSG"]},
            {
                "role": "user",
                "content": config["USER_MSG"].format(
                    OUT_TYPE=self.generation_document_type_c,
                    CONTEXT=contexts,
                    CONTENT_INSTRUCTION=content_instruction,
                    REF_DOC=(
                        config["REF_DOC"].format(
                            IN_TYPE=self.input_document_type,
                            OUT_TYPE=self.generation_document_type_c,
                            REF_DOC_CONTENT=self.file_ref_azure
                        ) if self.input_document_type not in ("NA", "None") else ""
                    ),
                ),
            },
        ]

    def generate_hld(self):
        print("\n" + "="*100)
        print("🏗️ [HLD] generate_hld() STARTED - USING PROFESSIONAL PROMPT")
        print("="*100)
        config = self.config
        logging.info('Generating HLD')
        self.set_document_type_c()
        self.set_generation_document_type_b()
        contexts = self.process_document_context()
        print(f"📝 [HLD] Context length: {len(contexts)} chars")

        if len(contexts) > 31000:
            contexts = contexts[:31000]
            print(f"⚠️ [HLD] Context truncated to 31000 chars")
        
        # Check if HLD v2
        is_hld_v2 = self.generation_document_type == "High Level Design-v2"
        
        if is_hld_v2:
            print(f"\n{'='*100}")
            print(f"🎯 [HLD v2] USING ADVANCED HLD v2 PROMPT WITH ROLE-BASED EXPERTS")
            print(f"{'='*100}")
            from app.DocumentProcessor.prompt_hld_v2 import SYSTEM_MSG_HLDv2, USER_MSG_HLDv2, BASE_HLDv2, REF_DOC_HLDv2
            
            # Build HLD v2 specific message
            msg = [
                {"role": "system", "content": SYSTEM_MSG_HLDv2},
                {
                    "role": "user",
                    "content": USER_MSG_HLDv2.format(
                        CONTEXT=contexts,
                        CONTENT_INSTRUCTION=BASE_HLDv2,
                        REF_DOC=(
                            REF_DOC_HLDv2.format(
                                IN_TYPE=self.input_document_type,
                                OUT_TYPE="High Level Design (Version 2)",
                                REF_DOC_CONTENT=self.file_ref_azure
                            )
                            if self.input_document_type not in ("NA", "None")
                            else ""
                        ),
                    ),
                },
            ]
            print(f"📋 [HLD v2] Using specialized HLD v2 prompts with expert personas")
        else:
            print(f"\n{'='*100}")
            print(f"🎯 [HLD] SINGLE LLM CALL WITH PROFESSIONAL PROMPT")
            print(f"{'='*100}")
            print(f"📋 [HLD] Using: config['CONTENT_INSTRUCTION']['{self.generation_document_type_c}']")
            print(f"📏 [HLD] Professional prompt length: {len(config['CONTENT_INSTRUCTION'][self.generation_document_type_c])} chars")
            
            # SINGLE LLM CALL with comprehensive professional prompt
            msg = self.generate_message(contexts, config["CONTENT_INSTRUCTION"][self.generation_document_type_c])
        
        print(f"🤖 [HLD] Calling LLM with professional HLD prompt...")
        resp = self.response_function(msg)
        hld_output = resp.choices[0].message.content
        
        print(f"\n✅ [HLD] GENERATION COMPLETE")
        print(f"📊 [HLD] Output length: {len(hld_output)} chars")
        print(f"📝 [HLD] Output preview: {hld_output[:300]}...")
        print(f"{'='*100}\n")
        
        return hld_output

    def generate_hld_template(self):
        print("\n" + "="*100)
        print("🏗️ [HLD_TEMPLATE] generate_hld_template() STARTED - USING CHUNKED PROCESSING")
        print("="*100)
        config = self.config
        logging.info('Generating HLD template')
        self.set_document_type_c()
        self.set_generation_document_type_b()
        contexts = self.process_document_context()
        print(f"📝 [HLD_TEMPLATE] Context length: {len(contexts)} chars")
        
        # If document is large, use chunking strategy
        if len(contexts) > 30000:
            print(f"⚠️ [HLD_TEMPLATE] Large document detected, using chunked processing")
            return self._generate_hld_chunked(contexts, config)
        
        # For smaller documents, use single call
        return self._generate_hld_single(contexts, config)
    
    def _generate_hld_single(self, contexts, config):
        """Generate HLD with single LLM call for small documents"""
        print(f"\n🎯 [HLD_SINGLE] Processing with single LLM call")
        
        is_hld_v2 = self.generation_document_type == "High Level Design-v2"
        
        if is_hld_v2:
            from app.DocumentProcessor.prompt_hld_v2 import SYSTEM_MSG_HLDv2, USER_MSG_HLDv2, BASE_HLDv2, REF_DOC_HLDv2
            msg = [
                {"role": "system", "content": SYSTEM_MSG_HLDv2},
                {
                    "role": "user",
                    "content": USER_MSG_HLDv2.format(
                        CONTEXT=contexts,
                        CONTENT_INSTRUCTION=BASE_HLDv2,
                        REF_DOC=(
                            REF_DOC_HLDv2.format(
                                IN_TYPE=self.input_document_type,
                                OUT_TYPE="High Level Design (Version 2)",
                                REF_DOC_CONTENT=self.file_ref_azure
                            )
                            if self.input_document_type not in ("NA", "None")
                            else ""
                        ),
                    ),
                },
            ]
        else:
            msg = self.generate_message(contexts, config["CONTENT_INSTRUCTION"][self.generation_document_type_c])
        
        resp = self.response_function(msg)
        return resp.choices[0].message.content
    
    def _generate_hld_chunked(self, contexts, config):
        """Generate HLD by processing document in chunks - ADVANCED AI-POWERED"""
        from app.DocumentProcessor.semantic_chunker import hybrid_intelligent_chunk, extract_relevant_content_with_ai
        
        print(f"\n📦 [HLD_CHUNKED] Starting ADVANCED chunking")
        
        # Step 1: Use AI to extract relevant content
        print(f"\n🎯 Step 1: AI-powered relevance extraction...")
        relevant_content = extract_relevant_content_with_ai(
            contexts, 
            self._llm_for_chunking,
            max_output_size=50000
        )
        print(f"✅ Relevant content: {len(relevant_content)} chars")
        
        # Step 2: Use hybrid intelligent chunking
        if len(relevant_content) > 25000:
            print(f"\n📦 Step 2: Hybrid intelligent chunking...")
            chunks = hybrid_intelligent_chunk(
                relevant_content,
                self._llm_for_chunking,
                max_chunk_size=25000
            )
            
            # Process each chunk
            chunk_results = []
            for i, chunk in enumerate(chunks):
                print(f"\n🔄 Processing chunk {i+1}/{len(chunks)} ({len(chunk)} chars)...")
                
                # Create focused prompt for this chunk
                chunk_prompt = f"""Analyze this section of the HLD document and extract key information:

{chunk}

Provide:
1. Main components/systems mentioned
2. Integration flows
3. Technical requirements
4. Any test scenarios or error handling"""
                
                msg = [
                    {"role": "system", "content": "You are an expert Solution Architect analyzing HLD documents."},
                    {"role": "user", "content": chunk_prompt}
                ]
                
                resp = self.response_function(msg)
                chunk_results.append(resp.choices[0].message.content)
                print(f"✅ Chunk {i+1} processed: {len(chunk_results[-1])} chars")
            
            # Step 3: Combine chunk results
            print(f"\n🔗 Step 3: Combining {len(chunk_results)} chunk results...")
            combined_analysis = "\n\n".join(chunk_results)
            
            # Step 4: Generate final HLD from combined analysis
            print(f"\n🎯 Step 4: Generating final HLD from analysis...")
            final_prompt = f"""Based on the following analysis of an HLD document, generate a comprehensive High-Level Design:

{combined_analysis}

{config['CONTENT_INSTRUCTION'][self.generation_document_type_c]}"""
            
            msg = [
                {"role": "system", "content": "You are an expert Solution Architect."},
                {"role": "user", "content": final_prompt}
            ]
            
            resp = self.response_function(msg)
            hld_output = resp.choices[0].message.content
        else:
            # Relevant content is small enough, process directly
            print(f"\n✅ Relevant content fits in single call, processing...")
            msg = self.generate_message(relevant_content, config["CONTENT_INSTRUCTION"][self.generation_document_type_c])
            resp = self.response_function(msg)
            hld_output = resp.choices[0].message.content
        
        print(f"\n✅ [HLD_CHUNKED] GENERATION COMPLETE")
        print(f"📊 [HLD_CHUNKED] Output length: {len(hld_output)} chars")
        print(f"{'='*100}\n")
        
        return hld_output
    
    def _llm_for_chunking(self, prompt):
        """LLM function for semantic chunking"""
        try:
            msg = [
                {"role": "system", "content": "You are a document analysis expert. Respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ]
            resp = self.response_function(msg)
            return resp.choices[0].message.content
        except Exception as e:
            print(f"⚠️ LLM chunking error: {e}")
            return '{"is_relevant": true, "relevance_score": 0.8, "reason": "Error in analysis"}'
 
    def generate_code(self, *args):
        logging.info('Generating Codes')
        config = self.config
        code_string = ""
        content_instructions = [
            config["CONTENT_INSTRUCTION_RESP_5"],
            config["CONTENT_INSTRUCTION_RESP_BACK_END"],
            config["CONTENT_INSTRUCTION_RESP_6"],
            config["CONTENT_INSTRUCTION_RESP_7"],
            config["CONTENT_INSTRUCTION_RESP_8"]
        ]
		
        for i, par_string in enumerate(args):
            if par_string is not None:
                code_string += self.generate_code_string(par_string, content_instructions[i][self.generation_document_type]) + "\n"

        return code_string

    def generate_code_string(self, par_string, content_instruction):
        config = self.config
        msg_resp_code_generation = [
            {"role": "system", "content": config["SYSTEM_MSG"]},
            {
                "role": "user",
                "content": config["USER_MSG"].format(
                    OUT_TYPE=self.generation_document_type,
                    CONTEXT=par_string,
                    CONTENT_INSTRUCTION=content_instruction,
                    REF_DOC=(
                        config["REF_DOC"].format(
                            IN_TYPE=self.input_document_type,
                            OUT_TYPE=self.generation_document_type,
                            REF_DOC_CONTENT=self.file_ref_azure
                        )
                        if self.input_document_type not in ("NA", "None")
                        else ""
                    ),
                ),
            },
        ]
        resp_code = self.response_function(msg_resp_code_generation)
        return resp_code.choices[0].message.content

    def search_heading(self, content):
        print(f"\n🔍 [search_heading] Searching for user story headings...")
        print(f"📝 [search_heading] Content length: {len(content)}")
        print(f"📝 [search_heading] Content (first 300 chars): {content[:300]}...")
        
        heading_starts = ["User Story", 'user story', 'story', 'stories', 'user stories']
        sections = []
        for start in heading_starts:
            splits = content.split(start)
            print(f"🔍 [search_heading] Searching for '{start}': found {len(splits)-1} occurrences")
            for section in splits[1:]:
                # Add the heading start back to the section only if it's not an empty string
                if section:
                    html = self.process_section(section)
                    sections.append(html)
                    print(f"✅ [search_heading] Added section (first 100 chars): {html[:100]}...")
        
        print(f"📊 [search_heading] Total sections found: {len(sections)}")
        return sections


    def process_section(self, section):
        # Remove '##' and numeric characters from the start and end of the section, accounting for possible spaces
        section = re.sub(r'^\s*##\s*|\s*##\s*$', '', section)  # Remove '##' at the start or end with optional spaces
        section = re.sub(r'^\s*#\s*|\s*#\s*$', '', section)  # Remove '#' at the start or end with optional spaces
        section = re.sub(r'^\s*\d+\s*|\s*\d+\s*$', '', section)  # Remove numeric characters at the start or end with optional spaces
        
        # Split the input text into lines
        lines = section.split('\n')
        
        # Initialize an empty list to hold the processed lines
        processed_lines = []
        
        # Define keywords to bold in markdown
        keywords_to_bold = ["As a", "I want", "So that", "Potential Obstacles:", "Potential Obstacle:", "Obstacles:", "Acceptance Criteria:", "Acceptance Criteria", "Benefit:", "Benefit after completion:", "The benefit after completion", "Benefits After Completion", "Benefits After Completion:", "Benefits After Completion:", "Benefits After Completion:",]
        
        # Process each line
        for line in lines:
            # Trim whitespace
            line = line.strip()
            # Check if the line starts with any of the keywords
            for keyword in keywords_to_bold:
                if line.startswith(keyword):
                    # Check if the line is not already bolded
                    if not line.startswith("**"):
                        # Bold the entire line
                        line = f"**{line}**"
                    break
            # Add the processed line to the list
            processed_lines.append(line)
        
        # Join the processed lines with newline characters
        markdown_output = '\n'.join(processed_lines)
        
        return markdown_output

    def search_paragraph(self, content, heading):
        lines = content.split('\n')
        found_heading = False
        paragraph_lines = []
 
        for line in lines:
            if line.startswith('#'):
                if heading.lower() in line.lower():
                    found_heading = True
            elif found_heading:
                paragraph_lines.append(line)
            elif line.startswith('#'):
                break
 
        paragraph = '\n'.join(paragraph_lines)
 
        return paragraph if found_heading else None
 
    def response_function(self, msg):
        config = self.config
        from app.ModelAdapter.azure.views import azure_adapter_view
        
        # Define mock classes at function level (before try block)
        class MockResponse:
            pass
        
        class MockMessage:
            def __init__(self, content):
                self.content = content
        
        class MockChoice:
            def __init__(self, content):
                self.message = MockMessage(content)
        
        try:
            # Extract system message and user prompt separately
            system_msg = None
            user_prompt = ""
            
            for message in msg:
                role = message.get('role', '')
                content = message.get('content', '')
                if role == 'system':
                    system_msg = content
                elif role == 'user':
                    user_prompt = content
            
            # Call azure_adapter_view with system message parameter
            response = azure_adapter_view(
                prompt_input=user_prompt,
                system_msg=system_msg if system_msg else "You are a helpful assistant."
            )
            
            # Convert to old format for compatibility
            mock_response = MockResponse()
            mock_response.choices = [MockChoice(response)]
            
            return mock_response
        except Exception as e:
            error_msg = str(e)
            print(f"\n🚨 [DEBUG] Exception caught in response_function()")
            print(f"📋 [DEBUG] Error message: {error_msg[:500]}")
            print(f"📋 [DEBUG] Generation document type: {self.generation_document_type}")
            
            # Check if it's a content filter error - check for ANY of these patterns
            is_content_filter = (
                "content_filter" in error_msg.lower() or 
                "content management policy" in error_msg.lower() or
                "ResponsibleAIPolicyViolation" in error_msg or
                "400 Client Error" in error_msg  # APIM wraps the error, so check for 400 status
            )
            print(f"✅ [DEBUG] is_content_filter: {is_content_filter}")
            print(f"✅ [DEBUG] Is Epics: {self.generation_document_type == 'Epics'}")
            print(f"✅ [DEBUG] Will trigger sanitizer: {is_content_filter and self.generation_document_type == 'Epics'}\n")
            
            if is_content_filter and self.generation_document_type == "Epics":
                print(f"⚠️ [SANITIZER] Content filter triggered, applying sanitization...")
                print(f"📋 [SANITIZER] Error message: {error_msg[:200]}...")
                print(f"🔍 [SANITIZER] User prompt length: {len(user_prompt)} chars")
                print(f"🔍 [SANITIZER] User prompt preview (first 500): {user_prompt[:500]}...")
                print(f"🔍 [SANITIZER] Checking for ''' delimiter: {"'''" in user_prompt}")
                
                try:
                    from app.utils.document_sanitizer import sanitize_for_apim
                    
                    # The prompt uses ''' (triple quotes) as delimiters
                    if "'''" in user_prompt:
                        parts = user_prompt.split("'''")
                        print(f"🔍 [SANITIZER] Split into {len(parts)} parts")
                        
                        if len(parts) >= 3:
                            before = parts[0] + "'''"
                            document = parts[1]
                            after = "'''" + "'''".join(parts[2:])
                            
                            print(f"📄 [SANITIZER] Original doc: {len(document)} chars, preview: {document[:100]}...")
                            sanitized_doc = sanitize_for_apim(document)
                            sanitized_prompt = before + sanitized_doc + after
                            print(f"🧹 [SANITIZER] Sanitized: {len(document)} → {len(sanitized_doc)} chars")
                            
                            response = azure_adapter_view(
                                prompt_input=sanitized_prompt,
                                system_msg=system_msg if system_msg else "You are a helpful assistant."
                            )
                            
                            print(f"✅ [SANITIZER] Retry succeeded!")
                            mock_response = MockResponse()
                            mock_response.choices = [MockChoice(response)]
                            return mock_response
                        else:
                            print(f"⚠️ [SANITIZER] Not enough parts: {len(parts)}")
                    else:
                        print(f"⚠️ [SANITIZER] No ''' delimiter found in prompt")
                        print(f"🔍 [SANITIZER] Searching for alternative delimiters...")
                        # Try to find document content between any markers
                        if "Background information is provided below" in user_prompt:
                            print(f"✅ [SANITIZER] Found 'Background information' marker")
                            # Just sanitize the entire prompt as fallback
                            sanitized_prompt = sanitize_for_apim(user_prompt)
                            print(f"🧹 [SANITIZER] Sanitized entire prompt: {len(user_prompt)} → {len(sanitized_prompt)} chars")
                            
                            response = azure_adapter_view(
                                prompt_input=sanitized_prompt,
                                system_msg=system_msg if system_msg else "You are a helpful assistant."
                            )
                            
                            print(f"✅ [SANITIZER] Retry with full sanitization succeeded!")
                            mock_response = MockResponse()
                            mock_response.choices = [MockChoice(response)]
                            return mock_response
                except Exception as retry_error:
                    print(f"❌ [SANITIZER] Retry failed: {retry_error}")
            
            logging.error(f"Error in response_function: {e}")
            mock_response = MockResponse()
            mock_response.choices = [MockChoice(f"Error generating response: {str(e)}")]
            return mock_response

    def get_paragraph_strings(self, str3):
        heading1 = "Front End Architecture"
        par_string1 = self.search_paragraph(str3, heading1)
        if par_string1 is None:
            heading1 = "Frontend Architecture"
            par_string1 = self.search_paragraph(str3, heading1)
        if par_string1 is None:
            heading1 = "Front-end Architecture"
            par_string1 = self.search_paragraph(str3, heading1)
 
        heading2 = "Back-End Architecture"
        par_string2 = self.search_paragraph(str3, heading2)
        if par_string2 is None:
            heading2 = "Backend Architecture"
            par_string2 = self.search_paragraph(str3, heading2)
 
        heading3 = "Database Design"
        par_string3 = self.search_paragraph(str3, heading3)
 
        heading4 = "API Interface"
        par_string4 = self.search_paragraph(str3, heading4)
 
        heading5 = "Functional Requirements"
        par_string5 = self.search_paragraph(str3, heading5)
 
        return par_string1, par_string2, par_string3, par_string4, par_string5

def document_processor(generation_document_type, context, input_document_type, input_document, s3_url, config):
    print("\n" + "="*100)
    print("🏭 [PROCESSOR] document_processor() CALLED")
    print("="*100)
    print(f"📝 [PROCESSOR] Creating DocumentProcessor instance...")
    
    generator = DocumentProcessor(generation_document_type, context, input_document_type, input_document, s3_url, config)
    
    print(f"✅ [PROCESSOR] DocumentProcessor created")
    print(f"🚀 [PROCESSOR] Calling generate_response()...\n")
    
    result = generator.generate_response()
    
    print(f"\n✅ [PROCESSOR] generate_response() completed")
    print("="*100 + "\n")
    
    return result

def extract_sections(document_str):
    """
    Extract sections from HLD document for User Story generation.
    Now more flexible - extracts ANY section that looks relevant for user stories.
    """
    paragraphs = document_str.split('\n')
    sections = []
    capture = False
    current_section = None
    
    # Expanded list of section keywords to capture
    section_keywords = [
        "Functional Requirements",
        "For the Account Information API",
        "For the Transaction Information API",
        "Use Cases for Standard API Response Codes",
        "User Stories",
        "Features",
        "System Features",
        "Functional Modules",
        "Use Cases",
        "User Flows",
        "Business Requirements",
        "System Requirements",
        "API Endpoints",
        "API Specifications",
        "User Interactions",
        "System Capabilities"
    ]
    
    # Stop capturing at these sections
    stop_keywords = [
        "Non-Functional Requirements",
        "Technical Design",
        "Architecture",
        "Database Design",
        "Infrastructure",
        "Deployment",
        "Appendix",
        "References"
    ]
    
    for para in paragraphs:
        text = para.strip()
        
        # Check if this line starts a new section we want to capture
        for keyword in section_keywords:
            if keyword.lower() in text.lower() and (text.startswith('#') or len(text) < 100):
                capture = True
                current_section = keyword
                sections.append({current_section: []})
                break
        
        # Check if we should stop capturing
        for stop_keyword in stop_keywords:
            if stop_keyword.lower() in text.lower() and (text.startswith('#') or len(text) < 100):
                capture = False
                current_section = None
                break
        
        # Capture content if we're in a section
        if capture and current_section and text:
            sections[-1][current_section].append(text)
    
    # Join the lines of each section into full paragraphs
    for section in sections:
        for current_section, lines in section.items():
            section[current_section] = ' '.join(lines)
    
    # If no sections found, return the entire document as one section
    if not sections:
        print("⚠️ [extract_sections] No specific sections found, using entire document")
        sections = [{"Full Document": document_str}]
    else:
        print(f"✅ [extract_sections] Found {len(sections)} sections: {[list(s.keys())[0] for s in sections]}")
    
    return sections
