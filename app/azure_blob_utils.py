import os
import time
from azure.storage.blob import BlobServiceClient
from app.config import CONFIG
from app import app

def normalize_azure_url(url):
    """Extract blob path from azure:// URL format"""
    print(f"Normalizing URL: {url}")
    
    # Handle list of URLs
    if isinstance(url, list):
        normalized = [normalize_azure_url(u) for u in url]
        print(f"Normalized list: {normalized}")
        return normalized
    
    # Handle single URL
    if isinstance(url, str):
        # Handle azure:// prefix: azure://container/path/to/file
        if url.startswith('azure://'):
            # Remove azure:// prefix
            url_without_prefix = url[8:]
            print(f"After removing azure:// prefix: {url_without_prefix}")
            
            # Split by first slash to separate container from blob path
            if '/' in url_without_prefix:
                container_name, blob_path = url_without_prefix.split('/', 1)
                print(f"Extracted container: {container_name}, blob path: {blob_path}")
                return blob_path
            else:
                # No slash found, treat entire string as blob path
                print(f"No slash found, using entire string as blob path: {url_without_prefix}")
                return url_without_prefix
        return url
    return url

# Azure Blob Storage credentials
azure_creds = CONFIG.get('AZURE_BLOB_CREDS', {})
AZURE_STORAGE_ACCOUNT_NAME = azure_creds.get('AZURE_STORAGE_ACCOUNT_NAME')
AZURE_BLOB_CONTAINER_NAME = azure_creds.get('AZURE_BLOB_CONTAINER_NAME')
AZURE_STORAGE_ACCOUNT_KEY = azure_creds.get('AZURE_STORAGE_ACCOUNT_KEY')
AZURE_STORAGE_CONNECTION_STRING = azure_creds.get('AZURE_STORAGE_CONNECTION_STRING')

# Use environment variables as fallback if not found in config
if not AZURE_STORAGE_ACCOUNT_NAME:
    AZURE_STORAGE_ACCOUNT_NAME = os.getenv("AZURE_STORAGE_ACCOUNT_NAME", "<AZURE_STORAGE_ACCOUNT_NAME>")
    print("Using environment variable for Azure Storage Account Name")

if not AZURE_BLOB_CONTAINER_NAME:
    AZURE_BLOB_CONTAINER_NAME = os.getenv("AZURE_BLOB_CONTAINER_NAME", "<AZURE_BLOB_CONTAINER_NAME>")
    print("Using environment variable for Azure Container Name")
    
if not AZURE_STORAGE_CONNECTION_STRING:
    AZURE_STORAGE_CONNECTION_STRING = f"DefaultEndpointsProtocol=https;AccountName={AZURE_STORAGE_ACCOUNT_NAME};AccountKey={AZURE_STORAGE_ACCOUNT_KEY};EndpointSuffix=core.windows.net"
    print("Using constructed Azure Storage Connection String")

def get_blob_service_client():
    """Get Azure Blob Service Client"""
    try:
        print(f"Creating blob client with account: {AZURE_STORAGE_ACCOUNT_NAME}")
        print(f"Container: {AZURE_BLOB_CONTAINER_NAME}")
        
        if not AZURE_STORAGE_CONNECTION_STRING or AZURE_STORAGE_CONNECTION_STRING == "<AZURE_STORAGE_CONNECTION_STRING>":
            raise ValueError("Azure Storage connection string not configured")
            
        client = BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING)
        print("✓ Azure Blob Service Client created successfully")
        return client
    except Exception as e:
        print(f"✗ Error creating Azure Blob Service Client: {e}")
        print(f"Connection string starts with: {AZURE_STORAGE_CONNECTION_STRING[:50]}...")
        return None

