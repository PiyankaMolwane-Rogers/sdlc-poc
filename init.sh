#!/usr/bin/env bash

echo "Starting mgmt-ai-sdlc-ui application..."
echo "Environment: $NODE_ENV"

# Generate runtime configuration
echo "Generating runtime configuration..."
cd /app

# Check if .env file exists, otherwise use environment variables
if [ -f "/app/.env" ]; then
    echo "Using .env file for configuration"
    node generate-config.js
else
    echo "No .env file found, using environment variables"
    node generate-config.js
fi

# Copy generated config to nginx directory
if [ -f "/app/src/assets/config/app-config.json" ]; then
    mkdir -p /usr/share/nginx/html/browser/assets/config
    cp /app/src/assets/config/app-config.json /usr/share/nginx/html/browser/assets/config/
    echo "Runtime configuration updated successfully"
    cat /usr/share/nginx/html/browser/assets/config/app-config.json
else
    echo "Warning: No configuration file generated"
fi

# Configure nginx based on environment
echo "Configuring nginx for environment..."

# Auto-detect environment
if [ -n "$KUBERNETES_SERVICE_HOST" ]; then
    echo "Detected Kubernetes environment"
    NODE_BASE_URL="http://node-service:5000"
elif [ -n "$HOSTNAME" ] && [ ${#HOSTNAME} -eq 12 ]; then
    echo "Detected Docker environment"
    NODE_BASE_URL="${NODE_BASE_URL:-http://node-service:5000}"
else
    echo "Detected local environment - nginx will handle static files only"
    NODE_BASE_URL="http://localhost:5000"
fi

# Generate nginx config from template
echo "Configuring nginx with NODE_BASE_URL: $NODE_BASE_URL"
export NODE_BASE_URL
# Use sed instead of envsubst for better compatibility
sed "s|\$NODE_BASE_URL|$NODE_BASE_URL|g" /app/nginx-template.conf > /etc/nginx/conf.d/default.conf

echo "Generated nginx configuration:"
cat /etc/nginx/conf.d/default.conf

# Ensure proper permissions
chown -R nginx:nginx /usr/share/nginx/html

echo "Starting nginx server..."
nginx -g 'daemon off;'