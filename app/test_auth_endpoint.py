"""
🔧 Azure Authentication Test API Endpoint
Add this to your Flask app to test authentication via API
"""

from flask import Blueprint, jsonify
import os
import traceback

# Create blueprint for auth testing
auth_test_bp = Blueprint('auth_test', __name__)

@auth_test_bp.route('/test/azure-auth', methods=['GET'])
def test_azure_authentication():
    """Test Azure authentication and return status"""
    
    results = {
        "timestamp": None,
        "environment_check": {},
        "key_vault_test": {},
        "blob_storage_test": {},
        "legacy_api_test": {},
        "overall_status": "unknown"
    }
    
    try:
        import datetime
        results["timestamp"] = datetime.datetime.now().isoformat()
        
        # Test 1: Environment Variables
        print("🔍 Testing environment variables...")
        required_vars = ['AZURE_TENANT_ID', 'AZURE_CLIENT_ID', 'AZURE_CLIENT_SECRET', 'AZURE_KEY_VAULT_URL']
        env_status = {}
        
        for var in required_vars:
            value = os.getenv(var)
            env_status[var] = {
                "present": bool(value),
                "value_preview": value[:10] + "..." if value else None
            }
        
        results["environment_check"] = {
            "status": "success" if all(env_status[var]["present"] for var in required_vars) else "failed",
            "variables": env_status
        }
        
        # Test 2: Key Vault Access
        print("🔑 Testing Key Vault access...")
        try:
            from azure.keyvault.secrets import SecretClient
            from azure.identity import ClientSecretCredential
            
            credential = ClientSecretCredential(
                tenant_id=os.getenv('AZURE_TENANT_ID'),
                client_id=os.getenv('AZURE_CLIENT_ID'),
                client_secret=os.getenv('AZURE_CLIENT_SECRET')
            )
            
            secret_client = SecretClient(
                vault_url=os.getenv('AZURE_KEY_VAULT_URL'), 
                credential=credential
            )
            
            # Try to get storage account name
            try:
                secret = secret_client.get_secret("azure-storage-account-name")
                storage_account = secret.value
                results["key_vault_test"] = {
                    "status": "success",
                    "storage_account_retrieved": storage_account,
                    "message": "Successfully retrieved storage account from Key Vault"
                }
                # Set for blob storage test
                os.environ['AZURE_STORAGE_ACCOUNT_NAME'] = storage_account
            except Exception as secret_error:
                results["key_vault_test"] = {
                    "status": "partial",
                    "error": str(secret_error),
                    "message": "Key Vault accessible but storage account secret not found"
                }
                
        except Exception as kv_error:
            results["key_vault_test"] = {
                "status": "failed",
                "error": str(kv_error),
                "message": "Key Vault access failed"
            }
        
        # Test 3: Enhanced Blob Storage
        print("📦 Testing enhanced blob storage...")
        try:
            from app.azure_blob_enhanced import get_enhanced_blob_service
            
            service = get_enhanced_blob_service()
            auth_info = service.get_auth_info()
            
            # Test blob service client
            client = service.get_blob_service_client()
            account_info = client.get_account_information()
            
            results["blob_storage_test"] = {
                "status": "success",
                "auth_method": auth_info["auth_method"],
                "account_name": auth_info["account_name"],
                "account_kind": account_info["account_kind"],
                "sku_name": account_info["sku_name"],
                "message": "Enhanced blob storage authentication successful"
            }
            
        except Exception as blob_error:
            results["blob_storage_test"] = {
                "status": "failed",
                "error": str(blob_error),
                "message": "Enhanced blob storage authentication failed"
            }
        
        # Test 4: Legacy API Compatibility
        print("🔄 Testing legacy API compatibility...")
        try:
            from app.azure_blob_utils import get_blob_service_client
            
            client = get_blob_service_client()
            if client:
                account_info = client.get_account_information()
                results["legacy_api_test"] = {
                    "status": "success",
                    "account_kind": account_info["account_kind"],
                    "message": "Legacy API compatibility confirmed"
                }
            else:
                results["legacy_api_test"] = {
                    "status": "failed",
                    "message": "Legacy API returned None"
                }
                
        except Exception as legacy_error:
            results["legacy_api_test"] = {
                "status": "failed",
                "error": str(legacy_error),
                "message": "Legacy API test failed"
            }
        
        # Determine overall status
        test_statuses = [
            results["environment_check"]["status"],
            results["blob_storage_test"]["status"],
            results["legacy_api_test"]["status"]
        ]
        
        if all(status == "success" for status in test_statuses):
            results["overall_status"] = "success"
        elif any(status == "success" for status in test_statuses):
            results["overall_status"] = "partial"
        else:
            results["overall_status"] = "failed"
        
        return jsonify({
            "success": True,
            "message": "Azure authentication test completed",
            "results": results
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Azure authentication test failed",
            "error": str(e),
            "traceback": traceback.format_exc(),
            "results": results
        }), 500

# Function to register the blueprint
def register_auth_test_routes(app):
    """Register authentication test routes with the Flask app"""
    app.register_blueprint(auth_test_bp)