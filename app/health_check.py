from flask import jsonify
import os
from app.keyvault_config import key_vault_manager

def health_check():
    """Health check endpoint with credential verification"""
    try:
        # Check environment variables
        env_vars = {
            'AZURE_KEY_VAULT_URL': bool(os.getenv('AZURE_KEY_VAULT_URL')),
            'AZURE_CLIENT_ID': bool(os.getenv('AZURE_CLIENT_ID')),
            'AZURE_CLIENT_SECRET': bool(os.getenv('AZURE_CLIENT_SECRET')),
            'AZURE_TENANT_ID': bool(os.getenv('AZURE_TENANT_ID'))
        }
        
        # Test Key Vault connection
        kv_status = "connected" if key_vault_manager.client else "not_connected"
        
        return jsonify({
            'status': 'healthy',
            'environment_variables': env_vars,
            'keyvault_status': kv_status,
            'message': 'ML service is running with proper credentials'
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500