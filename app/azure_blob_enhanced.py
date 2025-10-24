"""
Enhanced Azure Blob Storage Service with Microsoft Entra ID Authentication
Primary: Entra ID (Recommended for Production)
Fallback: Connection String (Legacy Support)
"""

import os
import logging
from typing import Optional, Union
from azure.storage.blob import BlobServiceClient, BlobClient
from azure.identity import DefaultAzureCredential, ClientSecretCredential, ManagedIdentityCredential
from azure.core.exceptions import AzureError

logger = logging.getLogger(__name__)

class EnhancedBlobService:
    """Enhanced Azure Blob Storage service with multiple authentication methods"""
    
    def __init__(self):
        self.blob_service_client = None
        self.auth_method = None
        self._initialize_client()
    
    def _initialize_client(self) -> None:
        """Initialize blob service client with authentication priority"""
        
        # Method 1: Try Entra ID Authentication (Primary - Recommended)
        try:
            self.blob_service_client = self._create_entra_id_client()
            if self.blob_service_client:
                self.auth_method = "service_principal"
                logger.info("✅ Azure Blob Storage authenticated using Service Principal")
                return
        except Exception as e:
            logger.warning(f"⚠️ Service Principal authentication failed: {e}")
        

        
        # Method 3: Try Managed Identity (For Azure-hosted applications)
        try:
            self.blob_service_client = self._create_managed_identity_client()
            if self.blob_service_client:
                self.auth_method = "managed_identity"
                logger.info("✅ Azure Blob Storage authenticated using Managed Identity")
                return
        except Exception as e:
            logger.warning(f"⚠️ Managed Identity authentication failed: {e}")
        
        raise Exception("❌ Azure Blob Storage Service Principal authentication failed")
    
    def _create_entra_id_client(self) -> Optional[BlobServiceClient]:
        """Create blob client using Service Principal authentication from Key Vault"""
        
        # Get credentials from Key Vault via CONFIG
        from app.config import CONFIG
        blob_creds = CONFIG.get('AZURE_BLOB_CREDS', {})
        
        tenant_id = blob_creds.get('AZURE_BLOB_TENANT_ID')
        client_id = blob_creds.get('AZURE_BLOB_CLIENT_ID')
        client_secret = blob_creds.get('AZURE_BLOB_CLIENT_SECRET')
        storage_account_name = blob_creds.get('AZURE_STORAGE_ACCOUNT_NAME')
        
        logger.info(f"🔑 Using Key Vault credentials - Client ID: {client_id}")
        logger.info(f"🔑 Using Key Vault credentials - Tenant ID: {tenant_id}")
        logger.info(f"🔑 Using Key Vault credentials - Storage Account: {storage_account_name}")
        
        if not storage_account_name:
            logger.error("AZURE_STORAGE_ACCOUNT_NAME not found in Key Vault")
            return None
        
        account_url = f"https://{storage_account_name}.blob.core.windows.net"
        
        # Try different credential types
        credential = None
        
        # Use Blob Service Principal with Client Secret from Key Vault
        if tenant_id and client_id and client_secret:
            logger.info("🔐 Using Blob Service Principal authentication from Key Vault")
            credential = ClientSecretCredential(
                tenant_id=tenant_id,
                client_id=client_id,
                client_secret=client_secret
            )
        else:
            logger.error("❌ Blob Service Principal credentials missing from Key Vault")
            return None
        
        if credential:
            try:
                client = BlobServiceClient(account_url=account_url, credential=credential)
                # Skip account info check - only requires Storage Blob Data permissions
                logger.info(f"🎯 Service Principal authentication successful for account: {storage_account_name}")
                return client
            except Exception as e:
                logger.error(f"❌ Entra ID client creation failed: {e}")
                return None
        
        return None
    

    
    def _create_managed_identity_client(self) -> Optional[BlobServiceClient]:
        """Create blob client using Managed Identity (for Azure-hosted apps)"""
        
        storage_account_name = os.getenv('AZURE_STORAGE_ACCOUNT_NAME')
        if not storage_account_name:
            return None
        
        account_url = f"https://{storage_account_name}.blob.core.windows.net"
        
        try:
            credential = ManagedIdentityCredential()
            client = BlobServiceClient(account_url=account_url, credential=credential)
            # Skip account info check - only requires Storage Blob Data permissions
            logger.info("🎯 Managed Identity authentication successful")
            return client
        except Exception as e:
            logger.error(f"❌ Managed Identity client creation failed: {e}")
            return None
    
    def get_blob_service_client(self) -> BlobServiceClient:
        """Get the authenticated blob service client"""
        if not self.blob_service_client:
            raise Exception("Blob service client not initialized")
        return self.blob_service_client
    
    def get_blob_client(self, container_name: str, blob_name: str) -> BlobClient:
        """Get a blob client for specific blob"""
        return self.blob_service_client.get_blob_client(
            container=container_name, 
            blob=blob_name
        )
    
    def download_blob(self, container_name: str, blob_name: str, local_path: str) -> bool:
        """Download blob to local file"""
        try:
            blob_client = self.get_blob_client(container_name, blob_name)
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            with open(local_path, "wb") as download_file:
                download_file.write(blob_client.download_blob().readall())
            
            logger.info(f"✅ Blob downloaded successfully: {blob_name} → {local_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Blob download failed: {e}")
            return False
    
    def upload_blob(self, container_name: str, blob_name: str, local_path: str, overwrite: bool = True) -> bool:
        """Upload local file to blob"""
        try:
            blob_client = self.get_blob_client(container_name, blob_name)
            
            with open(local_path, "rb") as data:
                blob_client.upload_blob(data, overwrite=overwrite)
            
            logger.info(f"✅ Blob uploaded successfully: {local_path} → {blob_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Blob upload failed: {e}")
            return False
    
    def blob_exists(self, container_name: str, blob_name: str) -> bool:
        """Check if blob exists"""
        try:
            blob_client = self.get_blob_client(container_name, blob_name)
            return blob_client.exists()
        except Exception as e:
            logger.error(f"❌ Blob existence check failed: {e}")
            return False
    
    def list_blobs(self, container_name: str, prefix: str = None) -> list:
        """List blobs in container"""
        try:
            container_client = self.blob_service_client.get_container_client(container_name)
            blobs = container_client.list_blobs(name_starts_with=prefix)
            return [blob.name for blob in blobs]
        except Exception as e:
            logger.error(f"❌ Blob listing failed: {e}")
            return []
    
    def get_auth_info(self) -> dict:
        """Get authentication method information"""
        from app.config import CONFIG
        blob_creds = CONFIG.get('AZURE_BLOB_CREDS', {})
        return {
            "auth_method": self.auth_method,
            "is_authenticated": self.blob_service_client is not None,
            "account_name": blob_creds.get('AZURE_STORAGE_ACCOUNT_NAME'),
            "tenant_id": blob_creds.get('AZURE_BLOB_TENANT_ID'),
            "client_id": blob_creds.get('AZURE_BLOB_CLIENT_ID')
        }
    
    def _get_storage_account_from_keyvault(self) -> Optional[str]:
        """Retrieve storage account name from Azure Key Vault"""
        try:
            from azure.keyvault.secrets import SecretClient
            from azure.identity import ClientSecretCredential
            
            # Get Key Vault configuration
            key_vault_url = os.getenv('AZURE_KEY_VAULT_URL')
            tenant_id = os.getenv('AZURE_TENANT_ID')
            client_id = os.getenv('AZURE_CLIENT_ID')
            client_secret = os.getenv('AZURE_CLIENT_SECRET')
            
            if not all([key_vault_url, tenant_id, client_id, client_secret]):
                logger.warning("Key Vault configuration incomplete")
                return None
            
            # Create credential and Key Vault client
            credential = ClientSecretCredential(
                tenant_id=tenant_id,
                client_id=client_id,
                client_secret=client_secret
            )
            
            secret_client = SecretClient(vault_url=key_vault_url, credential=credential)
            
            # Retrieve storage account name from Key Vault
            secret = secret_client.get_secret("azure-storage-account-name")
            logger.info("🔑 Retrieved storage account name from Key Vault")
            return secret.value
            
        except Exception as e:
            logger.warning(f"Failed to retrieve storage account from Key Vault: {e}")
            return None

# Global instance
enhanced_blob_service = EnhancedBlobService()

# Convenience functions for backward compatibility
def get_blob_service_client() -> BlobServiceClient:
    """Get blob service client (backward compatibility)"""
    return enhanced_blob_service.get_blob_service_client()

def get_enhanced_blob_service() -> EnhancedBlobService:
    """Get the enhanced blob service instance"""
    return enhanced_blob_service