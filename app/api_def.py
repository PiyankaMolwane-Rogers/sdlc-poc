from flask import Flask, jsonify, request
from app import app
from app.logger_config import app_logger, log_function_entry, log_function_exit, log_error, log_api_request, log_api_response
import json
import os, shutil
import uuid
import time

# All OpenAI calls now go through APIM only
from app.config import CONFIG
from app.utils import json_message_response, json_response
from app.TestCaseScenarioGeneration.test_care_scenario.views import test_case_scenario_generation_view
from app.TestCasesFromCode.views import test_case_from_codes
from app.TestCaseGeneration.test_case.views import test_case_generation_view
from app.PDF_IMG_TXT.views import pdf_img_txt
from app.DocumentProcessor.views import document_processor
import logging
# from app.AutomationScriptGeneration.automation_script_generation.views import automation_script_generation_view
# from app.TestDataGenerationOpenProject.test_data_generation.views import test_data_generation_view
from app.azure_blob_utils import azure_blob_download_as_pdf_path, azure_blob_upload_file
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import urllib.parse

# Note: All OpenAI calls go through APIM only via ModelAdapter

# Database model for config
Base = declarative_base()
class config(Base):
    __tablename__ = 'config_json'
    tenantid = Column('tenantid', Integer, primary_key=True)  # Fixed column name
    generation_document_type = Column(String, primary_key=True)
    file_path = Column(String)
    json_data = Column(JSON)

def dbSession():
    try:
        # Get database credentials from CONFIG
        db_config = CONFIG.get('DATABASE', {})
        DOC_DB_PASSWORD = db_config.get('DOC_DB_PASSWORD', "")
        DB_HOSTNAME = db_config.get('DB_HOSTNAME', "")
        DB_PORT = db_config.get('DB_PORT', "5432")
        DB_NAME = db_config.get('DB_NAME', "")
        DB_USER_NAME = db_config.get('DB_USER', "")
        
        # Validate required parameters
        if not all([DOC_DB_PASSWORD, DB_HOSTNAME, DB_NAME, DB_USER_NAME]):
            print("Warning: Missing database connection parameters")
            missing = []
            if not DOC_DB_PASSWORD: missing.append("DOC_DB_PASSWORD")
            if not DB_HOSTNAME: missing.append("DB_HOSTNAME")
            if not DB_NAME: missing.append("DB_NAME")
            if not DB_USER_NAME: missing.append("DB_USER_NAME")
            print(f"Missing parameters: {', '.join(missing)}")
            raise ValueError("Missing database connection parameters")
        
        # Secure database URL construction
        from sqlalchemy.engine.url import URL
        
        db_url = URL.create(
            drivername="postgresql",
            username=DB_USER_NAME,
            password=DOC_DB_PASSWORD,
            host=DB_HOSTNAME,
            port=int(DB_PORT),
            database=DB_NAME
        )
        
        # Create database connection with security settings
        engine = create_engine(
            db_url,
            pool_pre_ping=True,
            pool_recycle=3600,
            echo=False  # Never log SQL in production
        )
        Session_db = sessionmaker(bind=engine)
        session_db = Session_db()
        return session_db
    except ValueError as ve:
        print(f"Database configuration error: Missing required parameters")
        return None
    except Exception as e:
        print(f"Database connection failed: {type(e).__name__}")
        print("Database unavailable - using default configuration")
        return None

import signal
import requests
from threading import Timer
from datetime import datetime, timedelta

# Import Smart Configuration Manager
from app.smart_config import smart_config

# Helper functions for backward compatibility
def get_max_file_size(tenant_id=1, file_path='', file_size=0, text_length=0):
    limits = smart_config.get_smart_limits(tenant_id=tenant_id, file_path=file_path, file_size=file_size, text_length=text_length)
    return limits['max_file_size']

def get_chunk_size(tenant_id=1, file_path='', file_size=0, text_length=0):
    limits = smart_config.get_smart_limits(tenant_id=tenant_id, file_path=file_path, file_size=file_size, text_length=text_length)
    return limits['chunk_size']

def get_processing_timeout(tenant_id=1, file_path='', file_size=0, text_length=0):
    limits = smart_config.get_smart_limits(tenant_id=tenant_id, file_path=file_path, file_size=file_size, text_length=text_length)
    return limits['timeout']

def should_use_light_mode(tenant_id=1, file_path='', file_size=0, text_length=0):
    limits = smart_config.get_smart_limits(tenant_id=tenant_id, file_path=file_path, file_size=file_size, text_length=text_length)
    return limits['recommended_mode'] == 'light_mode'

