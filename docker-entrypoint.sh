#!/bin/sh

# Create runtime configuration
cat <<EOF > /usr/share/nginx/html/assets/config/app-config.json
{
  "apiEndpoint": "${APIM_ENDPOINT:-https://internal.npe.apim.rogers.com/edo/openai}",
  "keyVaultUrl": "${AZURE_KEY_VAULT_URL:-https://cbudevsdlckv01.vault.azure.net/}",
  "tenantId": "${AZURE_TENANT_ID:-0ab4cbbf-4bc7-4826-b52c-a14fed5286b9}",
  "environment": "${ENVIRONMENT:-development}"
}
EOF

# Start nginx
exec nginx -g 'daemon off;'