#!/bin/bash

# Docker build script with fallback strategies for corporate environments
set -e

echo "🚀 Starting Docker build with corporate network optimizations..."

# Strategy 1: Try with enhanced Dockerfile
echo "📦 Attempting build with enhanced configuration..."
if docker build -t mgmt-ai-sdlc-ui . --progress=plain; then
    echo "✅ Build successful with standard Dockerfile!"
    exit 0
fi

echo "⚠️  Standard build failed, trying corporate-friendly approach..."

# Strategy 2: Try with corporate Dockerfile
echo "🏢 Attempting build with corporate-friendly Dockerfile..."
if docker build -f Dockerfile.corporate -t mgmt-ai-sdlc-ui . --progress=plain; then
    echo "✅ Build successful with corporate Dockerfile!"
    exit 0
fi

echo "❌ Both build strategies failed. Please check:"
echo "1. Network connectivity to npm registry"
echo "2. Corporate firewall/proxy settings"
echo "3. SSL certificate configuration"
echo "4. Consider using internal npm registry"

exit 1