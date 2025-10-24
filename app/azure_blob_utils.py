import os
import time
from azure.storage.blob import BlobServiceClient
from app.config import CONFIG
from app import app
from app.logger_config import app_logger, log_function_entry, log_function_exit, log_error

def normalize_azure_url(url):
    """Extract blob path from azure:// URL format"""
    app_logger.debug(f"Normalizing URL: {url}")
    log_function_entry("normalize_azure_url", url=str(url)[:100])
    
    # Handle list of URLs
    if isinstance(url, list):
        normalized = [normalize_azure_url(u) for u in url]
        app_logger.debug(f"Normalized list: {normalized}")
        log_function_exit("normalize_azure_url", result="list")
        return normalized
    
    # Handle single URL
    if isinstance(url, str):
        # Handle azure:// prefix: azure://container/path/to/file
        if url.startswith('azure://'):
            # Remove azure:// prefix
            url_without_prefix = url[8:]
            app_logger.debug(f"After removing azure:// prefix: {url_without_prefix}")
            
            # Split by first slash to separate container from blob path
            if '/' in url_without_prefix:
                container_name, blob_path = url_without_prefix.split('/', 1)
                app_logger.debug(f"Extracted container: {container_name}, blob path: {blob_path}")
                log_function_exit("normalize_azure_url", result="blob_path")
                return blob_path
            else:
                # No slash found, treat entire string as blob path
                app_logger.debug(f"No slash found, using entire string as blob path: {url_without_prefix}")
                log_function_exit("normalize_azure_url", result="full_path")
                return url_without_prefix
        log_function_exit("normalize_azure_url", result="unchanged")
        return url
    log_function_exit("normalize_azure_url", result="unchanged")
    return url

# Azure Blob Storage credentials - Service Principal
azure_creds = CONFIG.get('AZURE_BLOB_CREDS', {})
AZURE_STORAGE_ACCOUNT_NAME = azure_creds.get('AZURE_STORAGE_ACCOUNT_NAME')
AZURE_BLOB_CONTAINER_NAME = azure_creds.get('AZURE_BLOB_CONTAINER_NAME')
AZURE_BLOB_CLIENT_ID = azure_creds.get('AZURE_BLOB_CLIENT_ID')
AZURE_BLOB_CLIENT_SECRET = azure_creds.get('AZURE_BLOB_CLIENT_SECRET')
AZURE_BLOB_TENANT_ID = azure_creds.get('AZURE_BLOB_TENANT_ID')

# Use environment variables as fallback if not found in config
if not AZURE_STORAGE_ACCOUNT_NAME:
    AZURE_STORAGE_ACCOUNT_NAME = os.getenv("AZURE_STORAGE_ACCOUNT_NAME", "<AZURE_STORAGE_ACCOUNT_NAME>")
    print("Using environment variable for Azure Storage Account Name")

if not AZURE_BLOB_CONTAINER_NAME:
    AZURE_BLOB_CONTAINER_NAME = os.getenv("AZURE_BLOB_CONTAINER_NAME", "<AZURE_BLOB_CONTAINER_NAME>")
    print("Using environment variable for Azure Container Name")

if not AZURE_BLOB_CLIENT_ID:
    AZURE_BLOB_CLIENT_ID = os.getenv("AZURE_BLOB_CLIENT_ID")
    print("Using environment variable for Azure Blob Client ID")

if not AZURE_BLOB_CLIENT_SECRET:
    AZURE_BLOB_CLIENT_SECRET = os.getenv("AZURE_BLOB_CLIENT_SECRET")
    print("Using environment variable for Azure Blob Client Secret")

if not AZURE_BLOB_TENANT_ID:
    AZURE_BLOB_TENANT_ID = os.getenv("AZURE_BLOB_TENANT_ID")
    print("Using environment variable for Azure Blob Tenant ID")

def get_blob_service_client():
    """Get Azure Blob Service Client with Enhanced Authentication"""
    try:
        log_function_entry("get_blob_service_client")
        
        # Try Enhanced Blob Service (Entra ID + Connection String fallback)
        try:
            from app.azure_blob_enhanced import get_enhanced_blob_service
            enhanced_service = get_enhanced_blob_service()
            client = enhanced_service.get_blob_service_client()
            
            # Log authentication method used
            auth_info = enhanced_service.get_auth_info()
            app_logger.info(f"✅ Authentication Method: {auth_info['auth_method']}")
            app_logger.info(f"📊 Account: {auth_info['account_name']}")
            
            if auth_info['auth_method'] == 'service_principal':
                app_logger.info("🔐 Using Service Principal (Recommended)")

            elif auth_info['auth_method'] == 'managed_identity':
                app_logger.info("🆔 Using Managed Identity")
            
            log_function_exit("get_blob_service_client", result="enhanced_success")
            return client
            
        except ImportError:
            app_logger.warning("⚠️ Enhanced blob service not available, using legacy method")
        except Exception as enhanced_error:
            app_logger.warning(f"⚠️ Enhanced authentication failed: {enhanced_error}")
        
        # Service Principal authentication failed
        app_logger.error("Service Principal authentication failed")
        app_logger.info(f"Account: {AZURE_STORAGE_ACCOUNT_NAME}")
        app_logger.info(f"Container: {AZURE_BLOB_CONTAINER_NAME}")
        
        raise ValueError("Azure Blob Service Principal authentication not configured properly")
        
    except Exception as e:
        log_error("get_blob_service_client", e)
        app_logger.error(f"❌ Error creating Azure Blob Service Client: {e}")
        app_logger.debug(f"Connection string starts with: {AZURE_STORAGE_CONNECTION_STRING[:50]}...")
        return None