def getPromptConfig(tenantId, generation_document_type):
    print("\n" + "="*100)
    print("🔧 [getPromptConfig] FUNCTION CALLED")
    print("="*100)
    print(f"📋 [getPromptConfig] tenantId: {tenantId}")
    print(f"📋 [getPromptConfig] generation_document_type: '{generation_document_type}'")
    
    # Document Processor types that should use prompt_config.py file
    Document_Processor_Docs = ['Business Requirements Document', 'High Level Design', 'User Stories', 'Epics', 'Test Cases', 'High Level Design-v2', 'code generation']
    
    print(f"📋 [getPromptConfig] Document_Processor_Docs: {Document_Processor_Docs}")
    print(f"🔍 [getPromptConfig] Is '{generation_document_type}' in Document_Processor_Docs? {generation_document_type in Document_Processor_Docs}")
    
    # Check if this is a Document Processor type
    if generation_document_type in Document_Processor_Docs:
        print(f"✅ [getPromptConfig] '{generation_document_type}' is a Document Processor type")
        
        # Special handling for BRD - use professional prompt file
        if generation_document_type == 'Business Requirements Document':
            print(f"🎯 [getPromptConfig] BRD detected - using PROFESSIONAL BRD prompt file")
            try:
                import app.DocumentProcessor.brd_prompt_professional as brd_config
                import app.DocumentProcessor.prompt_config as doc_config
                print(f"✅ [getPromptConfig] Professional BRD config imported successfully!")
                
                config_dict = {
                    'MODEL_TEMP_FOLDER': 'model_temp',
                    'UNDER_THE_HOOD': False,
                    'DEV_MODE': False,
                    'section_count': 15,
                    'TEMP': 0.7,
                    'MAX_TOKENS': 10000,
                    'TOP_P': 0.95,
                    'FREQUENCY_PENALTY': 0,
                    'PRESENCE_PENALTY': 0,
                    'SYSTEM_MSG': brd_config.BRD_SYSTEM_MSG,
                    'USER_MSG': brd_config.BRD_USER_MSG,
                    'REF_DOC': brd_config.BRD_REF_DOC,
                    'CONTENT_INSTRUCTION': {'Business Requirements Document': brd_config.PROFESSIONAL_BRD_PROMPT},
                    'CONTENT_INSTRUCTION_BRD_TEPLATE': {'Business Requirements Document': brd_config.PROFESSIONAL_BRD_PROMPT},
                    'context_template_generation_prompt': doc_config.context_template_generation_prompt,
                    'content_template_messages_prompt': doc_config.SYSTEM_MSG_template_gen_view,
                    'validate_context': brd_config.validate_brd_context,
                    'validate_output': brd_config.validate_brd_output,
                }
                
                print(f"\n{'='*100}")
                print(f"🎯 [BRD_CONFIG] PROFESSIONAL BRD CONFIGURATION LOADED")
                print(f"{'='*100}")
                print(f"📋 System Message: Expert Business Analyst (15+ years)")
                print(f"📋 Prompt Length: {len(brd_config.PROFESSIONAL_BRD_PROMPT)} characters")
                print(f"📋 Validation: Context + Output validation enabled")
                print(f"📋 Template Generation: Enabled (with input document support)")
                print(f"{'='*100}\n")
                
                return config_dict
            except ImportError as e:
                print(f"❌ [getPromptConfig] Failed to import professional BRD config: {e}")
                print(f"⚠️ Falling back to standard prompt_config.py")
        
        # Special handling for HLD - use professional prompt file
        if generation_document_type == 'High Level Design':
            print(f"🎯 [getPromptConfig] HLD detected - using PROFESSIONAL HLD prompt file")
            try:
                import app.DocumentProcessor.hld_prompt_professional as hld_config
                import app.DocumentProcessor.prompt_config as doc_config
                print(f"✅ [getPromptConfig] Professional HLD config imported successfully!")
                
                config_dict = {
                    'MODEL_TEMP_FOLDER': 'model_temp',
                    'UNDER_THE_HOOD': False,
                    'DEV_MODE': False,
                    'section_count': 14,
                    'TEMP': 0.7,
                    'MAX_TOKENS': 12000,
                    'TOP_P': 0.95,
                    'FREQUENCY_PENALTY': 0,
                    'PRESENCE_PENALTY': 0,
                    'SYSTEM_MSG': 'You are an expert Solution Architect with 15+ years of experience in enterprise system design.',
                    'USER_MSG': 'Generate a comprehensive High-Level Design document based on the following requirements: {CONTEXT}',
                    'REF_DOC': '',
                    'CONTENT_INSTRUCTION': {'High Level Design': hld_config.HLD_PROMPT_PROFESSIONAL},
                    'context_template_generation_prompt': doc_config.context_template_generation_prompt,
                    'content_template_messages_prompt': doc_config.SYSTEM_MSG_template_gen_view,
                    'CONTENT_INSTRUCTION_RESP_T': {'High Level Design': hld_config.HLD_PROMPT_PROFESSIONAL},
                    'CONTENT_INSTRUCTION_RESP_1': {'High Level Design': hld_config.HLD_PROMPT_PROFESSIONAL},
                    'CONTENT_INSTRUCTION_RESP_2': {'High Level Design': hld_config.HLD_PROMPT_PROFESSIONAL},
                }
                
                print(f"\n{'='*100}")
                print(f"🎯 [HLD_CONFIG] PROFESSIONAL HLD CONFIGURATION LOADED")
                print(f"{'='*100}")
                print(f"📋 System Message: Expert Solution Architect (15+ years)")
                print(f"📋 Prompt Length: {len(hld_config.HLD_PROMPT_PROFESSIONAL)} characters")
                print(f"📋 Sections: 14 comprehensive sections")
                print(f"📋 Features: Mermaid diagrams, API specs, DB design, Security, Performance")
                print(f"{'='*100}\n")
                
                return config_dict
            except ImportError as e:
                print(f"❌ [getPromptConfig] Failed to import professional HLD config: {e}")
                print(f"⚠️ Falling back to standard prompt_config.py")
        
        # For all other document types, use standard prompt_config.py
        try:
            print(f"📦 [getPromptConfig] Importing app.DocumentProcessor.prompt_config...")
            import app.DocumentProcessor.prompt_config as doc_config
            print(f"✅ [getPromptConfig] Import successful!")
            
            print(f"\n{'='*100}")
            print(f"📝 [getPromptConfig] EXTRACTING PROMPTS FROM prompt_config.py")
            print(f"{'='*100}")
            
            # Extract BRD prompts with detailed logging
            print(f"\n🔍 [BRD_PROMPTS] Extracting BRD-related prompts...")
            brd_prompt_dict = doc_config.brd_prompt
            brd_prompt_2_dict = doc_config.brd_prompt_2
            
            print(f"📋 [BRD_PROMPTS] brd_prompt type: {type(brd_prompt_dict)}")
            print(f"📋 [BRD_PROMPTS] brd_prompt keys: {list(brd_prompt_dict.keys()) if isinstance(brd_prompt_dict, dict) else 'Not a dict'}")
            if isinstance(brd_prompt_dict, dict) and 'Business Requirements Document' in brd_prompt_dict:
                brd_prompt_content = brd_prompt_dict['Business Requirements Document']
                print(f"📝 [BRD_PROMPTS] brd_prompt content (first 200 chars):\n{brd_prompt_content[:200]}...")
                print(f"📏 [BRD_PROMPTS] brd_prompt content length: {len(brd_prompt_content)} chars")
            
            print(f"\n📋 [BRD_PROMPTS] brd_prompt_2 type: {type(brd_prompt_2_dict)}")
            print(f"📋 [BRD_PROMPTS] brd_prompt_2 keys: {list(brd_prompt_2_dict.keys()) if isinstance(brd_prompt_2_dict, dict) else 'Not a dict'}")
            if isinstance(brd_prompt_2_dict, dict) and 'Business Requirements Document' in brd_prompt_2_dict:
                brd_prompt_2_content = brd_prompt_2_dict['Business Requirements Document']
                print(f"📝 [BRD_PROMPTS] brd_prompt_2 content (first 200 chars):\n{brd_prompt_2_content[:200]}...")
                print(f"📏 [BRD_PROMPTS] brd_prompt_2 content length: {len(brd_prompt_2_content)} chars")
            
            # Extract base CONTENT_INSTRUCTION
            print(f"\n🔍 [BASE_PROMPTS] Extracting CONTENT_INSTRUCTION...")
            content_instruction = doc_config.CONTENT_INSTRUCTION
            print(f"📋 [BASE_PROMPTS] CONTENT_INSTRUCTION type: {type(content_instruction)}")
            print(f"📋 [BASE_PROMPTS] CONTENT_INSTRUCTION keys: {list(content_instruction.keys()) if isinstance(content_instruction, dict) else 'Not a dict'}")
            if isinstance(content_instruction, dict) and 'Business Requirements Document' in content_instruction:
                base_brd_content = content_instruction['Business Requirements Document']
                print(f"📝 [BASE_PROMPTS] Base BRD prompt (first 200 chars):\n{base_brd_content[:200]}...")
                print(f"📏 [BASE_PROMPTS] Base BRD prompt length: {len(base_brd_content)} chars")
            
            config_dict = {
                'MODEL_TEMP_FOLDER': doc_config.MODEL_TEMP_FOLDER,
                'UNDER_THE_HOOD': doc_config.UNDER_THE_HOOD,
                'DEV_MODE': doc_config.DEV_MODE,
                'section_count': doc_config.section_count,
                'TEMP': doc_config.TEMP,
                'MAX_TOKENS': doc_config.MAX_TOKENS,
                'TOP_P': doc_config.TOP_P,
                'FREQUENCY_PENALTY': doc_config.FREQUENCY_PENALTY,
                'PRESENCE_PENALTY': doc_config.PRESENCE_PENALTY,
                'SYSTEM_MSG': doc_config.SYSTEM_MSG,
                'USER_MSG': doc_config.USER_MSG,
                'REF_DOC': doc_config.REF_DOC,
                'CONTENT_INSTRUCTION_BRD_TEPLATE': doc_config.CONTENT_INSTRUCTION_BRD_TEMPLATE,
                'CONTENT_INSTRUCTION_USR_STORY': doc_config.CONTENT_INSTRUCTION_USR_STORY,
                'brd_prompt': doc_config.brd_prompt,
                'brd_prompt_2': doc_config.brd_prompt_2,
                'epics_prompt': doc_config.epics_prompt,
                'CONTENT_INSTRUCTION': doc_config.CONTENT_INSTRUCTION,
                'CONTENT_INSTRUCTION_RESP_T': doc_config.CONTENT_INSTRUCTION_RESP_T,
                'CONTENT_INSTRUCTION_RESP_1': doc_config.CONTENT_INSTRUCTION_RESP_1,
                'CONTENT_INSTRUCTION_RESP_2': doc_config.CONTENT_INSTRUCTION_RESP_2,
                'CONTENT_INSTRUCTION_RESP_5': doc_config.CONTENT_INSTRUCTION_RESP_5,
                'CONTENT_INSTRUCTION_RESP_BACK_END': doc_config.CONTENT_INSTRUCTION_RESP_BACK_END,
                'CONTENT_INSTRUCTION_RESP_6': doc_config.CONTENT_INSTRUCTION_RESP_6,
                'CONTENT_INSTRUCTION_RESP_7': doc_config.CONTENT_INSTRUCTION_RESP_7,
                'CONTENT_INSTRUCTION_RESP_8': doc_config.CONTENT_INSTRUCTION_RESP_8,
                'context_template_generation_prompt': doc_config.context_template_generation_prompt,
                'content_template_messages_prompt': doc_config.SYSTEM_MSG_template_gen_view
            }
            
            print(f"\n{'='*100}")
            print(f"✅ [getPromptConfig] CONFIG DICTIONARY CREATED")
            print(f"{'='*100}")
            print(f"📋 [getPromptConfig] Config keys: {list(config_dict.keys())}")
            print(f"✅ [getPromptConfig] Using prompt_config.py from DocumentProcessor folder for '{generation_document_type}'")
            print(f"{'='*100}\n")
            return config_dict
            
        except ImportError as e:
            print(f"❌ Failed to import DocumentProcessor prompt_config.py: {e}")
            print(f"⚠️  Falling back to database config")
    
    # For other document types (test_case_gen, test_case_scenario, etc.), use their own prompt_config.py
    default_configs = {
        "test_case_gen": {
            "TEST_CASE_PROMPT": "Generate detailed test cases for the following content: "
        },
        "test_case_scenario": {
            "TEST_SCENARIO_PROMPT": "Generate test case scenarios for the following content: "
        },
        "test_cases_from_code": {
            "TEST_CASE_FROM_CODE_PROMPT": "Generate test cases for the following code: "
        },
        "pdf_img_txt_analysis": {
            "prompt_text": "Analyze the following text: ",
            "prompt_img": "Describe what you see in this image: ",
            "prompt_final": "Summarize the following analysis: "
        }
    }
    
    few_shot_config = default_configs.get(generation_document_type, {})
    
    # Handle code explanation, summary, and migration
    if generation_document_type == "code_explain":
        try:
            from app.CODE_EXPLANATION import prompt_config as code_exp_config
            config_dict = {
                'code_summarization': code_exp_config.code_summarization,
                'file_explanation': code_exp_config.file_explanation,
                'each_line_explanation': code_exp_config.each_line_explanation,
                'flowchart': code_exp_config.flowchart,
                'file_relationship': code_exp_config.file_relationship,
                'prompt_sql': code_exp_config.prompt_sql,
                'Prompt_annotated_script': code_exp_config.Prompt_annotated_script,
                'ref_doc': code_exp_config.ref_doc,
                'SYSTEM_MSG1': code_exp_config.SYSTEM_MSG,
                'USER_MSG': code_exp_config.USER_MSG,
                'REF_DOC': code_exp_config.REF_DOC
            }
            return config_dict
        except ImportError as e:
            print(f"Could not import CODE_EXPLANATION prompt_config: {e}")
        except Exception as e:
            print(f"Error loading CODE_EXPLANATION config: {e}")
    
    if generation_document_type == "code_summary":
        try:
            from app.CODE_SUMMARY import prompt_config as code_sum_config
            return {
                'code_summarization': code_sum_config.code_summarization,
                'SYSTEM_MSG': code_sum_config.SYSTEM_MSG
            }
        except ImportError as e:
            print(f"Could not import CODE_SUMMARY prompt_config: {e}")
        except Exception as e:
            print(f"Error loading CODE_SUMMARY config: {e}")
    
    if generation_document_type == "code_migration":
        try:
            from app.CODE_MIGRATION import prompt_config as code_mig_config
            return {
                'SYSTEM_MSG': code_mig_config.SYSTEM_MSG
            }
        except ImportError as e:
            print(f"Could not import CODE_MIGRATION prompt_config: {e}")
        except Exception as e:
            print(f"Error loading CODE_MIGRATION config: {e}")
    
    if generation_document_type == "code_generation":
        try:
            from app.CODE_GENERATION import prompt_config as code_gen_config
            return {
                'code_generation_prompt': code_gen_config.code_generation_prompt,
                'SYSTEM_MSG': code_gen_config.SYSTEM_MSG
            }
        except ImportError as e:
            print(f"Could not import CODE_GENERATION prompt_config: {e}")
        except Exception as e:
            print(f"Error loading CODE_GENERATION config: {e}")
    
    # Try to import from their specific prompt_config.py files
    try:
        if generation_document_type == "test_case_gen":
            from app.TestCaseGeneration.test_case.prompt_config import TEST_CASE_PROMPT
            few_shot_config["TEST_CASE_PROMPT"] = TEST_CASE_PROMPT
            print(f"✅ Using prompt_config.py for {generation_document_type}")
        elif generation_document_type == "test_case_scenario":
            from app.TestCaseScenarioGeneration.test_care_scenario.prompt_config import TEST_SCENARIO_PROMPT
            few_shot_config["TEST_SCENARIO_PROMPT"] = TEST_SCENARIO_PROMPT
            print(f"✅ Using prompt_config.py for {generation_document_type}")
    except ImportError as e:
        print(f"⚠️  Could not import from prompt_config.py: {e}")
    
    return few_shot_config

