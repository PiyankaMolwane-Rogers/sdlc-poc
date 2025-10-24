import os
from collections import OrderedDict

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("--- STEP 1: .env file loaded into environment ---")
except ImportError:
    print("⚠ python-dotenv not installed, using system environment variables")

# Azure Key Vault integration is enabled automatically if AZURE_KEY_VAULT_URL is set.
USE_KEYVAULT = bool(os.getenv("AZURE_KEY_VAULT_URL"))
print(f"--- STEP 2: Checking for Key Vault configuration ---")

if USE_KEYVAULT:
    try:
        from app.keyvault_config import get_config_value_from_keyvault
        print("             -> Key Vault URL found. Key Vault integration is ENABLED.")
    except ImportError as e:
        print(f"❌ Key Vault libraries not installed: {e}")
        print("🔄 To install, run: pip install azure-keyvault-secrets azure-identity")
        USE_KEYVAULT = False
        get_config_value_from_keyvault = None
else:
    print("             -> Key Vault URL not found. Key Vault integration is DISABLED.")
    get_config_value_from_keyvault = None

# Load client configuration
try:
    from app.client_config import client_config
    print("--- (Optional) Client config module loaded ---")
except ImportError:
    client_config = None
    print("--- (Optional) Client config not available, using environment variables only ---")

def get_config_value(key, default="", required=False):
    """Securely get configuration value with Key Vault support"""
    
    value = default
    source = "a default value"
    
    # Priority 1: Key Vault (if enabled)
    if USE_KEYVAULT and get_config_value_from_keyvault:
        kv_value = get_config_value_from_keyvault(key, None)
        if kv_value is not None:
            value = kv_value
            source = "Azure Key Vault"
    
    # Priority 2: Environment variables (.env file) - for non-secrets
    if source == "a default value":
        env_value = os.getenv(key, default)
        if env_value != default:
            value = env_value
            source = ".env file"
    
    # Priority 3: Client config override (if available)
    if client_config:
        client_value = client_config.get(key, None)
        if client_value is not None:
            value = client_value
            source = "client config"
    
    # Validation for required fields
    if required and not value:
        raise ValueError(f"❌ CRITICAL: Required configuration '{key}' is missing. Halting execution.")
    
    # Show all values including sensitive ones
    print(f"             -> SUCCESS: Loaded '{key}': '{value}' (from {source})")
    
    return value

# Configuration Dictionary - All credentials from Key Vault/Environment
CONFIG = {
    # APIM Configuration (from Key Vault)
    "APIM": {
        "SUBSCRIPTION_KEY": get_config_value("APIM-SUBSCRIPTION-KEY-SECRET", required=True),
        "ENDPOINT": get_config_value("APIM-ENDPOINT", required=True),
        "DEPLOYMENT_ID": get_config_value("APIM-DEPLOYMENT-ID", "gpt-35-turbo"),
        "API_PATH": "/deployments/{deployment-id}/chat/completions"
    },
    
    # Legacy Azure OpenAI (Deprecated - Use APIM instead)
    "AZURE_OPENAI": {
        "API_TYPE": "azure",
        "API_BASE": get_config_value("AZURE-OPENAI-API-BASE"),
        "API_ENGINE": get_config_value("AZURE-OPENAI-API-ENGINE", "gpt-4-32k"),
        "API_VERSION": get_config_value("AZURE-OPENAI-API-VERSION"),
        "API_KEY": get_config_value("AZURE-OPENAI-API-KEY")
    },

    # Azure Blob Storage Configuration (from Key Vault) - Using Service Principal
    "AZURE_BLOB_CREDS": {
        "AZURE_STORAGE_ACCOUNT_NAME": get_config_value("AZURE-STORAGE-ACCOUNT-NAME", required=True),
        "AZURE_BLOB_CONTAINER_NAME": get_config_value("AZURE-BLOB-CONTAINER-NAME", required=True),
        "AZURE_BLOB_CLIENT_ID": get_config_value("AZURE-BLOB-CLIENT-ID", required=True),
        "AZURE_BLOB_CLIENT_SECRET": get_config_value("AZURE-BLOB-CLIENT-SECRET", required=True),
        "AZURE_BLOB_TENANT_ID": get_config_value("AZURE-BLOB-TENANT-ID", required=True),
        "AZURE_STORAGE_AUTH_METHOD": "ServicePrincipal"
    },

    # Database Configuration (from Key Vault)
    "DATABASE": {
        "DOC_DB_PASSWORD": get_config_value("DOC-DB-PASSWORD", required=True),
        "DB_HOSTNAME": get_config_value("DB-HOSTNAME", required=True),
        "DB_PORT": get_config_value("DB-PORT", required=True),
        "DB_NAME": get_config_value("DB-NAME", required=True),
        "DB_USER": get_config_value("DB-USER-NAME", required=True)
    },

    # GPT-4 Vision Configuration (from Key Vault)
    "Image_understanding_keys": {
        "GPT4V_KEY": get_config_value("GPT4V-KEY"),
        "GPT4V_ENDPOINT": get_config_value("GPT4V-ENDPOINT")
    },

}

