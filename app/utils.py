import json
import os
import urllib3
from flask import Response
from app import app
from .config import CONFIG
import re
from pypdf import PdfReader 
import fitz  # PyMuPDF
from docx import Document
from bs4 import BeautifulSoup

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Get Azure Blob Storage credentials
azure_creds = CONFIG.get('AZURE_BLOB_CREDS', {})

def json_message_response(status, code, data):
    return Response(
    response = json.dumps({'message':data}),
    status = code
)


def json_response(status, code, data):
    return Response(
    response=json.dumps({'output_response':data}),
    status= code
)

def azure_file_download_standard(url, file_name=None):
    from app.azure_blob_utils import azure_blob_download_usr
    return azure_blob_download_usr(url, file_name)

def azure_file_download_mm_search(url, pdf_save_path, file_name=None):
    from app.azure_blob_utils import azure_blob_download_mm_search_usr
    return azure_blob_download_mm_search_usr(url, pdf_save_path, file_name)

def downloadfile(file_url, modeltemppath, file_name):
    data_file_dir = modeltemppath
    # Download only new files from Azure, if already present in Data folder no action required
    if file_url.split('/')[-1] in os.listdir(data_file_dir):
        return False
    else:
        pdf_save_path, pdf_file_name = azure_file_download_usr(file_url, file_name)
        os.rename(pdf_save_path, os.path.join(data_file_dir, pdf_file_name))
        return True

def pdf_read_extract(pdf_input_path):
    # Function to read the downloaded PDF
    file = os.listdir(pdf_input_path)
    data_extracted = ''
    for i in file:
        file_path = os.path.join(pdf_input_path, i)
        reader = PdfReader(file_path) 
        num_pages = len(reader.pages)
        for page in range(num_pages):
            page_point = reader.pages[page] 
            page_point.extract_text()
            data_extracted += page_point.extract_text()
    return data_extracted

def data_preprocess(input_str):
    # Function data_preprocess
    input_str = re.sub("  +"," ",input_str)
    input_str = re.sub("\\n"," ",input_str)
    return input_str




def azure_file_download_usr(url, file_name=None):
    try:
        # Use Azure Blob Storage
        from app.azure_blob_utils import azure_blob_download_usr
        return azure_blob_download_usr(url, file_name)
    except Exception as e:
        raise Exception(f"Error in File Download: {e}")

def azure_file_download_mm_search_usr(url, pdf_save_path, file_name=None):
    try:
        # Use Azure Blob Storage
        from app.azure_blob_utils import azure_blob_download_mm_search_usr
        return azure_blob_download_mm_search_usr(url, pdf_save_path, file_name)
    except Exception as e:
        raise Exception(f"Error in File Download: {e}")
        

    
def azure_file_download(azure_url, pdf_save_dir, file_name=None):
    try:
        # Use Azure Blob Storage
        from app.azure_blob_utils import azure_blob_download_as_pdf_path
        print("Using Azure Blob Storage for download")
        
        # Fix Azure URL format if needed
        if isinstance(azure_url, str) and not azure_url.startswith('https://') and not azure_url.startswith('/'):
            azure_url = f"/{azure_url}"
            print(f"Fixed Azure URL format: {azure_url}")
            
        # Extract filename if not provided
        if not file_name and isinstance(azure_url, str):
            file_name = azure_url.split('/')[-1]
        
        try:
            pdf_save_path = azure_blob_download_as_pdf_path(azure_url, pdf_save_dir, file_name)
            return pdf_save_path, os.path.basename(pdf_save_path)
        except Exception as azure_error:
            print(f"Azure download failed: {azure_error}, creating placeholder file")
            # Create a placeholder file
            pdf_save_path = os.path.join(pdf_save_dir, file_name or "default.txt")
            with open(pdf_save_path, "w") as f:
                f.write("This is a placeholder file created when Azure download failed.\n")
                f.write(f"Original URL: {azure_url}\n")
                f.write(f"Error: {str(azure_error)}\n")
            return pdf_save_path, os.path.basename(pdf_save_path)
    except Exception as e:
        print(f"Error in azure_file_download: {e}")
        # Create a dummy file with error message
        error_file_path = os.path.join(pdf_save_dir, "error.txt")
        with open(error_file_path, "w") as error_file:
            error_file.write(f"Error downloading file: {str(e)}\n\n")
            error_file.write(f"URL: {azure_url}\n")
        
        # Return the error file path
        return error_file_path, "error.txt"   


    


