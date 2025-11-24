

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


class CodeMigrationAPI:
    def __init__(self, input_file, output_language, config):
        self.input_file = input_file  
        self.output_language = output_language
        self.config = config

    def code_migration_api(self):
        logging.info('Generating code migration')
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
            
            if os.path.exists(local_file):
                os.remove(local_file)
        elif isinstance(self.input_file, str):
            print('Using direct string input')
            doc_content = self.input_file
        doc_content = doc_content[:31000]     
        logging.info("File content: %s", doc_content)
        #print('doc_content', doc_content)
        doc_content = str(doc_content)
        prompt_migration = "Convert the following input code to: " + self.output_language + "\n"
        text_summary = self.get_text_summary(prompt_migration, doc_content)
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
        code_migration_ = self.code_migration_api()
        print('code_summary', code_migration_)
        response = {'generated_markdown': code_migration_}
        return jsonify({"output_response": response})
def code_migration_a(input_file, output_language, config):
    code_migrat = CodeMigrationAPI(input_file, output_language, config)
    return code_migrat.generate_response()

# import openai
# # from app import loggers
# from app.utils import json_message_response, json_response
# from app.config import CONFIG
# import google.generativeai as palm
# import app.fileutil as fileutil
# from app.CODE_MIGRATION.utils import write_directory_structure_to_file 
# import app.CODE_MIGRATION.prompt_config as prompt_config
# import logging

# code_migration_config = CONFIG['CODE_MIGRATION_PALM2']
# palm.configure(api_key=code_migration_config['API_KEY'])

# def rtrim(input_str):
#     # Split the program into lines  
#     lines = input_str.split('\n')  
#     # Right trim each line  
#     trimmed_lines = [line.rstrip() for line in lines]  
#     # Join them back into a single string  
#     trimmed_program = '\n'.join(trimmed_lines)  
#     return trimmed_program 
# def code_migrate_palm2(input_file, code_language):
# 	if input_file.endswith('.zip'):
# 		input_file = fileutil.s3_file_download_as_dir(input_file)
# 		input_file = fileutil.unzip_file(input_file)
# 		doc_content = write_directory_structure_to_file(input_file, prompt_config.exclude_files)
# 		if len(doc_content)> 32768:
# 			logging.info("Zip File content is more than 32KB, truncating to 32KB")              
# 	elif input_file.startswith('s3://techm-sdlc-gen-dev'):  
# 		print('is s3')
# 		doc_content = fileutil.read_file_s3_py_txt(input_file)
# 	elif isinstance(input_file, str):
# 		print('is insistance')
# 		doc_content = input_file
# 	doc_content = doc_content[:20000]    
# 	logging.info("File content: %s", doc_content)
# 	#print('doc_content', doc_content)
# 	input_str = str(doc_content)
# 	# API Parameters
# 	model_name = code_migration_config['MODEL_NAME']
# 	temperature = code_migration_config['TEMPERATURE']
# 	max_tokens = code_migration_config['MAX_TOKENS']
# 	top_p  = code_migration_config['TOP_P']
# 	top_k = code_migration_config['TOP_K']
# 	try:
# 		if code_language:
# 			input_str = """Convert the code from Cobol to """ +code_language + " " + input_str			
# 			response = palm.generate_text(
# 				model=model_name,
# 				prompt=input_str,
# 				temperature=temperature,
# 				top_k=top_k,
# 				top_p=top_p,
# 				# The maximum length of the response
# 				max_output_tokens=int(max_tokens)
# 				)
# 			response = {"generated_markdown" :  response.result}
# 			response = json_response(True, 200, response)
# 			return response
# 	except Exception as e:
# 		print(e)	
# 		# loggers["error"].error(
# 		# 	"Exception occurred in code migration PaLM2 API:- {}".format(e))
# 		return json_message_response(False, 503, "Retry After Sometime")
	
# def code_migrate_gpt35(input_str, code_language):
# 	# Azure API credentials & configuration
# 	# openai.api_key = CONFIG["AZURE_CREDS"]["API_KEY"]
# 	# openai.api_base = CONFIG["AZURE_CREDS"]["API_BASE"]
# 	# openai.api_type = CONFIG["AZURE_CREDS"]["API_TYPE"]
# 	# openai.api_version = CONFIG["AZURE_CREDS"]["API_VERSION"]
# 	# API Parameters
# 	model_name = CONFIG["CODE_MIGRATION_GPT35"]["MODEL_NAME"]
# 	temperature = CONFIG["CODE_MIGRATION_GPT35"]["TEMPERATURE"]
# 	max_tokens = CONFIG["CODE_MIGRATION_GPT35"]["MAX_TOKENS"]
# 	top_p  = CONFIG["CODE_MIGRATION_GPT35"]["TOP_P"]
# 	frequency_penalty = CONFIG["CODE_MIGRATION_GPT35"]["FREQUENCY_PENALTY"]
# 	presence_penalty = CONFIG["CODE_MIGRATION_GPT35"]["PRESENCE_PENALTY"]
# 	try:
# 		if code_language:
# 			clean_prgm = rtrim(input_str)
# 			input_str = "Translate below Code in"+" "+code_language+" "+"programming language \n"+clean_prgm
# 			response = openai.Completion.create(
# 							engine=model_name,
# 							prompt=input_str,
# 							temperature=temperature,
# 							max_tokens=int(max_tokens),
# 							top_p=top_p,
# 							frequency_penalty=frequency_penalty,
# 							presence_penalty=presence_penalty)
# 			response = {"generated_markdown" : str(response['choices'][0]['text'])}
# 			response = json_response(True, 200, response)
# 			return response
# 	except Exception as e:
# 		print(e)	
# 		# loggers["error"].error(
# 		# 	"Exception occurred in code migration GPT3 API:- {}".format(e))
# 		return json_message_response(False, 503, "Retry After Sometime")