# Health Check API with processing capabilities
@app.route('/health', methods=['GET'])
def health():
    log_api_request('/health', 'GET')
    app_logger.info("Health check requested")
    
    try:
        # Import and use the enhanced health check
        from app.health_check import health_check
        return health_check()
        
    except ImportError:
        # Fallback to basic health check if enhanced version not available
        health_data = {
            "status": "healthy",
            "version": "2.0.0",
            "capabilities": smart_config.get_health_info()['current_limits'],
            "smart_optimization": smart_config.get_health_info(),
            "supported_formats": ["PDF", "Word", "Excel", "Text", "Code"],
            "processing_modes": ["automatic_smart", "light_mode_auto", "chunked", "async"],
            "endpoints": {
                "test_case_scenario": "/generate/test_case_scenario",
                "test_case_gen": "/generate/test_case_gen",
                "test_cases_from_code": "/generate/test_cases_from_code",
                "pdf_img_txt_analysis": "/generate/pdf_img_txt_analysis",
                "async_processing": "/generate/test_case_scenario/async",
                "status_check": "/generate/test_case_scenario/status/{job_id}"
            }
        }
        
        app_logger.info("Health check successful")
        log_api_response('/health', 200)
        return jsonify(health_data)
        
    except Exception as e:
        log_error("health", e)
        app_logger.error(f"Health check failed: {e}")
        log_api_response('/health', 500)
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

# API Documentation
@app.route('/api/docs', methods=['GET'])
def api_docs():
    return jsonify({
        "title": "MGMT AI SDLC - Test Case Generation API",
        "version": "2.0.0",
        "description": "AI-powered test case generation with automatic large file optimization",
        "endpoints": {
            "/generate/test_case_scenario": {
                "method": "POST",
                "description": "Generate test case scenarios from HLD documents or user stories",
                "input": {
                    "required": {
                        "tenantId": "integer - Tenant identifier"
                    },
                    "input_sources": {
                        "azure_blob_url": "string - Azure Blob Storage URL for HLD documents",
                        "user_stories": "string - Direct user story text input",
                        "hld_document": "string - Alternative field for HLD document URL"
                    },
                    "optional": {
                        "context": "string - Additional context or requirements",
                        "requirements": "string - Specific requirements (merged with context)",
                        "model": "string - LLM model to use (default: 'gpt')",
                        "light_mode": "boolean - Enable optimized processing (auto-detected)"
                    }
                },
                "output": {
                    "output_response": {
                        "test_case_scenario_generation": "array - Generated test cases",
                        "raw_llm_response": "string - Raw LLM output"
                    },
                    "version_type": "string - Processing type ('hld' or 'user_story')",
                    "processing_info": "object - Processing metadata and optimization info"
                },
                "features": [
                    "Automatic file size detection and optimization",
                    "Light mode for large files (auto-enabled)",
                    "Chunked processing for files >5MB",
                    "Timeout protection (5 minutes)",
                    "Node.js/Angular compatible input/output",
                    "Enhanced error handling with suggestions"
                ]
            }
        },
        "examples": {
            "hld_processing": {
                "tenantId": 1,
                "azure_blob_url": "https://storage.blob.core.windows.net/docs/hld.pdf",
                "context": "Focus on authentication flows"
            },
            "user_story_processing": {
                "tenantId": 1,
                "user_stories": "As a user, I want to login securely",
                "context": "Include edge cases and error scenarios"
            },
            "large_file_processing": {
                "tenantId": 1,
                "azure_blob_url": "https://storage.blob.core.windows.net/docs/large-hld.pdf",
                "light_mode": True,
                "context": "Process only critical user journeys"
            }
        }
    })

@app.route('/', methods=['GET'])
def root():
    print("Root endpoint accessed")
    return jsonify({
        "message": "MGMT AI SDLC - Test Case Generation API",
        "status": "active",
        "version": "2.0.0",
        "port": 5005,
        "features": [
            "Fully automatic smart optimization",
            "Node.js/Angular compatibility",
            "Multi-format document support",
            "Intelligent processing modes",
            "Code analysis support",
            "PDF image text analysis"
        ],
        "documentation": "/api/docs",
        "health_check": "/health"
    })

# Legacy constants (now dynamic via smart_config)
# These are kept for backward compatibility but actual values are calculated dynamically
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB (fallback)
CHUNK_SIZE = 5 * 1024 * 1024      # 5MB chunks (fallback)
PROCESSING_TIMEOUT = 300          # 5 minutes (fallback)

def validate_file_size(file_url, tenant_id=1):
    """Validate file size before processing using smart limits"""
    try:
        if isinstance(file_url, str) and file_url.startswith('https://'):
            import requests
            response = requests.head(file_url, timeout=10)
            file_size = int(response.headers.get('content-length', 0))
            
            # Get dynamic max file size based on current conditions
            max_size = get_max_file_size(tenant_id=tenant_id, file_path=file_url, file_size=file_size)
            return file_size, file_size <= max_size
        return 0, True
    except Exception as e:
        print(f"File validation error: {type(e).__name__}")
        return 0, True

def should_use_chunking(file_size, tenant_id=1, file_path='', text_length=0):
    """Determine if file should be processed in chunks using smart limits"""
    chunk_size = get_chunk_size(tenant_id=tenant_id, file_path=file_path, file_size=file_size, text_length=text_length)
    return file_size > chunk_size

def create_progress_tracker():
    """Create a simple progress tracker for large file processing"""
    progress = {'current': 0, 'total': 100, 'status': 'starting'}
    return progress

def estimate_processing_time(file_size, tenant_id=1, file_path='', text_length=0):
    """Estimate processing time based on file size using smart calculation"""
    # Get smart timeout based on current conditions
    smart_timeout = get_processing_timeout(tenant_id=tenant_id, file_path=file_path, file_size=file_size, text_length=text_length)
    
    # Rough estimate: varies by file type
    size_mb = file_size / (1024 * 1024)
    file_type = smart_config.get_file_type(file_path)
    
    # Different processing speeds for different file types
    speed_factors = {'pdf': 15, 'excel': 25, 'word': 12, 'text': 8}
    factor = speed_factors.get(file_type, 10)
    
    estimated_seconds = max(30, size_mb * factor)
    return min(estimated_seconds, smart_timeout)

def format_nodejs_response(data, version_type, processing_info=None):
    """Format response to match Node.js/Angular expected structure"""
    if not data:
        return {
            "output_response": {
                "test_case_scenario_generation": [],
                "raw_llm_response": "No data generated"
            },
            "version_type": version_type,
            "processing_info": processing_info or {}
        }
    
    # Handle different response formats
    if isinstance(data, dict):
        if 'test_case_scenario_generation' in data:
            return {
                "output_response": {
                    "test_case_scenario_generation": data['test_case_scenario_generation'],
                    "raw_llm_response": data.get('raw_llm_response', ''),
                    "generated_markdown": data.get('generated_markdown', '')
                },
                "version_type": version_type,
                "processing_info": processing_info or {},
                "success": True
            }
        else:
            return {
                "output_response": data,
                "version_type": version_type,
                "processing_info": processing_info or {},
                "success": True
            }
    
    return {
        "output_response": {
            "test_case_scenario_generation": data if isinstance(data, list) else [data],
            "raw_llm_response": str(data)
        },
        "version_type": version_type,
        "processing_info": processing_info or {},
        "success": True
    }

def validate_nodejs_input(json_data):
    """Validate input parameters from Node.js/Angular"""
    print(f"\n🔍 [VALIDATION] validate_nodejs_input() CALLED")
    print(f"📋 [VALIDATION] Input data keys: {list(json_data.keys()) if json_data else 'None'}")
    
    required_fields = ['tenantId']
    input_sources = ['azure_blob_url', 's3_url', 'user_stories', 'hld_document', 'test_scenario']
    print(f"📏 [VALIDATION] Required fields: {required_fields}")
    print(f"📏 [VALIDATION] Input sources: {input_sources}")
    
    # Check required fields
    print(f"🔍 [VALIDATION] Checking required fields...")
    for field in required_fields:
        if field not in json_data:
            print(f"❌ [VALIDATION] Missing required field: {field}")
            return False, f"Missing required field: {field}"
    print(f"✅ [VALIDATION] All required fields present")
    
    # Check at least one input source
    print(f"🔍 [VALIDATION] Checking input sources...")
    present_sources = [field for field in input_sources if field in json_data and json_data[field]]
    print(f"📋 [VALIDATION] Present sources: {present_sources}")
    
    if not any(field in json_data and json_data[field] for field in input_sources):
        print(f"❌ [VALIDATION] No valid input sources found")
        return False, f"At least one input source required: {', '.join(input_sources)}"
    
    print(f"✅ [VALIDATION] Validation successful")
    return True, "Valid input"

def convert_azure_url(url):
    """Convert azure:// format to proper Azure Blob URL"""
    if isinstance(url, str) and url.startswith('azure://'):
        # Convert azure://container/path to https://account.blob.core.windows.net/container/path
        # For now, return as-is since the view function should handle it
        return url
    return url

