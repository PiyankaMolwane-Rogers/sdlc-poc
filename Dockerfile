# Multi-stage build for Angular 19 application
FROM node:18.18-alpine3.18 AS builder

# Add labels for better maintainability
LABEL maintainer="TechM AI Solutions"
LABEL version="1.0"
LABEL description="SDLC UI Application"

# Set working directory
WORKDIR /app

# Install security updates and required packages
RUN apk update && \
    apk upgrade && \
    apk add --no-cache \
    ca-certificates \
    curl \
    git \
    python3 \
    make \
    g++ \
    && update-ca-certificates

# Copy package files
COPY package*.json ./

# Configure npm securely
RUN npm config set strict-ssl true && \
    npm config set registry https://registry.npmjs.org/ && \
    npm config set fetch-retry-mintimeout 20000 && \
    npm config set fetch-retry-maxtimeout 120000 && \
    npm config set fetch-retries 5 && \
    npm config set fetch-retry-factor 10 && \
    npm config set maxsockets 1 && \
    npm config set proxy null && \
    npm config set https-proxy null && \
    npm config set audit true && \
    npm config set fund false && \
    npm install -g npm@latest

# Install dependencies
RUN npm ci --verbose --ignore-scripts && \
    npm audit fix --force || true

# Copy source code
COPY . .

# Build application
RUN npm run build -- --configuration=production --verbose && \
    find /app/dist -name '*.js.map' -delete

# Production stage with nginx
FROM nginx:1.25-alpine

# Install security updates
RUN apk update && \
    apk upgrade && \
    apk add --no-cache curl tzdata && \
    rm -rf /var/cache/apk/*

# Create non-root user
RUN adduser -u 1001 -D -S -G www-data nonroot

# Create nginx directories with secure permissions
RUN mkdir -p /var/cache/nginx/client_temp \
             /var/cache/nginx/proxy_temp \
             /var/cache/nginx/fastcgi_temp \
             /var/cache/nginx/uwsgi_temp \
             /var/cache/nginx/scgi_temp \
             /var/log/nginx \
             /etc/nginx/conf.d \
             /usr/share/nginx/html/assets/config && \
    chown -R 1001:www-data /var/cache/nginx /var/log/nginx /etc/nginx /usr/share/nginx/html && \
    chmod -R 755 /usr/share/nginx/html && \
    chmod -R 764 /var/cache/nginx /var/log/nginx /etc/nginx && \
    touch /run/nginx.pid && \
    chown 1001:www-data /run/nginx.pid && \
    chmod 664 /run/nginx.pid

# Add security headers
RUN echo "add_header X-Frame-Options SAMEORIGIN;" > /etc/nginx/conf.d/security.conf && \
    echo "add_header X-Content-Type-Options nosniff;" >> /etc/nginx/conf.d/security.conf && \
    echo "add_header X-XSS-Protection \"1; mode=block\";" >> /etc/nginx/conf.d/security.conf && \
    echo "add_header Strict-Transport-Security \"max-age=31536000; includeSubDomains\";" >> /etc/nginx/conf.d/security.conf

# Copy nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

# Copy built application from builder stage
COPY --from=builder /app/dist/sdlc /usr/share/nginx/html

# Verify nginx configuration
RUN nginx -t

# Switch to non-root user
USER 1001

# Health check
HEALTHCHECK --interval=30s --timeout=3s \
    CMD curl -f http://localhost:8080/ || exit 1

# Expose port 8080 (non-root user can't bind to 80)
EXPOSE 8080

# Start nginx
CMD ["nginx", "-g", "daemon off;"]