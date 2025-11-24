from flask import  jsonify
import os,shutil
from app.CODE_EXPLANATION.utils import (write_directory_structure_to_file,read_and_convert_files_to_string, extract_create_table_statements)
import logging
import time
from app.CODE_EXPLANATION import prompt_config 
import app.config as commonConfig 
import re
import uuid
from app.config import CONFIG
import app
from app import app
from io import BytesIO
from app.azure_blob_utils import azure_blob_download_as_pdf_path, normalize_azure_url

# def read_sql_file11(file_path):
#     with open(file_path, 'r', encoding='utf-8', errors='replace') as file:
#         return file.read()
    
def read_sql_file(filepath):
    """Download and read SQL file from Azure Blob Storage"""
    try:
        # Normalize Azure URL
        filepath = normalize_azure_url(filepath)
        
        # Create temp directory
        if not os.path.exists('app/model_temp'):
            os.makedirs('app/model_temp')
        
        # Download from Azure
        local_path = azure_blob_download_as_pdf_path(filepath, 'app/model_temp')
        
        # Read file
        with open(local_path, 'r', encoding='utf-8', errors='replace') as file:
            content = file.read()
        
        return content, local_path
    except Exception as e:
        print(f"Error reading SQL file from Azure: {e}")
        return None, None

def extract_create_table_statements(sql_content):
    # Updated regex to handle quoted identifiers and multiline column definitions
    create_table_pattern = re.compile(r'CREATE TABLE\s+"?\w+"?\."?\w+"?\s*\(.*?\)\s*;', re.S | re.I)
    matches = create_table_pattern.findall(sql_content)
    
    if not matches:
        print("No matches found for CREATE TABLE statements.")
    
    for match in matches:
        print(f"Extracted CREATE TABLE statement: {match[:100]}...")  # Print the first 100 characters for brevity
    
    return matches

def write_create_table_statements(statements, output_file):
    with open(output_file, 'w', encoding='utf-8') as f:
        for statement in statements:
            f.write(statement[:2000] + '\n\n')
    print(f"CREATE TABLE statements written to {output_file}")

def process_file(file_path):
    failed_files = []
    try:
        with open(file_path, 'r', encoding='utf-8') as input_file:
            content = input_file.read()
        return content, None
    except UnicodeDecodeError:
        failed_files.append(file_path)
        return None, "Failed to decode the file, as it is not saved with UTF-8 encoding."