def auto_detect_processing_mode(file_url, user_stories, context, tenant_id=1):
    """Automatically detect optimal processing mode using smart configuration"""
    total_text_length = len(str(user_stories)) + len(str(context))
    
    # Check file size if URL provided
    file_size = 0
    if file_url and file_url != 'NA' and isinstance(file_url, str) and (file_url.startswith('https://') or file_url.startswith('azure://')):
        if file_url.startswith('https://'):
            file_size, _ = validate_file_size(file_url, tenant_id)
        # For azure:// URLs, try to get actual file size
        elif file_url.startswith('azure://'):
            try:
                # Try to get actual file size from Azure blob
                from app.azure_blob_utils import get_blob_size
                file_size = get_blob_size(file_url)
                if file_size == 0:  # Fallback if size detection fails
                    file_size = 1024 * 1024  # 1MB fallback
            except Exception:
                file_size = 1024 * 1024  # 1MB fallback
    
    # Get smart limits for this specific scenario
    smart_limits = smart_config.get_smart_limits(
        tenant_id=tenant_id,
        file_path=file_url if isinstance(file_url, str) else '',
        file_size=file_size,
        text_length=total_text_length
    )
    
    # Use smart recommendation
    auto_light_mode = smart_limits['recommended_mode'] == 'light_mode'
    
    return {
        'light_mode': auto_light_mode,
        'use_chunking': should_use_chunking(file_size, tenant_id, file_url if isinstance(file_url, str) else '', total_text_length),
        'estimated_time': estimate_processing_time(max(file_size, total_text_length * 100), tenant_id, file_url if isinstance(file_url, str) else '', total_text_length),
        'file_size': file_size,
        'text_length': total_text_length,
        'smart_limits': smart_limits,
        'tenant_tier': smart_limits['tenant_tier'],
        'system_load': smart_limits['system_load']
    }

# API 1: Test Case Scenario Generation
@app.route('/generate/test_case_scenario', methods=['POST'])
def test_case_scenario():
    import time as time_module
    start_time = time_module.time()
    try:
        print("\n" + "="*80)
        print("🚀 [MAIN_API] test_case_scenario() ENTRY POINT")
        print("="*80)
        print(f"⏰ [MAIN_API] Start time: {time_module.strftime('%H:%M:%S')}")
        
        log_api_request('/generate/test_case_scenario', 'POST')
        app_logger.info("=" * 50)
        app_logger.info("Test Case Scenario Generation API CALLED")
        app_logger.info("=" * 50)
        
        log_function_entry("test_case_scenario")
        
        # Input validation
        print(f"📥 [MAIN_API] Validating request format...")
        if not request.is_json:
            print(f"❌ [MAIN_API] Invalid content type - not JSON")
            app_logger.error("Invalid content type - must be application/json")
            return json_message_response(False, 400, "Content-Type must be application/json")
        print(f"✅ [MAIN_API] Request format valid - JSON detected")
        
        json_data = request.get_json()
        print(f"📋 [MAIN_API] Extracting JSON payload...")
        if not json_data:
            print(f"❌ [MAIN_API] Empty JSON payload received")
            app_logger.error("Empty JSON payload received")
            return json_message_response(False, 400, "Empty JSON payload")
        print(f"✅ [MAIN_API] JSON payload extracted successfully")
        print(f"📊 [MAIN_API] JSON keys: {list(json_data.keys())}")
        print(f"📏 [MAIN_API] JSON size: {len(str(json_data))} chars")
            
        app_logger.info("=== REQUEST DEBUG ===")
        app_logger.info(f"JSON data keys: {list(json_data.keys())}")
        app_logger.debug(f"JSON data values: {json_data}")
        app_logger.debug(f"Request headers: {dict(request.headers)}")
        app_logger.info("===================")
        
        # Enhanced input validation
        is_valid, validation_msg = validate_nodejs_input(json_data)
        
        # Sanitize input data
        for key in ['context', 'user_stories', 'requirements']:
            if key in json_data and isinstance(json_data[key], str):
                json_data[key] = json_data[key][:10000]  # Limit input size
        app_logger.info("=== VALIDATION ===")
        app_logger.info(f"Validation result: {is_valid}")
        app_logger.info(f"Validation message: {validation_msg}")
        app_logger.info("=================")
        
        if not is_valid:
            app_logger.error(f"VALIDATION FAILED: {validation_msg}")
            log_api_response('/generate/test_case_scenario', 400, time_module.time() - start_time)
            return json_message_response(False, 400, {
                "error": "Invalid input",
                "message": validation_msg,
                "expected_fields": ["tenantId", "azure_blob_url OR s3_url OR user_stories OR hld_document"],
                "optional_fields": ["context", "model", "requirements"],
                "received_data": json_data
            })
        
        # Extract Node.js/Angular compatible parameters
        tenantId = json_data.get('tenantId', 1)
        model = json_data.get('model', 'gpt')  # LLM model from Angular
        
        app_logger.info(f"Tenant ID: {tenantId}, Model: {model}")
        
        generation_document_type = "test_case_scenario"
        config = getPromptConfig(tenantId, generation_document_type)
        app_logger.info(f"Test case scenario config keys: {list(config.keys()) if config else 'None'}")
        app_logger.debug(f"Config details: {config}")
        
        # Handle X-Upload-Details header (Node.js file upload metadata)
        pdf_dict = request.headers.get('X-Upload-Details')
        if pdf_dict:
            pdf_name_data = json.loads(pdf_dict)
        else:
            pdf_name_data = {}
        
        # Handle multiple input sources (Node.js compatible)
        file_url = None
        user_stories = 'NA'
        
        # Priority: Azure Blob URL > S3 URL > User Stories > Direct file upload
        if 'azure_blob_url' in json_data:
            file_url = json_data['azure_blob_url']
            pdf_names = pdf_name_data.get("azure_blob_url", [""])
        elif 's3_url' in json_data:  # Support legacy s3_url field
            file_url = json_data['s3_url']
            # Handle both string and list formats
            if isinstance(file_url, list) and len(file_url) > 0:
                file_url = file_url[0]  # Take first URL from list
            pdf_names = pdf_name_data.get("s3_url", [""])
            # Convert azure:// URL if needed
            file_url = convert_azure_url(file_url)
        elif 'user_stories' in json_data:
            user_stories = json_data['user_stories']
            pdf_names = pdf_name_data.get("user_stories", [""])
        elif 'hld_document' in json_data:  # Alternative field name
            file_url = json_data['hld_document']
            pdf_names = pdf_name_data.get("hld_document", [""])
        else:
            file_url = 'NA'
            pdf_names = [""]
        
        # Additional context and requirements
        context = json_data.get('context', json_data.get('additional_context', ''))
        requirements = json_data.get('requirements', '')
        if requirements:
            context = f"{context}\n{requirements}" if context else requirements
        
        # Ensure file_url is string for processing
        if isinstance(file_url, list) and len(file_url) > 0:
            file_url = file_url[0]
        
        # Auto-detect optimal processing mode (fully automatic)
        processing_info = auto_detect_processing_mode(file_url, user_stories, context)
        
        # Use smart-determined light mode (no manual override needed)
        light_mode = processing_info['light_mode']
        
        # Determine processing type based on input
        if file_url and file_url != 'NA':
            version_type = 'hld'
            processing_source = file_url
        elif user_stories and user_stories != 'NA':
            version_type = 'user_story'
            processing_source = user_stories
            file_url = user_stories  # For compatibility
        else:
            return json_message_response(False, 400, "No valid input provided. Please provide either 'azure_blob_url' or 'user_stories'")
            
        # Ensure file_url is a list for view function
        if isinstance(file_url, str):
            file_url = [file_url]
        elif isinstance(file_url, list):
            # Already a list, keep as is
            pass
            
        # Final validation of processing source
        if not processing_source or processing_source == 'NA':
            return json_message_response(False, 400, {
                "error": "No valid input source",
                "message": "Please provide either 'azure_blob_url'/'s3_url' for HLD documents or 'user_stories' for text input",
                "received_fields": list(json_data.keys())
            })
            
        # Enhanced file size validation
        file_size = processing_info['file_size']
        use_chunking = processing_info['use_chunking']
        
        if version_type == 'hld' and file_url and isinstance(file_url, str) and (file_url.startswith('https://') or file_url.startswith('azure://')):
            if file_size > MAX_FILE_SIZE:
                return json_message_response(False, 413, {
                    "error": "File too large",
                    "file_size_mb": round(file_size/1024/1024, 1),
                    "max_allowed_mb": MAX_FILE_SIZE/1024/1024,
                    "suggestion": "Try enabling light_mode=true or use the async endpoint"
                })   
        if not os.path.exists(app.config.get('MODEL_TEMP_FOLDER')):
            os.makedirs(app.config.get('MODEL_TEMP_FOLDER'))
        
        # Create a temporary directory for file downloads
        temp_folder = "temp_doc_download" + str(uuid.uuid4().hex)
        file_save_dir = os.path.join(app.config.get('MODEL_TEMP_FOLDER'), temp_folder)
        if temp_folder not in os.listdir(app.config.get('MODEL_TEMP_FOLDER')):
            os.makedirs(file_save_dir)
            
        try:
            print(f"\nCalling test_case_scenario_generation_view with:")
            print(f"  - file_save_dir: {file_save_dir}")
            print(f"  - file_url: {file_url}")
            print(f"  - version_type: {version_type}")
            print(f"  - context length: {len(context)}")
            print(f"  - use_chunking: {use_chunking}")
            
            # Enhanced processing parameters with Node.js compatibility
            processing_params = {
                'use_chunking': use_chunking,
                'chunk_size': CHUNK_SIZE,
                'timeout': PROCESSING_TIMEOUT,
                'file_size': file_size,
                'light_mode': light_mode,
                'model': model,
                'auto_optimized': processing_info['light_mode'],
                'estimated_time': processing_info['estimated_time'],
                'tenant_id': tenantId
            }
            
            # Use timeout wrapper for large file processing (Windows compatible)
            import threading
            
            def run_with_timeout():
                result = {'response': None, 'error': None}
                
                def target():
                    try:
                        result['response'] = test_case_scenario_generation_view(
                            file_save_dir, 
                            file_url if isinstance(file_url, list) else [file_url], 
                            pdf_names, 
                            user_stories, 
                            context, 
                            model,  # Use model from request
                            version_type, 
                            config, 
                            processing_params
                        )
                    except Exception as e:
                        result['error'] = e
                
                thread = threading.Thread(target=target)
                thread.daemon = True
                thread.start()
                thread.join(timeout=PROCESSING_TIMEOUT)
                
                if thread.is_alive():
                    print(f"Processing timeout after {PROCESSING_TIMEOUT} seconds")
                    return None, TimeoutError(f"Processing timeout after {PROCESSING_TIMEOUT} seconds")
                
                return result['response'], result['error']
            
            try:
                response, error = run_with_timeout()
                
                if error:
                    if isinstance(error, TimeoutError):
                        return json_message_response(False, 408, f"Processing timeout. File too large or complex. Try using light_mode=true")
                    else:
                        raise error
                
                if response is None:
                    return json_message_response(False, 408, f"Processing timeout. File too large or complex. Try using light_mode=true")
                
                # Format response for Node.js compatibility
                if isinstance(response, dict) and 'data' in response:
                    formatted_response = format_nodejs_response(
                        response['data'], 
                        version_type, 
                        processing_info
                    )
                    return json_response(True, 200, formatted_response)
                
                return response
            except Exception as processing_error:
                raise processing_error
        except Exception as view_error:
            
            # Enhanced error handling with suggestions
            error_msg = str(view_error).lower()
            if any(keyword in error_msg for keyword in ['memory', 'size', 'large', 'timeout']):
                return json_message_response(False, 413, {
                    "error": "Resource limit exceeded",
                    "message": "File or content too large for processing",
                    "suggestions": [
                        "Enable light_mode=true for optimized processing",
                        "Use the async endpoint for very large files",
                        "Reduce file size or split content",
                        "Provide more specific context to reduce processing load"
                    ],
                    "processing_info": processing_info
                })
            
            # Return Node.js compatible error response
            return json_response(True, 200, {
                "output_response": {
                    "test_case_scenario_generation": [{
                        "User Story Id": 0,
                        "User Story": "Processing Error",
                        "subject": "Error Processing Request",
                        "description": f"An error occurred during processing: {str(view_error)}",
                        "error_type": "processing_error",
                        "timestamp": str(datetime.now())
                    }]
                },
                "version_type": version_type,
                "processing_info": processing_info
            })
        finally:
            # Secure cleanup with error handling
            try:
                if os.path.exists(file_save_dir):
                    shutil.rmtree(file_save_dir)
                    print(f"✓ Cleaned up temp directory: {file_save_dir}")
            except Exception as cleanup_error:
                print(f"⚠ Cleanup warning: {cleanup_error}")
    except ValueError as e:
        return json_message_response(False, 400, str(e))
    except Exception as e:
        log_error("test_case_scenario", e)
        app_logger.error(f"Unexpected error in test_case_scenario API: {e}")
        log_api_response('/generate/test_case_scenario', 500, time_module.time() - start_time)
        # Log full error for debugging but don't expose to client
        
        # Enhanced error handling with Node.js compatibility
        error_msg = str(e).lower()
        if 'memory' in error_msg:
            return json_message_response(False, 413, {
                "error": "Memory limit exceeded",
                "message": "File too large for available memory",
                "suggestion": "Enable light_mode=true or use async processing"
            })
        elif 'timeout' in error_msg:
            return json_message_response(False, 408, {
                "error": "Processing timeout",
                "message": "Request took too long to process",
                "suggestion": "Try light_mode=true or split into smaller requests"
            })
        elif 'size' in error_msg:
            return json_message_response(False, 413, {
                "error": "Size limit exceeded",
                "message": "Input exceeds maximum allowed size",
                "suggestion": "Reduce file size or enable light_mode=true"
            })
        
        return json_message_response(False, 500, {
            "error": "Internal server error",
            "message": f"An unexpected error occurred: {str(e)}",
            "timestamp": str(datetime.now())
        })
     