def azure_blob_download_as_pdf_path(blob_url, modeltemppath, file_name=None):
    """Download file from Azure Blob Storage"""
    try:
        log_function_entry("azure_blob_download_as_pdf_path", 
                          blob_url=str(blob_url)[:100], 
                          modeltemppath=modeltemppath)
        app_logger.info(f"Starting Azure blob download: {blob_url}")
        # Input validation
        if not blob_url or blob_url == 'NA' or len(str(blob_url)) > 2000:
            app_logger.error("Invalid Blob URL provided")
            raise Exception("Invalid Blob URL provided")
        if not modeltemppath or not os.path.exists(modeltemppath):
            app_logger.error(f"Invalid temp path: {modeltemppath}")
            raise Exception("Invalid temp path")
        
        app_logger.info("Input validation passed")
        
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
            app_logger.info(f"Extracted blob path: {blob_path}")
        else:
            blob_path = blob_url
            app_logger.info(f"Using direct blob path: {blob_path}")
        
        if not blob_path or blob_path.strip() == "":
            raise ValueError("Empty blob path extracted from URL")
            
        file_name = blob_path.split('/')[-1]
        local_file_path = os.path.join(modeltemppath, file_name)
        
        app_logger.info(f"blob_url: {blob_url}")
        app_logger.info(f"blob_path: {blob_path}")
        app_logger.info(f"local_file_path: {local_file_path}")
        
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
                app_logger.info(f"Blob found: {properties.name}, size: {properties.size} bytes")
            except Exception as e:
                app_logger.error(f"Blob access error: {e}")
                if "BlobNotFound" in str(e) or "ResourceNotFound" in str(e):
                    # Try with a different path structure
                    app_logger.warning(f"Blob not found at {blob_path}, trying alternative paths")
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
                            app_logger.debug(f"Trying alternative path: {alt_path}")
                            alt_blob_client = blob_service_client.get_blob_client(container=AZURE_BLOB_CONTAINER_NAME, blob=alt_path)
                            alt_blob_client.get_blob_properties()
                            blob_path = alt_path
                            blob_client = alt_blob_client
                            app_logger.info(f"Found blob at alternative path: {alt_path}")
                            break
                        except Exception as alt_error:
                            app_logger.debug(f"Alternative path {alt_path} failed: {str(alt_error)[:100]}")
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
                        
                        app_logger.error("All alternative paths failed, creating error file")
                        with open(local_file_path, "w") as error_file:
                            error_file.write(error_msg)
                        log_function_exit("azure_blob_download_as_pdf_path", result="error_file")
                        return local_file_path
                else:
                    raise
            
            # Download the file
            try:
                app_logger.info("Starting blob download...")
                with open(local_file_path, "wb") as download_file:
                    download_file.write(blob_client.download_blob().readall())
                
                app_logger.info(f"Blob downloaded successfully to: {local_file_path}")
                log_function_exit("azure_blob_download_as_pdf_path", result="success")
                return local_file_path
            except Exception as download_error:
                log_error("azure_blob_download_as_pdf_path", download_error)
                app_logger.error(f"Error downloading blob: {download_error}")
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

def get_blob_size(blob_url):
    """Get the size of a blob from Azure Blob Storage"""
    try:
        # Normalize URL first to handle azure:// prefix
        blob_url = normalize_azure_url(blob_url)
        
        # Parse blob URL to get blob path
        if blob_url.startswith('https://'):
            url_parts = blob_url[8:].split('/')
            if len(url_parts) < 3:
                return 0
            blob_path = '/'.join(url_parts[2:])
        else:
            blob_path = blob_url
        
        # Get blob properties
        blob_service_client = get_blob_service_client()
        if not blob_service_client:
            return 0
            
        blob_client = blob_service_client.get_blob_client(container=AZURE_BLOB_CONTAINER_NAME, blob=blob_path)
        properties = blob_client.get_blob_properties()
        
        return properties.size
    except Exception as e:
        print(f"Error getting blob size: {e}")
        return 0