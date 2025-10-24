"""
Azure Key Vault Configuration Module
Handles secure credential retrieval from Azure Key Vault
"""

import os
from azure.keyvault.secrets import SecretClient
from azure.identity import ClientSecretCredential, DefaultAzureCredential
import logging

logger = logging.getLogger(__name__)

class KeyVaultManager:
    def __init__(self):
        self.client = None
        self.cache = {}
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Key Vault client with proper authentication"""
        try:
            vault_url = os.getenv("AZURE_KEY_VAULT_URL")
            if not vault_url:
                logger.warning("AZURE_KEY_VAULT_URL not found")
                return
            
            # Try Service Principal authentication first
            client_id = os.getenv("AZURE_CLIENT_ID")
            client_secret = os.getenv("AZURE_CLIENT_SECRET")
            tenant_id = os.getenv("AZURE_TENANT_ID")
            
            if client_id and client_secret and tenant_id:
                credential = ClientSecretCredential(
                    tenant_id=tenant_id,
                    client_id=client_id,
                    client_secret=client_secret
                )
                logger.info("Using Service Principal authentication")
            else:
                # Fallback to Default Azure Credential (for Managed Identity, Azure CLI)
                credential = DefaultAzureCredential()
                logger.info("Using Default Azure Credential")
            
            self.client = SecretClient(vault_url=vault_url, credential=credential)
            
            # Test connection
            # self._test_connection()
            logger.info("✅ Key Vault client initialized successfully (connection will be tested on first use)")
            
        except Exception as e:
            logger.error(f"❌ Key Vault initialization failed: {e}")
            self.client = None
    
    def _test_connection(self):
        """Test Key Vault connection"""
        if self.client:
            try:
                # Try to list secrets (just to test connection)
                list(self.client.list_properties_of_secrets())
            except Exception as e:
                logger.warning(f"Key Vault connection test failed: {e}")
                raise
    
    def get_secret(self, secret_name, default=None):
        """Get secret from Key Vault with caching"""
        if not self.client:
            return default
        
        # Check cache first
        if secret_name in self.cache:
            return self.cache[secret_name]
        
        try:
            # Convert env var name to Key Vault format (replace _ with -)
            kv_secret_name = secret_name.replace("_", "-")
            
            secret = self.client.get_secret(kv_secret_name)
            value = secret.value
            
            # Cache the value
            self.cache[secret_name] = value
            logger.info(f"✓ Retrieved secret: {secret_name}")
            return value
            
        except Exception as e:
            logger.warning(f"Failed to get secret {secret_name}: {e}")
            return default

# Global Key Vault manager instance
key_vault_manager = KeyVaultManager()

def get_config_value_from_keyvault(key, default=""):
    """Get configuration value from Key Vault"""
    return key_vault_manager.get_secret(key, default)