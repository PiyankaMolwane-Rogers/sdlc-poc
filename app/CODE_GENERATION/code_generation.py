from flask import jsonify
import os
import logging
import uuid
import time
from app.CODE_GENERATION.utils import extract_document_content
import app.config as commonConfig
from app.azure_blob_utils import azure_blob_download_as_pdf_path, normalize_azure_url
from app import app

class CodeGenerationAPI:
    def __init__(self, input_file, config, programming_language='Python'):
        self.input_file = input_file
        self.config = config
        self.programming_language = programming_language

    def code_generation_api(self):
        logging.info('Generating code from requirements')
        config = self.config
        
        print(f'Processing file from Azure: {self.input_file}')
        azure_url = normalize_azure_url(self.input_file)
        temp_folder = app.config.get('MODEL_TEMP_FOLDER')
        local_file = azure_blob_download_as_pdf_path(azure_url, temp_folder)
        
        # Extract content based on file type
        doc_content = extract_document_content(local_file)
        
        if not doc_content:
            raise ValueError("Failed to extract content from document")
        
        print(f"Extracted content length: {len(doc_content)}")
        
        # Cleanup downloaded file
        if os.path.exists(local_file):
            os.remove(local_file)
        
        # Truncate if too long
        if len(doc_content) > 30000:
            logging.info("Document content is more than 30KB, truncating")
            print(f"⚠️ WARNING: Document truncated from {len(doc_content)} to 30000 chars")
            doc_content = doc_content[:30000]
        
        # Generate code
        generated_code = self.generate_code(config["code_generation_prompt"], doc_content)
        print("Code generation completed")
        
        return generated_code

    def generate_code(self, prompt, doc_content):
        config = self.config
        
        print("="*80)
        print("CODE GENERATION REQUEST")
        print("="*80)
        print(f"Programming Language: {self.programming_language}")
        print(f"Document Content Length: {len(doc_content)} chars")
        print("="*80)
        
        from app.ModelAdapter.azure.views import azure_adapter_view
        
        # Generate in chunks to work around APIM limits
        sections = [
            "models and database schema",
            "user registration and authentication endpoints",
            "shopping cart functionality",
            "search and product endpoints",
            "main application runner"
        ]
        
        full_code = []
        
        for i, section in enumerate(sections, 1):
            section_prompt = f"{prompt}\n\nProgramming Language: {self.programming_language}\n\nGenerate ONLY the {section} section.\n\nRequirements:\n{doc_content}\n\nIMPORTANT: Generate complete, working code for this section only."
            
            print(f"\n[Section {i}/{len(sections)}] Generating: {section}")
            
            try:
                code_section = azure_adapter_view(
                    section_prompt,
                    temp=commonConfig.TEMP,
                    max_tokens=4000,
                    top_p=commonConfig.TOP_P,
                    frequency_penalty=commonConfig.FREQUENCY_PENALTY,
                    presence_penalty=commonConfig.PRESENCE_PENALTY,
                    system_msg=config["SYSTEM_MSG"]
                )
                
                print(f"✅ Section {i} generated: {len(code_section)} chars")
                full_code.append(code_section)
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"⚠️ Error generating section {i}: {e}")
                continue
        
        # Combine all sections
        generated_code = "\n\n".join(full_code)
        
        print("\n" + "="*80)
        print("COMPLETE CODE GENERATED")
        print("="*80)
        print(f"Total Length: {len(generated_code)} chars")
        print(f"Sections: {len(full_code)}")
        print("="*80)
        
        return generated_code

    def generate_response(self):
        generated_code = self.code_generation_api()
        
        print("\n" + "="*80)
        print("FINAL RESPONSE TO CLIENT")
        print("="*80)
        print(f"Generated code length: {len(generated_code)} chars")
        print(f"Generated code word count: ~{len(generated_code.split())} words")
        print("\nFULL GENERATED CODE:")
        print("="*80)
        print(generated_code)
        print("="*80)
        
        response = {'generated_code': generated_code}
        return jsonify({"output_response": response})

def code_generation(input_file, config, programming_language='Python'):
    code_gen = CodeGenerationAPI(input_file, config, programming_language)
    return code_gen.generate_response()
