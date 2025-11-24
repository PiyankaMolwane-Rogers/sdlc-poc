from flask import  jsonify
import openai
import os,shutil
from app.CODE_EXPLANATION.utils import (write_directory_structure_to_file,read_and_convert_files_to_string, extract_create_table_statements)
import logging
import time
from app.CODE_EXPLANATION import prompt_config 
import app.fileutil as fileutil
import app.config as commonConfig 
import re
import uuid
from app.config import CONFIG
import boto3
from boto3.session import Session
import app
from app import app
from io import BytesIO

s3_creds = CONFIG['S3_CREDS']
AWS_ACCESS_KEY_ID = s3_creds['S3_ACCESS']
AWS_SECRET_ACCESS_KEY = s3_creds['S3_SECRET']
bucket = s3_creds['BUCKET_NAME']
Instance = "s3"

def read_sql_file(filepath):
    # Support both S3 and local file paths for .sql and .txt
    if filepath.startswith("s3://"):
        session = Session(aws_access_key_id=AWS_ACCESS_KEY_ID,
                          aws_secret_access_key=AWS_SECRET_ACCESS_KEY)
        s3 = session.resource(Instance)
        my_bucket = s3.Bucket(bucket)
        s3_key = filepath.replace("s3://" + bucket + "/", "")
        if not os.path.exists('app/model_temp'):
            os.makedirs('app/model_temp')
        file_ext = os.path.splitext(s3_key)[-1].lower()
        file_name = "sql_input_" + str(uuid.uuid4().hex) + file_ext
        output_file_path = os.path.join('app/model_temp', file_name)
        my_bucket.download_file(s3_key, output_file_path)
        with open(output_file_path, 'r', encoding='utf-8', errors='replace') as file:
            return file.read(), output_file_path
    else:
        # Local file (for direct .sql/.txt upload)
        with open(filepath, 'r', encoding='utf-8', errors='replace') as file:
            return file.read(), filepath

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
        if self.input_file.endswith('.zip'):
            print('In zip file')
            input_file = fileutil.s3_file_download_as_dir(self.input_file)
            print("Unzipping zip file")
            input_file, zip_path = fileutil.unzip_file(input_file)
            print("writing directory to file")
            doc_content, directory_path = write_directory_structure_to_file(input_file, commonConfig.exclude_files)
            if len(doc_content) > 31000:
                logging.info("Zip File content is more than 32KB, truncating to 32KB")
                doc_content = doc_content[:31000]
        elif not self.input_file.endswith('.zip'):
            print('is s3 file')
            # Support both .txt and .sql file extensions for SQL reading
            if self.input_file.endswith('.txt') or self.input_file.endswith('.sql'):
                sql_content, sql_file_path = read_sql_file(self.input_file)
                create_table_statements = extract_create_table_statements(sql_content)
                if len(create_table_statements) == 0:
                    doc_content = fileutil.read_file_s3_py_txt(self.input_file)
                    if os.path.exists(sql_file_path):
                        os.remove(sql_file_path)
                else:
                    file_name = "create_table_statements_" + str(uuid.uuid4().hex) + ".txt"
                    output_file_path = os.path.join(app.config.get('MODEL_TEMP_FOLDER'), file_name)
                    write_create_table_statements(create_table_statements, output_file_path)
                    doc_content, error = process_file(output_file_path)
                    if os.path.exists(sql_file_path):
                        os.remove(sql_file_path)
                    if os.path.exists(output_file_path):
                        os.remove(output_file_path)
                    if error:
                        print(error)
                        return error
            else:
                doc_content = fileutil.read_file_s3_py_txt(self.input_file)
        elif isinstance(self.input_file, str):
            print('is insistance')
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
        messages_prompt = [
            {"role": "system", "content": config["SYSTEM_MSG1"]},
            {"role": "user", "content": config["USER_MSG"].format(
                    CONTEXT=doc_content,
                    CONTENT_INSTRUCTION=prompt,
                    REF_DOC=(
                        config["REF_DOC"].format(
                            REF_DOC_CONTENT=config["ref_doc"]
                        ),
                    ),
                ),}
        ]
        retries = 0
        global resp_t, resp
        while retries < 3:
            try:
                resp = openai.ChatCompletion.create(
                    engine=os.getenv("AZURE_OPENAI_API_ENGINE"),
                    messages=messages_prompt,
                    temperature=commonConfig.TEMP,
                    max_tokens=commonConfig.MAX_TOKENS,
                    top_p=commonConfig.TOP_P,
                    frequency_penalty=commonConfig.FREQUENCY_PENALTY,
                    presence_penalty=commonConfig.PRESENCE_PENALTY,
                    stop=None,
                )
                retries = 3
            except openai.error.RateLimitError as e:
                retries += 1
                print(f"loop {retries} failed.")
                print(f"Encountered - {e}")
                print(f"We will retry after 61sec...")
                if retries < 3:
                    time.sleep(20)
            except Exception as e:
                error = {"error": f"Error - {str(e)}"}
                print(f"\nerror:\n{error}\n")
                retries = 3
        resp_t = resp.choices[0].message.content        
        return resp_t
    

    def get_text_summary_no_ref_doc(self, prompt, doc_content):
        config = self.config
        messages_prompt = [
            {"role": "system", "content": config["SYSTEM_MSG1"]},
            {"role": "user", "content": prompt + doc_content}
        ]
        retries = 0
        global resp_t, resp
        while retries < 3:
            try:
                resp = openai.ChatCompletion.create(
                    engine=os.getenv("AZURE_OPENAI_API_ENGINE"),
                    messages=messages_prompt,
                    temperature=commonConfig.TEMP,
                    max_tokens=commonConfig.MAX_TOKENS,
                    top_p=commonConfig.TOP_P,
                    frequency_penalty=commonConfig.FREQUENCY_PENALTY,
                    presence_penalty=commonConfig.PRESENCE_PENALTY,
                    stop=None,
                )
                retries = 3
            except openai.error.RateLimitError as e:
                retries += 1
                print(f"loop {retries} failed.")
                print(f"Encountered - {e}")
                print(f"We will retry after 61sec...")
                if retries < 3:
                    time.sleep(61)
            except Exception as e:
                error = {"error": f"Error - {str(e)}"}
                print(f"\nerror:\n{error}\n")
                retries = 3
        resp_t = resp.choices[0].message.content        
        return resp_t


    def generate_response(self):
        code_explain = self.code_explanation()
        print('code_explain', code_explain)
        response = {'generated_markdown': code_explain}
        return jsonify({"output_response": response})
def code_explanation_hsbc(input_file,config,tenantId):
    code_exp = CodeExplanationAPI(input_file,config,tenantId)
    return code_exp.generate_response()

def chunk_lines(long_string):
    lines = long_string.split('\n')

    # Calculate the number of lines per chunk
    lines_per_chunk = 30000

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
