"""Configuration loader with Key Vault fallback to .env"""

import os
from dotenv import load_dotenv
from azure.keyvault.secrets import SecretClient
from azure.identity import ClientSecretCredential

class ConfigLoader:
    def __init__(self):
        load_dotenv()
        self.use_keyvault = False
        self.client = None
        self._init_keyvault()
    
    def _init_keyvault(self):
        """Initialize Key Vault client if credentials are available"""
        vault_url = os.getenv('AZURE_KEY_VAULT_URL')
        client_id = os.getenv('AZURE_CLIENT_ID')
        client_secret = os.getenv('AZURE_CLIENT_SECRET')
        tenant_id = os.getenv('AZURE_TENANT_ID')
        
        if all([vault_url, client_id, client_secret, tenant_id]):
            try:
                credential = ClientSecretCredential(tenant_id, client_id, client_secret)
                self.client = SecretClient(vault_url=vault_url, credential=credential)
                # Test connection
                list(self.client.list_properties_of_secrets())
                self.use_keyvault = True
                print("[INFO] Using Azure Key Vault for secrets")
            except Exception:
                print("[INFO] Key Vault unavailable, using .env fallback")
    
    def get_secret(self, key):
        """Get secret from Key Vault or .env file"""
        if self.use_keyvault and self.client:
            try:
                return self.client.get_secret(key).value
            except Exception:
                pass
        return os.getenv(key)

# Global config instance
config = ConfigLoader()