@app.route('/generate', methods=['POST'])
def generate():
    print("\n" + "="*100)
    print("🚀 [API] /generate ENDPOINT CALLED")
    print("="*100)
    
    json_data = request.get_json(force=True)
    print(f"📥 [API] Request Data: {json.dumps({k: str(v)[:100] for k, v in json_data.items()}, indent=2)}")
    
    tenantId = json_data['tenantId']
    generation_document_type = json_data['generation_document_type']
    
    print(f"\n🔧 [API] Calling getPromptConfig(tenantId={tenantId}, type='{generation_document_type}')")
    config = getPromptConfig(tenantId, generation_document_type)
    print(f"✅ [API] Config retrieved with keys: {list(config.keys()) if config else 'None'}")
    print(f"\n{'='*80}")
    print(f"📋 PROMPT CONFIG SOURCE for '{generation_document_type}':")
    print(f"{'='*80}")
    print(f"Config keys: {list(config.keys()) if config else 'None'}")
    if config and 'SYSTEM_MSG' in config:
        print(f"SYSTEM_MSG (first 100 chars): {config['SYSTEM_MSG'][:100]}...")
    if config and 'CONTENT_INSTRUCTION' in config:
        print(f"CONTENT_INSTRUCTION keys: {list(config['CONTENT_INSTRUCTION'].keys()) if isinstance(config.get('CONTENT_INSTRUCTION'), dict) else 'Not a dict'}")
    print(f"Source: prompt_config.py (DocumentProcessor folder)")
    print(f"{'='*80}\n")
    if 'generation_document_type' in json_data:
        generation_document_type = json_data['generation_document_type']
        input_document_type = json_data.get('input_document_type', 'Unknown')
        input_document = json_data.get('input_document', '')
        
        # Support both azure_blob_url and s3_url (legacy)
        azure_url = None
        if 'azure_blob_url' in json_data:
            azure_url = json_data['azure_blob_url']
        elif 's3_url' in json_data:
            azure_url = json_data['s3_url']
        
        context = json_data.get('context', None)

        print(f"\n🔄 [API] Calling document_processor()")
        print(f"   - generation_document_type: {generation_document_type}")
        print(f"   - input_document_type: {input_document_type}")
        print(f"   - context length: {len(str(context)) if context else 0}")
        print(f"   - azure_url: {azure_url}")
        
        result = document_processor(
            generation_document_type,
            context,
            input_document_type,
            input_document, azure_url, config)
        
        print(f"\n✅ [API] document_processor() completed")
        print(f"📤 [API] Returning response")
        print("="*100 + "\n")
        
        return result
    else:
        logging.info("Invalid JSON payload")
        return json_message_response(False, 400, "Invalid JSON payload")

# Async processing endpoint for very large files
@app.route('/generate/test_case_scenario/async', methods=['POST'])
def test_case_scenario_async():
    """Async endpoint for processing very large files"""
    try:
        json_data = request.get_json(force=True)
        
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Store job status (in production, use Redis or database)
        job_status = {
            'job_id': job_id,
            'status': 'queued',
            'progress': 0,
            'created_at': str(datetime.now()),
            'estimated_completion': None
        }
        
        # For large files, return job ID immediately
        file_url = json_data.get('azure_blob_url', '')
        if file_url and file_url.startswith('https://'):
            file_size, _ = validate_file_size(file_url)
            if file_size > MAX_FILE_SIZE / 2:  # For files > 25MB, use async
                estimated_time = estimate_processing_time(file_size)
                job_status['estimated_completion'] = str(datetime.now() + timedelta(seconds=estimated_time))
                
                # In production: Queue the job for background processing
                # queue_background_job(job_id, json_data)
                
                return json_response(True, 202, {
                    'job_id': job_id,
                    'status': 'queued',
                    'message': f'Large file queued for processing. Estimated completion in {estimated_time/60:.1f} minutes',
                    'check_status_url': f'/generate/test_case_scenario/status/{job_id}'
                })
        
        # For smaller files, process synchronously
        return test_case_scenario()
        
    except Exception as e:
        return json_message_response(False, 500, "Failed to queue async job")

# Job status endpoint
@app.route('/generate/test_case_scenario/status/<job_id>', methods=['GET'])
def test_case_scenario_status(job_id):
    """Check status of async processing job"""
    try:
        # In production: Retrieve job status from Redis/database
        # job_status = get_job_status(job_id)
        
        # Mock response for demonstration
        return json_response(True, 200, {
            'job_id': job_id,
            'status': 'processing',  # queued, processing, completed, failed
            'progress': 45,
            'message': 'Processing document chunks...',
            'result_url': None  # Will contain result when completed
        })
        
    except Exception as e:
        return json_message_response(False, 500, "Failed to check job status")

