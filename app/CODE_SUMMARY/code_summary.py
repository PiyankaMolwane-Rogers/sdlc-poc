
from flask import  jsonify
import os, shutil
from app.CODE_SUMMARY.utils import write_directory_structure_to_file, read_and_convert_files_to_string
import logging
import time
import app.CODE_SUMMARY.prompt_config as prompt_config
import app.config as commonConfig
import uuid
from app.azure_blob_utils import azure_blob_download_as_pdf_path, normalize_azure_url
from app import app 


class CodeSummaryAPI:
    def __init__(self, input_file, config):
        self.input_file = input_file  
        self.config = config

    def code_summary_api(self):
        logging.info('Generating code summary')
        config = self.config
        if self.input_file.endswith('.zip'):
            print('Processing zip file from Azure')
            azure_url = normalize_azure_url(self.input_file)
            temp_folder = app.config.get('MODEL_TEMP_FOLDER')
            local_zip = azure_blob_download_as_pdf_path(azure_url, temp_folder)
            
            import zipfile
            extract_dir = os.path.join(temp_folder, f"extracted_{uuid.uuid4().hex}")
            with zipfile.ZipFile(local_zip, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            doc_content, directory_path = write_directory_structure_to_file(extract_dir, commonConfig.exclude_files)
            if len(doc_content) > 32768:
                logging.info("Zip File content is more than 32KB, truncating to 32KB")
            zip_path = local_zip
        elif not self.input_file.endswith('.zip'):  
            print('Processing file from Azure')
            azure_url = normalize_azure_url(self.input_file)
            temp_folder = app.config.get('MODEL_TEMP_FOLDER')
            local_file = azure_blob_download_as_pdf_path(azure_url, temp_folder)
            
            with open(local_file, 'r', encoding='utf-8', errors='ignore') as f:
                doc_content = f.read()
            print("doc_content length:", len(doc_content))
            
            if os.path.exists(local_file):
                os.remove(local_file)
        elif isinstance(self.input_file, str):
            print('Using direct string input')
            doc_content = self.input_file
        doc_content = doc_content[:31000]    
        logging.info("File content: %s", doc_content)
        print('doc_content', doc_content)
        doc_content = str(doc_content)
        text_summary = self.get_text_summary(config["code_summarization"], doc_content)
        print("First Response")
        
        str_out = text_summary 
        if self.input_file.endswith('.zip'):
            os.remove(zip_path)    
            shutil.rmtree(directory_path) 
        return str_out

    def get_text_summary(self, prompt, doc_content):
        config = self.config
        user_prompt = prompt + doc_content
        
        from app.ModelAdapter.azure.views import azure_adapter_view
        resp_t = azure_adapter_view(
            user_prompt,
            temp=commonConfig.TEMP,
            max_tokens=commonConfig.MAX_TOKENS,
            top_p=commonConfig.TOP_P,
            frequency_penalty=commonConfig.FREQUENCY_PENALTY,
            presence_penalty=commonConfig.PRESENCE_PENALTY,
            system_msg=config["SYSTEM_MSG"]
        )
        return resp_t

    def generate_response(self):
        code_summary = self.code_summary_api()
        print('code_summary', code_summary)
        response = {'generated_markdown': code_summary}
        return jsonify({"output_response": response})
def code_summary(input_file, config):
    code_exp = CodeSummaryAPI(input_file, config)
    return code_exp.generate_response()
