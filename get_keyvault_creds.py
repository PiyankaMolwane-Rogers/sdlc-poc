from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential
import os

# Key Vault URL from your .env file
key_vault_url = "https://sdlc-test-keyvault.vault.azure.net/"

# Initialize the credential and client
credential = DefaultAzureCredential()
client = SecretClient(vault_url=key_vault_url, credential=credential)

# Your Key Vault secret names
secrets = [
    "AZURE-BLOB-CONTAINER-NAME",
    "AZURE-OPENAI-API-BASE", 
    "AZURE-OPENAI-API-ENGINE",
    "AZURE-OPENAI-API-KEY",
    "AZURE-OPENAI-API-VERSION",
    "AZURE-STORAGE-ACCOUNT-KEY",
    "AZURE-STORAGE-ACCOUNT-NAME",
    "DB-HOSTNAME",
    "DB-NAME", 
    "DB-USER",
    "DOC-DB-PASSWORD",
    "GPT4V-KEY"
]

# Retrieve and display secrets
for secret_name in secrets:
    try:
        secret = client.get_secret(secret_name)
        print(f"{secret_name}: {secret.value}")
    except Exception as e:
        print(f"Error retrieving {secret_name}: {e}")