def azure_blob_download_as_pdf_path(blob_url, modeltemppath, file_name=None):
    """Download file from Azure Blob Storage"""
    try:
        # Input validation
        if not blob_url or blob_url == 'NA' or len(str(blob_url)) > 2000:
            raise Exception("Invalid Blob URL provided")
        if not modeltemppath or not os.path.exists(modeltemppath):
            raise Exception("Invalid temp path")
        
        # Normalize URL first to handle azure:// prefix
        blob_url = normalize_azure_url(blob_url)
        
        # Parse Azure Blob URL: https://priyankatestaccount.blob.core.windows.net/testblobcontainer/path/file.ext
        if blob_url.startswith('https://'):
            # Remove https:// and split
            url_parts = blob_url[8:].split('/')
            if len(url_parts) < 3:
                raise ValueError("Invalid Azure Blob URL format - need at least account/container/file")
            
            # Skip storage account and container, get blob path
            blob_path = '/'.join(url_parts[2:])
            print(f"Extracted blob path: {blob_path}")
        else:
            blob_path = blob_url
            print(f"Using direct blob path: {blob_path}")
        
        if not blob_path or blob_path.strip() == "":
            raise ValueError("Empty blob path extracted from URL")
            
        file_name = blob_path.split('/')[-1]
        local_file_path = os.path.join(modeltemppath, file_name)
        
        print("blob_url:", blob_url)
        print("blob_path:", blob_path)
        print("local_file_path:", local_file_path)
        
        # Check if file exists in Azure Blob Storage
        try:
            blob_service_client = get_blob_service_client()
            if not blob_service_client:
                # Create a placeholder file if we can't get a blob service client
                with open(local_file_path, "w") as error_file:
                    error_file.write(f"Error: Could not create Azure Blob Service Client.\n\n")
                    error_file.write(f"Please check your Azure Storage connection string.\n\n")
                    error_file.write(f"URL: {blob_url}\n")
                return local_file_path
                
            blob_client = blob_service_client.get_blob_client(container=AZURE_BLOB_CONTAINER_NAME, blob=blob_path)
            
            try:
                # Try to get blob properties to check if it exists
                properties = blob_client.get_blob_properties()
                print(f"Blob found: {properties.name}, size: {properties.size} bytes")
            except Exception as e:
                print(f"Blob access error: {e}")
                if "BlobNotFound" in str(e) or "ResourceNotFound" in str(e):
                    # Try with a different path structure
                    print(f"Blob not found at {blob_path}, trying alternative paths")
                    # Try multiple alternative paths
                    # Get just the filename
                    file_name = blob_path.split('/')[-1] if '/' in blob_path else blob_path
                    
                    alternative_paths = [
                        file_name,  # Try just the file name
                        f"uploads/{file_name}",  # Try uploads folder
                        f"documents/{file_name}",  # Try documents folder
                        f"files/{file_name}",  # Try files folder
                        blob_path.replace('\\', '/'),  # Fix backslashes
                        blob_path.lstrip('/'),  # Remove leading slash
                    ]
                    
                    for alt_path in alternative_paths:
                        try:
                            print(f"Trying alternative path: {alt_path}")
                            alt_blob_client = blob_service_client.get_blob_client(container=AZURE_BLOB_CONTAINER_NAME, blob=alt_path)
                            alt_blob_client.get_blob_properties()
                            blob_path = alt_path
                            blob_client = alt_blob_client
                            print(f"Found blob at alternative path: {alt_path}")
                            break
                        except Exception as alt_error:
                            print(f"Alternative path {alt_path} failed: {str(alt_error)[:100]}")
                            continue
                    else:  # This runs if no break occurred in the for loop
                        # Create a dummy file with detailed error message
                        error_msg = f"File not found in Azure Blob Storage\n\n"
                        error_msg += f"Container: {AZURE_BLOB_CONTAINER_NAME}\n"
                        error_msg += f"Original URL: {blob_url}\n"
                        error_msg += f"Extracted path: {blob_path}\n"
                        error_msg += f"Tried paths: {', '.join(alternative_paths)}\n\n"
                        error_msg += f"Please verify:\n"
                        error_msg += f"1. File exists in the container\n"
                        error_msg += f"2. Container name is correct\n"
                        error_msg += f"3. Storage account credentials are valid\n"
                        
                        with open(local_file_path, "w") as error_file:
                            error_file.write(error_msg)
                        return local_file_path
                else:
                    raise
            
            # Download the file
            try:
                with open(local_file_path, "wb") as download_file:
                    download_file.write(blob_client.download_blob().readall())
                
                return local_file_path
            except Exception as download_error:
                print(f"Error downloading blob: {download_error}")
                # Create a placeholder file
                with open(local_file_path, "w") as error_file:
                    error_file.write(f"Error downloading file from Azure Blob Storage: {str(download_error)}\n\n")
                    error_file.write(f"URL: {blob_url}\n")
                    error_file.write(f"Blob path: {blob_path}\n")
                return local_file_path
        except Exception as azure_error:
            print(f"Azure blob download error: {azure_error}")
            # Create a dummy file with error message
            error_file_path = os.path.join(modeltemppath, "error.txt")
            with open(error_file_path, "w") as error_file:
                error_file.write(f"Error downloading file from Azure Blob Storage: {str(azure_error)}\n\n")
                error_file.write(f"URL: {blob_url}\n")
                error_file.write(f"Blob path: {blob_path}\n")
                error_file.write(f"Container: {AZURE_BLOB_CONTAINER_NAME}\n")
                error_file.write(f"Storage Account: {AZURE_STORAGE_ACCOUNT_NAME}\n")
            
            # Return the error file path
            return error_file_path
    except Exception as e:
        # Secure error handling - don't expose internal details
        error_file_path = os.path.join(modeltemppath, "error.txt")
        with open(error_file_path, "w") as error_file:
            error_file.write(f"Download failed: {type(e).__name__}\n")
        return error_file_path