class CodeExplanationAPI:
    def __init__(self, input_file, config,tenantId):
        self.input_file = input_file  
        self.config = config
        self.tenantId = tenantId

    def code_explanation(self):
        logging.info('Generating code explanation')
        config = self.config
        
        # Download file from Azure Blob Storage
        if self.input_file.endswith('.zip'):
            print('Processing zip file from Azure')
            # Normalize and download zip
            azure_url = normalize_azure_url(self.input_file)
            temp_folder = app.config.get('MODEL_TEMP_FOLDER')
            local_zip = azure_blob_download_as_pdf_path(azure_url, temp_folder)
            
            # Unzip
            import zipfile
            extract_dir = os.path.join(temp_folder, f"extracted_{uuid.uuid4().hex}")
            with zipfile.ZipFile(local_zip, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # Process directory
            doc_content, directory_path = write_directory_structure_to_file(extract_dir, commonConfig.exclude_files)
            if len(doc_content) > 31000:
                logging.info("Zip File content is more than 32KB, truncating to 32KB")
                doc_content = doc_content[:31000]
            zip_path = local_zip
            
        elif not self.input_file.endswith('.zip'):
            print('Processing file from Azure')
            if self.input_file.endswith('.txt'):
                sql_content, sql_file_path = read_sql_file(self.input_file)
                if sql_content:
                    create_table_statements = extract_create_table_statements(sql_content)
                    if len(create_table_statements) == 0:
                        doc_content = sql_content
                        if sql_file_path and os.path.exists(sql_file_path):
                            os.remove(sql_file_path)
                    else:
                        file_name = "create_table_statements_" + str(uuid.uuid4().hex) + ".txt"
                        output_file_path = os.path.join(app.config.get('MODEL_TEMP_FOLDER'), file_name)
                        write_create_table_statements(create_table_statements, output_file_path)
                        doc_content, error = process_file(output_file_path)
                        if sql_file_path and os.path.exists(sql_file_path):
                            os.remove(sql_file_path)
                        if os.path.exists(output_file_path):
                            os.remove(output_file_path)
                        if error:
                            print(error)
                            return error
                else:
                    return "Error reading SQL file"
            else:
                # Download and read code file from Azure
                azure_url = normalize_azure_url(self.input_file)
                temp_folder = app.config.get('MODEL_TEMP_FOLDER')
                local_file = azure_blob_download_as_pdf_path(azure_url, temp_folder)
                
                with open(local_file, 'r', encoding='utf-8', errors='ignore') as f:
                    doc_content = f.read()
                
                # Cleanup
                if os.path.exists(local_file):
                    os.remove(local_file)
        elif isinstance(self.input_file, str):
            print('Using direct string input')
            doc_content = self.input_file

        doc_content = str(doc_content)
        if self.input_file.endswith('.zip'):
            print("File content : ", doc_content)
            text_summary = self.get_text_summary(config["code_summarization"], doc_content)
            print("First Response")
            text_summary3 = self.get_text_summary(config["each_line_explanation"], doc_content)
            print("Fourth Response")
            text_summary_flowchart = text_summary + "\n" + "\n" + text_summary3 + "\n" + doc_content
            text_summary1 = self.get_text_summary(config["flowchart"], text_summary_flowchart)
            print("Sixth Response")
            str_out = text_summary + "\n" + text_summary3 + "\n" + text_summary1
            os.remove(zip_path)
            shutil.rmtree(directory_path)
            return str_out

        elif self.input_file.endswith(('.py', '.cpp', '.java', '.js', '.ts', '.cs', '.rb', '.go', '.rs', '.swift')):
            chunk_size = 30000  # Adjust the chunk size as needed
            chunks = chunk_content(doc_content, chunk_size)
            responses, mermaid_out = process_chunks(chunks, config, self.get_text_summary)
            final_response = "\n".join(responses)
            return final_response + mermaid_out

        elif self.input_file.endswith('.txt'):
            doc_content = str(doc_content)
            chunk_string = ""
            chunk_list = chunk_lines(doc_content)
            text_summary_sql_file = ""
            for chunk_str in chunk_list:
                chunk_str = '\n'.join(chunk_str)
                text_summary_sql = self.get_text_summary(prompt_config.prompt_sql, chunk_str)
                text_summary_chunk = self.get_text_summary_no_ref_doc(prompt_config.Prompt_annotated_script, chunk_str)
                chunk_string += text_summary_chunk
                text_summary_sql_file += text_summary_sql

            # text_summary_flowchart = text_summary_sql_file 
            text_summary_sql_file = text_summary_sql_file[:31000]
            doc_summary = self.get_text_summary_no_ref_doc("Rearrange the file structure in this format for the following text merge headings :" + "\n" + prompt_config.prompt_sql, text_summary_sql_file)
            text_summary5 = self.get_text_summary_no_ref_doc(prompt_config.flowchart, text_summary_sql_file)
            str_out = doc_summary + "\n" + text_summary5
            return str_out

    def get_text_summary(self, prompt, doc_content):
        config = self.config
        user_prompt = config["USER_MSG"].format(
            CONTEXT=doc_content,
            CONTENT_INSTRUCTION=prompt,
            REF_DOC=config["REF_DOC"].format(REF_DOC_CONTENT=config["ref_doc"])
        )
        
        from app.ModelAdapter.azure.views import azure_adapter_view
        resp_t = azure_adapter_view(
            user_prompt,
            temp=commonConfig.TEMP,
            max_tokens=commonConfig.MAX_TOKENS,
            top_p=commonConfig.TOP_P,
            frequency_penalty=commonConfig.FREQUENCY_PENALTY,
            presence_penalty=commonConfig.PRESENCE_PENALTY,
            system_msg=config["SYSTEM_MSG1"]
        )
        return resp_t
    

    def get_text_summary_no_ref_doc(self, prompt, doc_content):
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
            system_msg=config["SYSTEM_MSG1"]
        )
        return resp_t


    def generate_response(self):
        code_explain = self.code_explanation()
        print('code_explain', code_explain)
        response = {'generated_markdown': code_explain}
        return jsonify({"output_response": response})
def code_explanation(input_file,config,tenantId):
    code_exp = CodeExplanationAPI(input_file,config,tenantId)
    return code_exp.generate_response()

def chunk_lines(long_string):
    lines = long_string.split('\n')

    # Calculate the number of lines per chunk
    lines_per_chunk = 5000

    # Create chunks
    chunks = [lines[i:i + lines_per_chunk] for i in range(0, len(lines), lines_per_chunk)]
    # Join each chunk back into a string if needed
    # chunked_strings = ['\n'.join(chunk) for chunk in chunks]
    return chunks

def chunk_content(content, chunk_size):
    """Split content into chunks of specified size."""
    return [content[i:i + chunk_size] for i in range(0, len(content), chunk_size)]

def process_chunks(chunks, config, get_text_summary):
    """Process each chunk and get responses."""
    responses = []
    str_flow_chart = ""
    for chunk in chunks:
        text_summary = get_text_summary(config["code_summarization"], chunk)
        print("First Response")
        text_summary3 = get_text_summary(config["each_line_explanation"], chunk)
        print("Fourth Response")
        text_summary_flowchart = text_summary + "\n" + text_summary3 
        str_flow_chart += text_summary_flowchart
        
        str_out = text_summary + "\n" + text_summary3 
        responses.append(str_out)
    text_summary_mer = get_text_summary(config["flowchart"], str_flow_chart)
    # print("Sixth Response")    
    return responses, text_summary_mer