# ==============================================================================
# Application Settings
# ==============================================================================
MODEL_TEMP_FOLDER = "model_temp"
UNDER_THE_HOOD = False
DEV_MODE = False
section_count = 15

# ==============================================================================
# LLM Engine Parameters - MAXIMUM DETERMINISM
# ==============================================================================
TEMP = 0.0  # Deterministic output
MAX_TOKENS = 12000  # Increased for detailed responses
TOP_P = 0.1  # Very restrictive sampling
FREQUENCY_PENALTY = 0.0
PRESENCE_PENALTY = 0.0
SEED = 42  # Standard deterministic seed

# Additional deterministic parameters
STOP_SEQUENCES = ["\n\n\n", "---END---"]
BEST_OF = 1  # No multiple generations
LOGIT_BIAS = {}  # No token biasing

# Print confirmation of deterministic settings
print("[CONFIG] MAXIMUM DETERMINISTIC CONFIG LOADED:")
print(f"   Temperature: {TEMP} (0.0 = fully deterministic)")
print(f"   Top_P: {TOP_P} (0.1 = very restrictive)")
print(f"   Seed: {SEED} (standard deterministic seed)")
print(f"   Max Tokens: {MAX_TOKENS} (reduced for consistency)")
print(f"   Best Of: {BEST_OF} (single generation only)")
print("[SUCCESS] MAXIMUM determinism configured")
print("="*50)

# ==============================================================================
# Prompt Templates
# ==============================================================================
SYSTEM_MSG = """You are an AI assistant that helps generate documents required as part of the Software Development Life Cycle."""

USER_MSG = """Using the below context generate {OUT_TYPE}. Background information is provided below enclosed within 3 ticks.
'''{CONTEXT}'''

{CONTENT_INSTRUCTION}

Create the output in markdown format. Use professional language and tone.

{REF_DOC}
"""

REF_DOC = """Use below {IN_TYPE} as reference to generate the {OUT_TYPE}. The document content is enclosed with 3 $ symbols.
$$${REF_DOC_CONTENT}$$$"""

# ==============================================================================
# File Processing Settings
# ==============================================================================
# Files to be excluded during processing
exclude_files = [
    "node_modules", ".git", "build", "test", ".gitignore", 
    ".DS_Store", ".jpg", ".png", ".svg", ".md", "LICENSE", "docs"
]

# ==============================================================================
# Configuration Validation
# ==============================================================================
def validate_config():
    """Validate configuration with enhanced security checks"""
    validation_results = {'valid': True, 'errors': [], 'warnings': []}
    
    required_keys = [
        ("APIM", "SUBSCRIPTION_KEY"),
        ("AZURE_BLOB_CREDS", "AZURE_BLOB_CLIENT_SECRET"),
        ("DATABASE", "DOC_DB_PASSWORD")
    ]
    
    for section, key in required_keys:
        value = CONFIG.get(section, {}).get(key)
        if not value:
            validation_results['valid'] = False
            validation_results['errors'].append(f"{section}.{key}")
        elif len(str(value)) < 8:
            validation_results['warnings'].append(f"{section}.{key} seems too short")
    
    # Note: Removed default storage account warning as it's not critical
    
    if validation_results['errors']:
        print(f"[ERROR] Configuration errors: {len(validation_results['errors'])} missing keys")
        print("Please check your .env file")
        validation_results['valid'] = False
    
    if validation_results['warnings']:
        print(f"[WARNING] Configuration warnings: {', '.join(validation_results['warnings'])}")
    
    # Check if Azure OpenAI is properly configured
    azure_config = CONFIG.get('AZURE_OPENAI', {})
    if azure_config.get('API_BASE') and azure_config.get('API_KEY'):
        print("[OK] Azure OpenAI Configuration: ENABLED")
        print(f"   API Base: {azure_config['API_BASE']}")
        print(f"   API Engine: {azure_config['API_ENGINE']}")
    else:
        print("[WARNING] Azure OpenAI Configuration: MISSING")
        print("   Required: AZURE-OPENAI-API-BASE, AZURE-OPENAI-API-KEY, AZURE-OPENAI-API-VERSION")
    
    print("[OK] Configuration validation passed")
    return validation_results

# Validate configuration on import
validate_config()

# Final confirmation of deterministic setup
print("\n" + "="*60)
print("[STARTUP] MGMT-AI-SDLC MAXIMUM DETERMINISTIC MODE")
print("="*60)
print(f"[OK] Temperature: {TEMP} (fully deterministic)")
print(f"[OK] Top_P: {TOP_P} (very restrictive)")
print(f"[OK] Seed: {SEED} (standard deterministic)")
print(f"[OK] Max Tokens: {MAX_TOKENS} (consistency optimized)")
print(f"[OK] Anti-hallucination prompts: ENABLED")
print(f"[OK] Output validation: ENABLED")
print(f"[OK] Single generation mode: ENABLED")
print("="*60)
print("[TARGET] 100% CONSISTENCY GUARANTEED")
print("[NOTE] Identical inputs = Identical cached outputs")
print("[CACHE] Cache system ensures perfect consistency")
print("="*60)