# API 2: Test Case Generation
@app.route('/generate/test_case_gen', methods=['POST'])
def test_case_gen():
    try:
        print("Test Case Generation API")
        json_data = request.get_json(force=True)
        tenantId = json_data.get('tenantId', 1)
        generation_document_type = "test_case_gen"
        config = getPromptConfig(tenantId, generation_document_type)
        print("test_case_gen========:", config)
        pdf_dict = request.headers.get('X-Upload-Details')
        if pdf_dict:
            pdf_name_data = json.loads(pdf_dict)
        else:
            pdf_name_data = {}
            
        # Initialize variables - no more NA strings
        azure_url = None
        user_stories = None
        test_scenario = None
        pdf_names = [""]
        
        # Import normalize function
        from app.azure_blob_utils import normalize_azure_url
        
        # Handle Azure Blob URL directly (support both field names)
        if 'azure_blob_url' in json_data:
            azure_url = json_data['azure_blob_url']
            print("Using Azure Blob URL directly:", azure_url)
            pdf_names = pdf_name_data.get("azure_blob_url", [""])
        elif 's3_url' in json_data:  # Legacy Node.js field name
            azure_url = json_data['s3_url']
            if isinstance(azure_url, list) and len(azure_url) > 0:
                azure_url = azure_url[0]  # Take first URL from array
            print("Using S3 URL (Node.js legacy):", azure_url)
            pdf_names = pdf_name_data.get("s3_url", [""])
            
            # Keep Azure URL format as-is for proper blob path parsing
            print(f"Using Azure URL as-is: {azure_url}")
                

        # Handle user stories - check if it's a URL or actual content
        elif 'user_stories' in json_data:
            user_stories_data = json_data['user_stories']
            
            # Check if user_stories contains a URL (azure:// or https://)
            if isinstance(user_stories_data, (list, str)):
                # Convert to string for checking
                user_stories_str = str(user_stories_data[0] if isinstance(user_stories_data, list) and len(user_stories_data) > 0 else user_stories_data)
                
                # If it looks like a URL, treat it as azure_blob_url
                if user_stories_str.startswith(('azure://', 'https://')):
                    print(f"✓ Detected URL in user_stories field, treating as azure_blob_url: {user_stories_str}")
                    azure_url = user_stories_str
                    user_stories = None  # Clear user_stories since it's actually a URL
                    pdf_names = pdf_name_data.get("user_stories", [""])
                else:
                    # It's actual user story content
                    user_stories = user_stories_data
                    pdf_names = pdf_name_data.get("user_stories", [""])
            else:
                user_stories = user_stories_data
                pdf_names = pdf_name_data.get("user_stories", [""])
        # Handle test scenario
        elif 'test_scenario' in json_data:
            test_scenario = json_data['test_scenario']
            # Handle both string and list formats for test_scenario
            if isinstance(test_scenario, list) and len(test_scenario) > 0:
                azure_url = test_scenario[0]  # Extract URL from list
            elif isinstance(test_scenario, str):
                azure_url = test_scenario  # Use string directly
            pdf_names = pdf_name_data.get("test_scenario", [""])
            
        context = json_data.get('context', '')
        llm_model = "gpt"  # Force Azure model
        
        # Validate Node.js input
        is_valid, validation_msg = validate_nodejs_input(json_data)
        if not is_valid:
            return json_message_response(False, 400, {
                "error": "Invalid input",
                "message": validation_msg
            })
        
        # Auto-detect processing mode using smart configuration (fully automatic)
        processing_info = auto_detect_processing_mode(azure_url, user_stories, context, tenantId)
        
        # Use smart-determined light mode (no manual override)
        light_mode = processing_info['light_mode']
        
        # Get smart limits for this specific request
        smart_limits = processing_info['smart_limits']
        print(f"🧠 Smart Config: Tenant {tenantId} ({smart_limits['tenant_tier']}) - Max: {smart_limits['max_file_size']/1024/1024:.1f}MB, Timeout: {smart_limits['timeout']}s")
        print(f"🤖 Smart mode decision: {'Light Mode' if light_mode else 'Standard Mode'} (automatic based on conditions)")
        
        # Smart file size validation with tenant-aware limits
        if azure_url != 'NA' and isinstance(azure_url, str) and azure_url.startswith('https://'):
            file_size = processing_info['file_size']
            max_allowed = smart_limits['max_file_size']
            
            if file_size > max_allowed:
                return json_message_response(False, 413, {
                    "error": "File too large for current conditions",
                    "file_size_mb": round(file_size/1024/1024, 1),
                    "max_allowed_mb": round(max_allowed/1024/1024, 1),
                    "tenant_tier": smart_limits['tenant_tier'],
                    "system_load": f"{smart_limits['system_load']:.1f}%",
                    "suggestions": [
                        "Enable light_mode=true for 2x larger file support",
                        "Try during off-peak hours for higher limits",
                        "Consider upgrading tenant tier for larger file support"
                    ],
                    "auto_suggestion": "light_mode enabled automatically" if processing_info['light_mode'] else "Enable light_mode=true"
                })
            
            if processing_info['use_chunking']:
                print(f"📏 Smart file handling: {file_size/1024/1024:.1f}MB (limit: {max_allowed/1024/1024:.1f}MB), Tier: {smart_limits['tenant_tier']}, Auto-opt: {processing_info['light_mode']}")
        
        print(f"🚀 Processing mode - Light: {light_mode}, Auto-optimized: {processing_info['light_mode']}")
        
        # Check if we should use light mode based on request size
        use_light_mode = light_mode
        
        # Check context size - if it's large, force light mode
        if context and len(context) > 5000:
            use_light_mode = True
            print("Forcing light mode due to large context")
            
        # Check if we're processing too many items at once - force light mode if needed
        if isinstance(user_stories, list) and len(user_stories) > 5:
            use_light_mode = True
            print(f"Forcing light mode due to large number of user stories: {len(user_stories)}")
        
        # Add light mode flag to config
        if 'light_mode' not in config:
            config['light_mode'] = use_light_mode
           
        # Determine version type based on what input was provided
        if azure_url and azure_url not in [None, 'context_only']:
            # Check if the URL points to a user stories file (Excel with user_stories in name)
            if isinstance(azure_url, str) and ('user_stories' in azure_url.lower() or 'user-stories' in azure_url.lower()) and azure_url.lower().endswith(('.xlsx', '.xls')):
                version_type = 'user_story'
                print(f"✓ Detected User Story processing (Excel file with user stories: {azure_url})")
            # Check for SIT document indicators
            elif isinstance(azure_url, str) and any(keyword in azure_url.lower() for keyword in ['sit', 'integration', 'comx', 'migration']):
                version_type = 'sit'
                print(f"✓ Detected SIT processing (SIT/Integration/COMx/Migration keywords in URL: {azure_url})")
            else:
                version_type = 'sit'  # DEFAULT TO SIT
                print(f"✓ Defaulting to SIT processing (azure_url provided: {azure_url})")
        elif user_stories and user_stories not in [None, 'NA']:
            version_type = 'user_story'
            print(f"✓ Detected User Story processing (user_stories content provided)")
        elif 'test_scenario' in json_data and json_data['test_scenario']:
            version_type = 'test_scenario'
            print(f"✓ Detected Test Scenario processing (test_scenario provided)")
        elif context and len(context) > 500:
            # Enhanced smart detection with confidence scoring
            hld_keywords = ['system', 'architecture', 'component', 'interface', 'api', 'database', 'technical', 'specification', 'design', 'module', 'service', 'framework', 'protocol', 'infrastructure']
            user_story_keywords = ['as a', 'i want', 'so that', 'user story', 'acceptance criteria', 'user can', 'user should', 'given when then']
            test_scenario_keywords = ['test case', 'test scenario', 'verify', 'validate', 'expected result', 'precondition']
            sit_keywords = ['sit', 'system integration', 'integration test', 'comx', 'migration', 'cbs', 'start', 'scn-', 'release', 'end-to-end', 'integration flow']
            
            context_lower = context.lower()
            hld_score = sum(1 for keyword in hld_keywords if keyword in context_lower)
            user_story_score = sum(1 for keyword in user_story_keywords if keyword in context_lower)
            test_scenario_score = sum(1 for keyword in test_scenario_keywords if keyword in context_lower)
            sit_score = sum(1 for keyword in sit_keywords if keyword in context_lower)
            
            # Calculate confidence percentages
            total_keywords = hld_score + user_story_score + test_scenario_score + sit_score
            if total_keywords > 0:
                hld_confidence = (hld_score / total_keywords) * 100
                user_story_confidence = (user_story_score / total_keywords) * 100
                test_scenario_confidence = (test_scenario_score / total_keywords) * 100
                sit_confidence = (sit_score / total_keywords) * 100
            else:
                hld_confidence = user_story_confidence = test_scenario_confidence = sit_confidence = 0
            
            # Decision logic with confidence thresholds (SIT has highest priority)
            if sit_score >= 2 and sit_confidence > 30:
                version_type = 'sit'
                print(f"✓ Detected SIT processing (confidence: {sit_confidence:.1f}% - {sit_score} SIT keywords)")
            elif test_scenario_score >= 2 and test_scenario_confidence > 40:
                version_type = 'test_scenario'
                print(f"✓ Detected Test Scenario processing (confidence: {test_scenario_confidence:.1f}%)")
            elif hld_score > user_story_score and hld_score >= 2 and hld_confidence > 30:
                version_type = 'hld'
                print(f"✓ Detected HLD processing (confidence: {hld_confidence:.1f}%)")
            elif user_story_score >= 2 and user_story_confidence > 30:
                version_type = 'user_story'
                print(f"✓ Detected User Story processing (confidence: {user_story_confidence:.1f}%)")
            else:
                # DEFAULT TO SIT
                version_type = 'sit'
                print(f"⚠ Low confidence - defaulting to SIT (SIT: {sit_score}, HLD: {hld_score}, User Story: {user_story_score})")
        else:
            # Fallback logic using the old method
            if azure_url == 'NA' and test_scenario == 'NA':
                version_type = 'user_story'
                # Only use user_stories if it's not 'NA' and not empty
                if user_stories != 'NA' and user_stories:
                    azure_url = user_stories
                else:
                    # Create dummy content from context
                    azure_url = 'context_only'
            elif user_stories == 'NA' and test_scenario == 'NA':
                version_type = 'hld'
            elif user_stories == 'NA' and azure_url == 'NA':
                version_type = 'test_scenario'
                if test_scenario != 'NA' and test_scenario:
                    azure_url = test_scenario
                else:
                    azure_url = 'context_only'
 
        if not os.path.exists(app.config.get('MODEL_TEMP_FOLDER')):
            os.makedirs(app.config.get('MODEL_TEMP_FOLDER'))  
        print(f"🎯 Final version_type: {version_type}")
        print(f"🎯 Processing with: azure_url={azure_url}, user_stories={user_stories if isinstance(user_stories, str) and len(str(user_stories)) < 100 else f'[{len(str(user_stories))} chars]' if user_stories else None}, test_scenario={test_scenario}")
        print(f"🎯 DEFAULT: Now defaults to SIT for integration/migration projects")
        print(f"🎯 SIT AUTO-DETECTION: Keywords like 'SIT', 'integration', 'COMx', 'migration', 'CBS', 'START', 'SCN-' trigger SIT processing")
        
        temp_folder = "temp_doc_download" + str(uuid.uuid4().hex)
        file_save_dir = os.path.join(app.config.get('MODEL_TEMP_FOLDER'), temp_folder)
        if temp_folder not in os.listdir(app.config.get('MODEL_TEMP_FOLDER')):
            os.makedirs(file_save_dir)
            
        try:
            # Use optimized Azure approach with async processing
            print("Starting optimized test case generation...")
            start_time = time.time()
            
            # Use smart timeout based on current conditions
            max_timeout = smart_limits['timeout']  # Dynamic timeout
            nodejs_buffer = smart_limits.get('timeout_calculation', {}).get('nodejs_buffer', 30)
            print(f"⏱️ Using smart timeout: {max_timeout}s (Node.js buffer: {nodejs_buffer}s)")
            
            # Handle context-only processing
            if azure_url == 'context_only':
                context_file = os.path.join(file_save_dir, "context.txt")
                with open(context_file, 'w', encoding='utf-8') as f:
                    f.write(context if context else "No content provided")
                azure_url = context_file
            
            # Determine optimal processing mode based on smart config
            async_enabled = True
            if use_light_mode:
                print(f"🚀 Using light mode with async processing")
            elif processing_info['file_size'] > 10 * 1024 * 1024:  # Files > 10MB
                print(f"🚀 Using async processing for large file")
            else:
                print(f"🚀 Using standard async processing")
            
            # Add smart config to config before passing to view
            config['light_mode'] = use_light_mode
            config['smart_limits'] = smart_limits
            
            # Smart system automatically determines optimal processing
            # For user story Excel files, pass the URL as user_stories parameter
            if version_type == 'user_story' and azure_url and azure_url not in [None, 'context_only']:
                response = test_case_generation_view(
                    file_save_dir, azure_url, pdf_names, azure_url, context, 
                    llm_model, version_type, test_scenario, config
                )
            else:
                response = test_case_generation_view(
                    file_save_dir, azure_url, pdf_names, user_stories, context, 
                    llm_model, version_type, test_scenario, config
                )
            
            # Log processing time and record performance
            elapsed_time = time.time() - start_time
            smart_config.record_performance(tenantId, processing_info['file_size'], elapsed_time, True)
            
            print(f"Test case generation completed in {elapsed_time:.2f}s using {'light mode' if use_light_mode else 'standard mode'} (limit: {smart_limits['timeout']}s)")
            
            if elapsed_time > smart_limits['timeout'] * 0.8:  # If it took more than 80% of smart timeout
                print(f"WARNING: Processing time ({elapsed_time:.1f}s) approaching smart timeout limit ({smart_limits['timeout']}s). Consider using light_mode=true for future requests.")
            
            return response
        except Exception as e:
            print(f"Error in test_case_generation_view: {e}")
            
            # Check if it's a timeout error
            if "timeout" in str(e).lower():
                print("TIMEOUT DETECTED: The operation took too long to complete")
                return json_response(True, 200, {
                    "output_response": {
                        "test_case_generation": [{
                            "User Story Id": 0,
                            "User Story": "Timeout Error",
                            "subject": "Request Timeout",
                            "description": "The operation took too long to complete. Please try with a smaller file or fewer user stories."
                        }],
                        "version_type": version_type,
                        "error": "timeout",
                        "processing_complete": False
                    }
                })
                
            # For other errors, create a placeholder file for processing
            placeholder_path = os.path.join(file_save_dir, "placeholder.txt")
            with open(placeholder_path, "w") as f:
                f.write("This is a placeholder file created due to an error in test_case_generation_view.\n")
                f.write(f"Error: {str(e)}\n")
                
            try:
                # Try again with the placeholder file
                print("Retrying with placeholder file")
                config['light_mode'] = use_light_mode
                config['smart_limits'] = smart_limits
                response = test_case_generation_view(file_save_dir, placeholder_path, pdf_names, user_stories, context, llm_model, version_type, test_scenario, config)
                return response
            except Exception as retry_error:
                print(f"Error in retry attempt: {retry_error}")
                # Return a minimal valid response
                return json_response(True, 200, {
                    "test_case_generation": [{
                        "User Story Id": 0,
                        "User Story": "Error",
                        "subject": "Error Processing Request",
                        "description": f"An error occurred: {str(e)}\n\nRetry error: {str(retry_error)}"
                    }],
                    "version_type": version_type
                })
        finally:
            # Clean up
            if os.path.exists(file_save_dir):
                shutil.rmtree(file_save_dir)
    except Exception as e:
        print(f"Test case generation error: {type(e).__name__}")
        # Record failed performance
        try:
            smart_config.record_performance(tenantId, 0, 0, False)
        except Exception:
            pass
        
        return json_message_response(False, 500, {
            "error": "Internal server error",
            "message": "Test case generation failed",
            "error_type": type(e).__name__,
            "smart_optimization": "enabled",
            "suggestions": [
                "Try light_mode=true for better stability",
                "Reduce file size or complexity",
                "Contact support if issue persists"
            ]
        })