def azure_blob_download_usr(blob_url, file_name=None):
    """Download file from Azure Blob Storage"""
    try:
        # Normalize URL first to handle azure:// prefix
        blob_url = normalize_azure_url(blob_url)
        
        # Parse blob URL to get blob path
        if blob_url.startswith('https://'):
            url_parts = blob_url[8:].split('/')
            if len(url_parts) < 3:
                raise Exception("Invalid Azure Blob URL format")
            blob_path = '/'.join(url_parts[2:])
        else:
            blob_path = blob_url
            
        file_name = blob_path.split('/')[-1]
        local_file_path = os.path.join(app.config.get('MODEL_TEMP_FOLDER'), file_name)
        
        # Download from Azure Blob Storage
        blob_service_client = get_blob_service_client()
        blob_client = blob_service_client.get_blob_client(container=AZURE_BLOB_CONTAINER_NAME, blob=blob_path)
        
        with open(local_file_path, "wb") as download_file:
            download_file.write(blob_client.download_blob().readall())
        
        return local_file_path, file_name
    except Exception as e:
        raise Exception(f"Error in Azure Blob Download: {e}")

def azure_blob_download_mm_search_usr(blob_url, pdf_save_path, file_name=None):
    """Download file from Azure Blob Storage"""
    print('\n================= azure_blob_download_mm_search_usr =================')
    try:
        # Normalize URL first to handle azure:// prefix
        blob_url = normalize_azure_url(blob_url)
        
        # Parse blob URL to get blob path
        if blob_url.startswith('https://'):
            url_parts = blob_url[8:].split('/')
            if len(url_parts) < 3:
                raise Exception("Invalid Azure Blob URL format")
            blob_path = '/'.join(url_parts[2:])
        else:
            blob_path = blob_url
            
        file_name = blob_path.split('/')[-1]
        local_file_path = os.path.join(pdf_save_path, file_name)
        
        # Download from Azure Blob Storage
        blob_service_client = get_blob_service_client()
        blob_client = blob_service_client.get_blob_client(container=AZURE_BLOB_CONTAINER_NAME, blob=blob_path)
        
        with open(local_file_path, "wb") as download_file:
            download_file.write(blob_client.download_blob().readall())
        
        return local_file_path, file_name
    except Exception as e:
        raise Exception(f"Error in Azure Blob Download: {e}")

def azure_blob_upload(file_path, file_name, file_format):
    """Upload file to Azure Blob Storage"""
    try:
        # Create blob path
        blob_path = f"{file_format}/output/{file_name}"
        
        # Upload to Azure Blob Storage
        blob_service_client = get_blob_service_client()
        blob_client = blob_service_client.get_blob_client(container=AZURE_BLOB_CONTAINER_NAME, blob=blob_path)
        
        with open(file_path, "rb") as data:
            blob_client.upload_blob(data, overwrite=True)
        
        # Return Azure Blob URL
        azure_url = f"https://{AZURE_STORAGE_ACCOUNT_NAME}.blob.core.windows.net/{AZURE_BLOB_CONTAINER_NAME}/{blob_path}"
        return azure_url
    except Exception as e:
        raise Exception(f"Error in Azure Blob Upload: {e}")

def azure_blob_upload_file(file_data, blob_path):
    """Upload file data to Azure Blob Storage at specified path"""
    try:
        # Upload to Azure Blob Storage
        blob_service_client = get_blob_service_client()
        blob_client = blob_service_client.get_blob_client(container=AZURE_BLOB_CONTAINER_NAME, blob=blob_path)
        
        # Upload the file
        blob_client.upload_blob(file_data, overwrite=True)
        
        # Return Azure Blob URL
        azure_url = f"https://{AZURE_STORAGE_ACCOUNT_NAME}.blob.core.windows.net/{AZURE_BLOB_CONTAINER_NAME}/{blob_path}"
        return azure_url
    except Exception as e:
        raise Exception(f"Error in Azure Blob Upload: {e}")