def extract_paragraph_based_on_heading(file_path):
    try:
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return [{'heading': 'Error', 'paragraphs': ['File not found']}]
            
        if file_path.endswith('.pdf'):
            return extract_from_pdf(file_path)
        elif file_path.endswith('.docx'):
            return extract_from_word(file_path)
        elif file_path.endswith('.xlsx'):
            return extract_from_excel(file_path)
        else:
            print(f"Unsupported file type: {file_path}")
            # Try to read as text
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            return [{'heading': 'Content', 'paragraphs': [content]}]
    except Exception as e:
        print(f"Error extracting paragraphs: {e}")
        return [{'heading': 'Error', 'paragraphs': ['Unable to extract content from file']}]



def extract_from_pdf(file_path):
    try:
        doc = fitz.Document(file_path)
        sections = []
        current_heading = "Introduction"  # Default heading
        current_paragraphs = []  # List to accumulate paragraphs under the current heading
        current_paragraph = ""  # Accumulate text for the current paragraph

        for page in doc:
            try:
                # Fix: Add null check for page.get_text("dict")
                page_dict = page.get_text("dict")
                if not page_dict or "blocks" not in page_dict:
                    # Fallback to simple text extraction
                    text = page.get_text()
                    if text.strip():
                        current_paragraph += " " + text
                    continue
                    
                blocks = page_dict["blocks"]
                for b in blocks:
                    if b.get('type') == 0:  # Text block
                        for line in b.get("lines", []):
                            for span in line.get("spans", []):
                                text = span.get("text", "")
                                size = span.get("size", 10)
                                # Assuming headings are larger than size 12
                                if size > 12:
                                    # Save the current paragraph before starting a new heading
                                    if current_paragraph:
                                        current_paragraphs.append(current_paragraph.strip())
                                        current_paragraph = ""
                                    # Save the previous section before starting a new heading
                                    if current_paragraphs:
                                        sections.append({"heading": current_heading, "paragraphs": current_paragraphs})
                                        current_paragraphs = []
                                    current_heading = text.strip()
                                else:
                                    # Accumulate text in the current paragraph
                                    current_paragraph += " " + text
                        # Check if the block ends and there is accumulated paragraph text
                        if current_paragraph:
                            current_paragraphs.append(current_paragraph.strip())
                            current_paragraph = ""
            except Exception as e:
                print(f"Error processing page: {e}")
                # Fallback to simple text extraction for this page
                try:
                    text = page.get_text()
                    if text.strip():
                        current_paragraph += " " + text
                except:
                    pass
                continue

        # Add the last section if there are accumulated paragraphs
        if current_paragraphs:
            sections.append({"heading": current_heading, "paragraphs": current_paragraphs})

        # If no sections were extracted, create a default section with the entire text
        if not sections:
            print("No sections extracted, creating default section")
            text = ""
            for page in doc:
                try:
                    text += page.get_text()
                except:
                    pass
            sections = [{"heading": "Content", "paragraphs": [text]}]

        return sections
    except Exception as e:
        print(f"Error extracting from PDF: {e}")
        # Return a minimal valid structure
        return [{"heading": "Error", "paragraphs": ["Unable to process PDF file"]}]



def extract_from_word(file_path):
    doc = Document(file_path)
    sections = []
    current_section = None

    for para in doc.paragraphs:
        # Check if para.style is not None before accessing its name
        if para.style and para.style.name.startswith('Heading'):
            if current_section:
                sections.append(current_section)
            current_section = {'heading': para.text, 'paragraphs': []}
        elif current_section is not None:
            current_section['paragraphs'].append(para.text)
        else:
            # Handle paragraphs before any heading
            if not sections:
                sections.append({'heading': 'Introduction', 'paragraphs': []})
                current_section = sections[0]
            current_section['paragraphs'].append(para.text)

    # Add the last section if it exists
    if current_section:
        sections.append(current_section)
    return sections

def extract_from_excel(file_path):
    import pandas as pd
    df = pd.read_excel(file_path)
    sections = []
    
    # Assume first column contains headings/subjects and second contains descriptions
    if len(df.columns) >= 2:
        for index, row in df.iterrows():
            heading = str(row.iloc[0]) if pd.notna(row.iloc[0]) else f"Row {index + 1}"
            content = str(row.iloc[1]) if pd.notna(row.iloc[1]) else ""
            if content:
                sections.append({
                    'heading': heading,
                    'paragraphs': [content]
                })
    return sections
