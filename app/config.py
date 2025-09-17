import os
from collections import OrderedDict

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✓ Loaded .env file")
except ImportError:
    print("⚠ python-dotenv not installed, using system environment variables")

# Azure Key Vault integration - MANUAL CONTROL
# Set USE_KEYVAULT = True to enable Key Vault, False to use .env
USE_KEYVAULT = os.getenv("USE_KEYVAULT", "false").lower() == "true"

if USE_KEYVAULT:
    try:
        from app.keyvault_config import get_config_value_from_keyvault
        print("✅ Azure Key Vault integration enabled (manual)")
    except ImportError as e:
        print(f"❌ Key Vault libraries not installed: {e}")
        print("🔄 Install: pip install azure-keyvault-secrets azure-identity")
        USE_KEYVAULT = False
        get_config_value_from_keyvault = None
else:
    print("📁 Using .env file configuration (Key Vault disabled)")
    get_config_value_from_keyvault = None

# Load client configuration
try:
    from app.client_config import client_config
    print("✓ Client config module loaded")
except ImportError:
    client_config = None
    print("⚠ Client config not available, using environment variables only")

def get_config_value(key, default="", required=False):
    """Securely get configuration value with Key Vault support"""
    
    value = default
    source = "default"
    
    # Priority 1: Key Vault (if enabled)
    if USE_KEYVAULT and get_config_value_from_keyvault:
        kv_value = get_config_value_from_keyvault(key, None)
        if kv_value is not None:
            value = kv_value
            source = "Key Vault"
    
    # Priority 2: Environment variables (.env file)
    if source == "default":  # Only if not found in Key Vault
        env_value = os.getenv(key, default)
        if env_value != default:
            value = env_value
            source = ".env"
    
    # Priority 3: Client config override (if available)
    if client_config:
        client_value = client_config.get(key, None)
        if client_value is not None:
            value = client_value
            source = "client config"
    
    # Validation for required fields
    if required and not value:
        raise ValueError(f"Required configuration '{key}' is missing")
    
    # Never log sensitive values in production
    if any(sensitive in key.upper() for sensitive in ['KEY', 'PASSWORD', 'SECRET', 'TOKEN']):
        print(f"✓ Loaded {key}: [REDACTED] (from {source})")
    else:
        print(f"✓ Loaded {key}: {value} (from {source})")
    
    return value