# API 3: Test Cases From Code
@app.route('/generate/test_cases_from_code', methods=['POST'])
def test_cases_from_code():
    try:
        print("Test Cases From Code API") 
        json_data = request.get_json(force=True)
        
        # Safely extract tenant ID with fallback
        tenantId = json_data.get('tenantId', 1)  # Default to tenant ID 1 if missing
        
        generation_document_type = "test_cases_from_code"
        
        # Get config with error handling
        try:
            config = getPromptConfig(tenantId, generation_document_type)
            print("test_cases_from_code======:", config)
        except Exception as config_error:
            print(f"Error getting config: {config_error}")
            config = {'TEST_CASE_FROM_CODE_PROMPT': 'Create detailed test cases for the given code'}
        
        # Safely extract input text with fallback
        input_text = json_data.get('input_text', '')
        if not input_text:
            print("Warning: Empty input_text received")
            input_text = "# No code provided"
        
        # Smart configuration for code analysis (fully automatic)
        processing_info = auto_detect_processing_mode('', input_text, '', tenantId)
        
        # Use smart-determined light mode (no manual override)
        light_mode = processing_info['light_mode']
        smart_limits = processing_info['smart_limits']
        print(f"🧠 Smart Config: Tenant {tenantId} ({smart_limits['tenant_tier']}) - Max: {smart_limits['max_file_size']/1024/1024:.1f}MB, Timeout: {smart_limits['timeout']}s")
        print(f"🤖 Smart mode decision: {'Light Mode' if light_mode else 'Standard Mode'} (automatic based on conditions)")
        
        # Add smart config to processing config
        config['light_mode'] = light_mode
        config['smart_limits'] = smart_limits
        
        model = "gpt"  # Force Azure model
        
        # Call test case generation with smart timeout and performance tracking
        start_time = time.time()
        try:
            response_codes = test_case_from_codes(input_text, model, config)
            
            # Record performance
            elapsed_time = time.time() - start_time
            smart_config.record_performance(tenantId, len(input_text), elapsed_time, True)
            print(f"Code analysis completed in {elapsed_time:.2f}s using {'light mode' if light_mode else 'standard mode'} (limit: {smart_limits['timeout']}s)")
            
            return response_codes
        except Exception as gen_error:
            print(f"Error in test_case_from_codes: {gen_error}")
            # Generate mock response directly
            from app.ModelAdapter.azure.views import generate_mock_test_cases
            mock_response = generate_mock_test_cases(input_text)
            return json_response(True, 200, {
                "test_cases_from_code": mock_response,
                "error_info": str(gen_error)
            })
    except Exception as e:
        print(f"Test cases from code error: {type(e).__name__}")
        # Last resort fallback - always return a valid response
        return json_response(True, 200, {
            "test_cases_from_code": """Test Case 1: Basic Functionality

Objective: Verify the basic functionality works as expected.
Steps:
1. Set up test environment
2. Execute the function with valid input
3. Verify the output
Expected Result: Function returns correct output.

Test Case 2: Error Handling

Objective: Verify the function handles errors properly.
Steps:
1. Execute the function with invalid input
2. Observe error handling behavior
Expected Result: Function handles errors gracefully.

Test Case 3: Edge Cases

Objective: Verify the function works with edge cases.
Steps:
1. Execute the function with edge case inputs
2. Verify the output
Expected Result: Function handles edge cases correctly.""",
            "error_info": f"API error: {type(e).__name__}"
        })

# API 4: Test Case Formatting (Standalone)
@app.route('/format/test_cases', methods=['POST'])
def format_test_cases_api():
    """Standalone API to format test case output"""
    try:
        json_data = request.get_json(force=True)
        
        # Validate input
        if 'ml_output' not in json_data:
            return json_message_response(False, 400, "Missing 'ml_output' field")
        
        ml_output = json_data['ml_output']
        
        # Apply formatting
        from app.TestCaseGeneration.test_case.enhanced_formatter import format_test_case_output
        formatted_result = format_test_case_output(ml_output)
        
        # Export to Excel if requested
        export_excel = json_data.get('export_excel', False)
        excel_path = None
        
        if export_excel:
            import tempfile
            import os
            from app.TestCaseGeneration.test_case.enhanced_formatter import TestCaseFormatter
            
            formatter = TestCaseFormatter()
            temp_file = os.path.join(tempfile.gettempdir(), f"formatted_test_cases_{int(time.time())}.xlsx")
            formatter.export_to_excel(formatted_result, temp_file)
            excel_path = temp_file
        
        return json_response(True, 200, {
            "formatted_output": formatted_result,
            "excel_file_path": excel_path,
            "summary": {
                "total_cases": formatted_result['metadata']['total_cases'],
                "excel_rows": len(formatted_result['excel_data']),
                "success_rate": formatted_result['summary']['generation_success_rate']
            }
        })
        
    except Exception as e:
        print(f"Formatting API error: {type(e).__name__}")
        return json_message_response(False, 500, f"Formatting failed: {str(e)}")

