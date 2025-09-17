#!/usr/bin/env python3
"""
Test script to verify Key Vault connection
Run this to test your Key Vault setup before using it in the main application
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_keyvault_connection():
    """Test Key Vault connection and secret retrieval"""
    print("🔐 Testing Key Vault Connection...")
    print("=" * 50)
    
    # Check required environment variables
    required_vars = [
        "AZURE_KEY_VAULT_URL",
        "AZURE_CLIENT_ID", 
        "AZURE_CLIENT_SECRET",
        "AZURE_TENANT_ID"
    ]
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
        else:
            if "SECRET" in var or "KEY" in var:
                print(f"✓ {var}: [REDACTED]")
            else:
                print(f"✓ {var}: {value}")
    
    if missing_vars:
        print(f"\n❌ Missing required variables: {', '.join(missing_vars)}")
        print("Please add them to your .env file")
        return False
    
    # Test Key Vault connection
    try:
        from azure.keyvault.secrets import SecretClient
        from azure.identity import ClientSecretCredential
        
        print("\n🔗 Connecting to Key Vault...")
        
        credential = ClientSecretCredential(
            tenant_id=os.getenv("AZURE_TENANT_ID"),
            client_id=os.getenv("AZURE_CLIENT_ID"),
            client_secret=os.getenv("AZURE_CLIENT_SECRET")
        )
        
        client = SecretClient(
            vault_url=os.getenv("AZURE_KEY_VAULT_URL"),
            credential=credential
        )
        
        # Test by listing secrets
        print("📋 Testing secret access...")
        secrets = list(client.list_properties_of_secrets())
        print(f"✅ Found {len(secrets)} secrets in Key Vault")
        
        # Try to retrieve a specific secret
        test_secrets = ["AZURE-OPENAI-API-KEY", "AZURE-STORAGE-ACCOUNT-KEY"]
        for secret_name in test_secrets:
            try:
                secret = client.get_secret(secret_name)
                print(f"✅ Retrieved secret: {secret_name}")
                print(f"   Value starts with: {secret.value[:10]}...")
                break
            except Exception as e:
                print(f"⚠️  Secret {secret_name} not found: {e}")
        
        print("\n🎉 Key Vault connection successful!")
        return True
        
    except ImportError as e:
        print(f"\n❌ Key Vault libraries not installed: {e}")
        print("Run: pip install azure-keyvault-secrets azure-identity")
        return False
    except Exception as e:
        print(f"\n❌ Key Vault connection failed: {e}")
        print("\nTroubleshooting:")
        print("1. Check your Service Principal credentials")
        print("2. Verify Key Vault access policies")
        print("3. Ensure Key Vault URL is correct")
        return False

def test_app_config():
    """Test the application's config system"""
    print("\n🔧 Testing Application Config System...")
    print("=" * 50)
    
    try:
        # Add the app directory to Python path
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
        
        from config import CONFIG, USE_KEYVAULT
        
        print(f"Key Vault enabled: {USE_KEYVAULT}")
        
        # Test loading a config value
        azure_config = CONFIG.get('AZURE_OPENAI', {})
        api_key = azure_config.get('API_KEY')
        
        if api_key:
            print(f"✅ Successfully loaded AZURE_OPENAI_API_KEY: {api_key[:10]}...")
            print("🎉 Application config system working!")
            return True
        else:
            print("❌ Failed to load AZURE_OPENAI_API_KEY")
            return False
            
    except Exception as e:
        print(f"❌ Application config test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 MGMT AI SDLC - Key Vault Test Suite")
    print("=" * 60)
    
    # Test 1: Key Vault connection
    kv_success = test_keyvault_connection()
    
    # Test 2: Application config
    app_success = test_app_config()
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS:")
    print(f"Key Vault Connection: {'✅ PASS' if kv_success else '❌ FAIL'}")
    print(f"Application Config: {'✅ PASS' if app_success else '❌ FAIL'}")
    
    if kv_success and app_success:
        print("\n🎉 All tests passed! Your Key Vault setup is ready.")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
        sys.exit(1)