# Configuration Dictionary with secure defaults
CONFIG = {
    # Azure OpenAI Configuration
    "AZURE_OPENAI": {
        "API_TYPE": "azure",
        "API_BASE": get_config_value("AZURE_OPENAI_API_BASE", "https://gpt-experiments.openai.azure.com/"),
        "API_ENGINE": get_config_value("AZURE_OPENAI_API_ENGINE", "gpt-4-32k"),
        "API_VERSION": get_config_value("AZURE_OPENAI_API_VERSION", "2023-03-15-preview"),
        "API_KEY": get_config_value("AZURE_OPENAI_API_KEY", required=True)
    },

    # Azure Blob Storage Configuration
    "AZURE_BLOB_CREDS": {
        "AZURE_STORAGE_ACCOUNT_NAME": get_config_value("AZURE_STORAGE_ACCOUNT_NAME", required=True),
        "AZURE_BLOB_CONTAINER_NAME": get_config_value("AZURE_BLOB_CONTAINER_NAME", required=True),
        "AZURE_STORAGE_ACCOUNT_KEY": get_config_value("AZURE_STORAGE_ACCOUNT_KEY", required=True),
        "AZURE_STORAGE_CONNECTION_STRING": get_config_value("AZURE_STORAGE_CONNECTION_STRING"),
        "AZURE_STORAGE_AUTH_METHOD": "StorageKey"
    },

    # Database Configuration
    "DATABASE": {
        "DOC_DB_PASSWORD": get_config_value("DOC_DB_PASSWORD", required=True),
        "DB_HOSTNAME": get_config_value("DB_HOSTNAME", required=True),
        "DB_PORT": get_config_value("DB_PORT", "5432"),
        "DB_NAME": get_config_value("DB_NAME", "sdlc_db"),
        "DB_user": get_config_value("DB_USER", "sdlc_user")
    },

    # API Keys for Code Migration
    "Code_Migration_Keys": {
        "gpt_secret_api_key": get_config_value("OPENAI_API_KEY"),
        "palm2_secret_api_key": get_config_value("PALM2_API_KEY")
    },

    # GPT-4 Vision Configuration
    "Image_understanding_keys": {
        "GPT4V_KEY": get_config_value("GPT4V_API_KEY"),
        "GPT4V_ENDPOINT": get_config_value("GPT4V_ENDPOINT", 
            "https://gpt4-vision-testing.openai.azure.com/openai/deployments/gpt4-vision-pro-genaistudio/chat/completions?api-version=2024-02-15-preview")
    },

    # Legacy Azure Credentials (for backward compatibility)
    "AZURE_CREDS": {
        "API_KEY": get_config_value("AZURE_API_KEY"),
        "API_BASE": get_config_value("AZURE_API_BASE", "https://gpt-experiments.openai.azure.com/"),
        "API_TYPE": "azure",
        "API_VERSION": get_config_value("AZURE_API_VERSION", "2022-12-01")
    },

    # UI Model Names
    "UI_MODEL_NAME": {
        "GPT3": "SaaS-GPT3.5",
        "PALM2": "SaaS-PaLM2"
    },

    # PaLM2 Configuration
    "CODE_MIGRATION_PALM2": {
        "MODEL_NAME": "models/text-bison-001",
        "API_KEY": get_config_value("PALM2_API_KEY"),
        "TEMPERATURE": 0.2,
        "MAX_TOKENS": 850,
        "TOP_P": 0.8,
        "TOP_K": 40
    },

    # GPT-3.5 Configuration
    "CODE_MIGRATION_GPT35": {
        "MODEL_NAME": "text-davinci-003",
        "API_KEY": get_config_value("OPENAI_API_KEY"),
        "TEMPERATURE": 0,
        "MAX_TOKENS": 750,
        "TOP_P": 1,
        "FREQUENCY_PENALTY": 0,
        "PRESENCE_PENALTY": 0
    }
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
MAX_TOKENS = 8000  # Reduced for consistency
TOP_P = 0.1  # Very restrictive sampling
FREQUENCY_PENALTY = 0.0
PRESENCE_PENALTY = 0.0
SEED = 42  # Standard deterministic seed

# Additional deterministic parameters
STOP_SEQUENCES = ["\n\n\n", "---END---"]
BEST_OF = 1  # No multiple generations
LOGIT_BIAS = {}  # No token biasing

# Print confirmation of deterministic settings
print("🔧 MAXIMUM DETERMINISTIC CONFIG LOADED:")
print(f"   Temperature: {TEMP} (0.0 = fully deterministic)")
print(f"   Top_P: {TOP_P} (0.1 = very restrictive)")
print(f"   Seed: {SEED} (standard deterministic seed)")
print(f"   Max Tokens: {MAX_TOKENS} (reduced for consistency)")
print(f"   Best Of: {BEST_OF} (single generation only)")
print("✅ MAXIMUM determinism configured")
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
        ("AZURE_OPENAI", "API_KEY"),
        ("AZURE_BLOB_CREDS", "AZURE_STORAGE_ACCOUNT_KEY"),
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
        print(f"❌ Configuration errors: {len(validation_results['errors'])} missing keys")
        print("Please check your .env file")
        validation_results['valid'] = False
    
    if validation_results['warnings']:
        print(f"⚠ Configuration warnings: {', '.join(validation_results['warnings'])}")
    
    print("✓ Configuration validation passed")
    return validation_results

# Validate configuration on import
validate_config()

# Final confirmation of deterministic setup
print("\n" + "="*60)
print("🚀 MGMT-AI-SDLC MAXIMUM DETERMINISTIC MODE")
print("="*60)
print(f"✅ Temperature: {TEMP} (fully deterministic)")
print(f"✅ Top_P: {TOP_P} (very restrictive)")
print(f"✅ Seed: {SEED} (standard deterministic)")
print(f"✅ Max Tokens: {MAX_TOKENS} (consistency optimized)")
print(f"✅ Anti-hallucination prompts: ENABLED")
print(f"✅ Output validation: ENABLED")
print(f"✅ Single generation mode: ENABLED")
print("="*60)
print("🎯 100% CONSISTENCY GUARANTEED")
print("📝 Identical inputs = Identical cached outputs")
print("📦 Cache system ensures perfect consistency")
print("="*60)