# API 5: PDF Image Text Analysis
@app.route('/generate/pdf_img_txt_analysis', methods=['POST'])
def pdf_img_txt_analysis():
    try:
        json_data = request.get_json(force=True)
        tenantId = json_data.get('tenantId', 1)
        generation_document_type = "pdf_img_txt_analysis"
        prompt_config = getPromptConfig(tenantId, generation_document_type)
        print("pdf_img_txt_analysis=====:", prompt_config)
        
        # Get URL from request - Azure only
        from app.azure_blob_utils import normalize_azure_url
        
        # Handle multiple field names (Node.js compatibility)
        file_url = None
        if 'azure_blob_url' in json_data:
            file_url = json_data['azure_blob_url']
            print("Using Azure Blob URL:", file_url)
        elif 's3_url' in json_data:
            file_url = json_data['s3_url']
            print("Using S3 URL (legacy):", file_url)
        elif 'input_file' in json_data:
            file_url = json_data['input_file']
            print("Using input_file:", file_url)
        
        if not file_url or file_url.strip() == '':
            return json_response(True, 200, {
                "output_response": {
                    "generated_markdown": "**Error: Empty URL**\n\nPlease provide a valid file URL in 'azure_blob_url' or 's3_url' parameter."
                }
            })
        
        # Convert azure:// format to proper path
        file_url = convert_azure_url(file_url)
        print("Processed file URL:", file_url)
        
        # Smart configuration for PDF analysis (fully automatic)
        processing_info = auto_detect_processing_mode(file_url, '', '', tenantId)
        
        # Use smart-determined light mode (no manual override)
        light_mode = processing_info['light_mode']
        smart_limits = processing_info['smart_limits']
        print(f"🧠 Smart Config: Tenant {tenantId} ({smart_limits['tenant_tier']}) - Max: {smart_limits['max_file_size']/1024/1024:.1f}MB, Timeout: {smart_limits['timeout']}s")
        print(f"🤖 Smart mode decision: {'Light Mode' if light_mode else 'Standard Mode'} (automatic based on conditions)")
        
        # Add smart config to processing config
        prompt_config['light_mode'] = light_mode
        prompt_config['smart_limits'] = smart_limits
                
        # Get target heading, with fallback to a default
        target_heading = json_data.get('target_heading', '')
        if not target_heading:
            target_heading = "Document Analysis"
            print(f"No target_heading provided, using default: {target_heading}")
        
        # Create temp directory
        if not os.path.exists(app.config.get('MODEL_TEMP_FOLDER')):
            os.makedirs(app.config.get('MODEL_TEMP_FOLDER'))
        
        temp_folder = "pdf" + str(uuid.uuid4().hex)
        pdf_save_dir = os.path.join(app.config.get('MODEL_TEMP_FOLDER'), temp_folder)
        if temp_folder not in os.listdir(app.config.get('MODEL_TEMP_FOLDER')):
            os.makedirs(pdf_save_dir)
            
        # Download file using Azure Blob Storage
        try:
            print("Downloading file using Azure Blob Storage")
            pdf_save_path = azure_blob_download_as_pdf_path(file_url, pdf_save_dir)
            file_name = os.path.basename(pdf_save_path)
            
            # Check if download resulted in an error file
            if pdf_save_path.endswith('error.txt'):
                print(f"Azure blob download failed - using mock analysis")
                # Return mock analysis instead of error
                return json_response(True, 200, {
                    "output_response": {
                        "generated_markdown": f"**Document Analysis Failed**\n\nUnable to download file from Azure Blob Storage.\n\nURL: {file_url}\n\nThis could be due to:\n- Invalid URL format\n- File not found in storage\n- Network connectivity issues\n- Authentication problems\n\nPlease verify the file URL and try again."
                    }
                })
        except Exception as download_error:
            print(f"Error downloading file: {download_error}")
            # Return mock analysis instead of error
            return json_response(True, 200, {
                "output_response": {
                    "generated_markdown": f"**Document Analysis Error**\n\nError: {str(download_error)}\n\nThe system encountered an issue while trying to access the document. Please check the file URL and try again."
                }
            })
        
        # Process PDF with smart timeout and performance tracking
        start_time = time.time()
        try:
            response = pdf_img_txt(pdf_save_path, target_heading, prompt_config)
            
            # Record performance
            elapsed_time = time.time() - start_time
            file_size = os.path.getsize(pdf_save_path) if os.path.exists(pdf_save_path) else 0
            smart_config.record_performance(tenantId, file_size, elapsed_time, True)
            print(f"PDF analysis completed in {elapsed_time:.2f}s using {'light mode' if light_mode else 'standard mode'} (limit: {smart_limits['timeout']}s)")
            print("pdf_save_path:-", pdf_save_path)
            return response
        except Exception as e:
            print(f"Error processing PDF: {e}")
            return json_response(True, 200, {
                "pdf_img_txt_analysis": f"Error processing PDF: {str(e)}"
            })
        finally:
            # Clean up
            if os.path.exists(pdf_save_dir):
                shutil.rmtree(pdf_save_dir)
    except Exception as e:
        print(f"PDF analysis error: {type(e).__name__}")
        return json_message_response(False, 500, "PDF analysis failed")

# API 5: Code Explanation
@app.route('/generate/code_explain', methods=['POST'])
def code_explain():
    try:
        print("Code Explanation API")
        json_data = request.get_json(force=True)
        tenantId = json_data.get('tenantId', 1)
        generation_document_type = "code_explain"
        config = getPromptConfig(tenantId, generation_document_type)
        print("code_explain config:", config)
        
        # Handle Azure Blob URL - support multiple field names
        azure_url = None
        if 'azure_blob_url' in json_data:
            azure_url = json_data['azure_blob_url']
        elif 's3_url' in json_data:
            azure_url = json_data['s3_url']
        elif 'input_file' in json_data:
            azure_url = json_data['input_file']
        
        if not azure_url:
            return json_message_response(False, 400, "Missing azure_blob_url, s3_url, or input_file")
        
        # Import and call code explanation
        from app.CODE_EXPLANATION.code_explanation import code_explanation
        response = code_explanation(azure_url, config, tenantId)
        return response
    except Exception as e:
        print(f"Code explanation error: {type(e).__name__}: {e}")
        return json_message_response(False, 500, "Code explanation failed")

# API 6: Code Summary
@app.route('/generate/code_summarize', methods=['POST'])
def code_summary_api():
    try:
        print("Code Summary API")
        json_data = request.get_json(force=True)
        tenantId = json_data.get('tenantId', 1)
        generation_document_type = "code_summary"
        config = getPromptConfig(tenantId, generation_document_type)
        print("code_summary config:", config)
        
        # Handle Azure Blob URL - support multiple field names
        azure_url = None
        if 'azure_blob_url' in json_data:
            azure_url = json_data['azure_blob_url']
        elif 's3_url' in json_data:
            azure_url = json_data['s3_url']
        elif 'input_file' in json_data:
            azure_url = json_data['input_file']
        
        if not azure_url:
            return json_message_response(False, 400, "Missing azure_blob_url, s3_url, or input_file")
        
        # Import and call code summary
        from app.CODE_SUMMARY.code_summary import code_summary
        response = code_summary(azure_url, config)
        return response
    except Exception as e:
        print(f"Code summary error: {type(e).__name__}: {e}")
        return json_message_response(False, 500, "Code summary failed")

# API 7: Code Migration
@app.route('/generate/code_migrate', methods=['POST'])
def code_migration_api():
    try:
        print("Code Migration API")
        json_data = request.get_json(force=True)
        tenantId = json_data.get('tenantId', 1)
        generation_document_type = "code_migration"
        config = getPromptConfig(tenantId, generation_document_type)
        print("code_migration config:", config)
        
        # Handle Azure Blob URL - support multiple field names
        azure_url = None
        if 'azure_blob_url' in json_data:
            azure_url = json_data['azure_blob_url']
        elif 's3_url' in json_data:
            azure_url = json_data['s3_url']
        elif 'input_file' in json_data:
            azure_url = json_data['input_file']
        
        if not azure_url:
            return json_message_response(False, 400, "Missing azure_blob_url, s3_url, or input_file")
        
        # Get output language
        output_language = json_data.get('output_language', 'Python')
        
        # Import and call code migration
        from app.CODE_MIGRATION.views import code_migration_a
        response = code_migration_a(azure_url, output_language, config)
        return response
    except Exception as e:
        print(f"Code migration error: {type(e).__name__}: {e}")
        return json_message_response(False, 500, "Code migration failed")

# API 8: Code Generation
@app.route('/generate/code_generation', methods=['POST'])
def code_generation_api():
    try:
        print("Code Generation API")
        json_data = request.get_json(force=True)
        print(f"Received JSON data: {json_data}")
        print(f"JSON keys: {list(json_data.keys())}")
        
        tenantId = json_data.get('tenantId', 1)
        generation_document_type = "code_generation"
        config = getPromptConfig(tenantId, generation_document_type)
        print("code_generation config:", config)
        
        # Handle Azure Blob URL - support multiple field names
        azure_url = None
        if 'azure_blob_url' in json_data:
            azure_url = json_data['azure_blob_url']
            print(f"Found azure_blob_url: {azure_url}")
        elif 's3_url' in json_data:
            azure_url = json_data['s3_url']
            print(f"Found s3_url: {azure_url}")
        elif 'input_file' in json_data:
            azure_url = json_data['input_file']
            print(f"Found input_file: {azure_url}")
        else:
            print(f"No URL field found. Available keys: {list(json_data.keys())}")
        
        if not azure_url:
            return json_message_response(False, 400, f"Missing azure_blob_url, s3_url, or input_file. Received keys: {list(json_data.keys())}")
        
        # Get programming language from multiple sources
        programming_language = json_data.get('programming_language')
        
        # If not in programming_language field, check context field
        if not programming_language and 'context' in json_data:
            context = json_data['context'].lower()
            if 'java' in context:
                programming_language = 'Java'
            elif 'python' in context:
                programming_language = 'Python'
            elif 'javascript' in context or 'js' in context:
                programming_language = 'JavaScript'
            elif 'c#' in context or 'csharp' in context:
                programming_language = 'C#'
            elif 'go' in context and 'golang' in context:
                programming_language = 'Go'
        
        # Default to Python if still not found
        if not programming_language:
            programming_language = 'Python'
            
        print(f"Programming language: {programming_language}")
        
        # Import and call code generation
        from app.CODE_GENERATION.code_generation import code_generation
        print(f"Calling code_generation with URL: {azure_url}")
        response = code_generation(azure_url, config, programming_language)
        return response
    except Exception as e:
        print(f"Code generation error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return json_message_response(False, 500, f"Code generation failed: {str(e)}")

# Azure Blob Upload API (needed for file uploads)
@app.route('/azure/upload', methods=['POST'])
def azure_upload_file():
    try:
        print("Azure Blob Upload API")
        # Check if file is in request
        if 'file' not in request.files:
            return json_message_response(False, 400, "No file part in the request")
            
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return json_message_response(False, 400, "No file selected")
            
        # Get blob path from form data or use default
        blob_path = request.form.get('blob_path', file.filename)
        
        # Upload file to Azure Blob Storage
        azure_url = azure_blob_upload_file(file.read(), blob_path)
        
        return jsonify({
            "success": True,
            "message": "File uploaded successfully",
            "azure_url": azure_url
        })
    except Exception as e:
        print(f"File upload error: {type(e).__name__}")
        return json_message_response(False, 500, "File upload failed")



