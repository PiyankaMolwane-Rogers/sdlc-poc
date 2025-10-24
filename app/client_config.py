"""
Client Configuration Module
Allows runtime configuration without rebuilding Docker image
"""
import os
import json
from typing import Dict, Any

class ClientConfig:
    def __init__(self, config_path: str = "/config/client_config.json"):
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or environment variables"""
        config = {}
        
        # Try to load from JSON file first
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                print(f"Loaded configuration from {self.config_path}")
            except Exception as e:
                print(f"Error loading config file: {e}")
        
        # Override with environment variables
        env_mappings = {
            'AZURE_OPENAI_API_KEY': 'azure_openai_api_key',
            'AZURE_OPENAI_API_BASE': 'azure_openai_api_base',
            'AZURE_OPENAI_API_ENGINE': 'azure_openai_api_engine',
            'DOC_DB_PASSWORD': 'db_password',
            'DB_HOSTNAME': 'db_hostname',
            'DB_NAME': 'db_name',
            'DB_USER_NAME': 'db_user',
            'AZURE_STORAGE_ACCOUNT_NAME': 'storage_account_name',
            'AZURE_STORAGE_ACCOUNT_KEY': 'storage_account_key',
        }
        
        for env_var, config_key in env_mappings.items():
            if os.getenv(env_var):
                config[config_key] = os.getenv(env_var)
        
        return config
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
    
    def update_config(self, new_config: Dict[str, Any]):
        """Update configuration at runtime"""
        self.config.update(new_config)
        self._save_config()
    
    def _save_config(self):
        """Save current configuration to file"""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")

# Global instance
client_config = ClientConfig()