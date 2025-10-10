# mgmt-ai-sdlc-ui

## Overview
Enterprise SDLC UI solution built with Angular for Tech Mahindra ISG.

## Features
- Angular 19 with TypeScript
- Keycloak SSO integration
- Multi-environment support
- Docker containerization
- PrimeNG UI components
- Internationalization (i18n)

## Prerequisites
- Node.js 18+
- npm 9+
- Docker (for containerization)

## Installation
```bash
npm install
```

## Development
```bash
npm start
# Application runs on http://localhost:4200
```

## Build
```bash
# Development build
npm run build

# Production build
npm run build -- --configuration=production

# Staging build
npm run build -- --configuration=staging
```

## Docker
```bash
# Build image
docker build -t mgmt-ai-sdlc-ui .

# Run container
docker run -p 80:80 mgmt-ai-sdlc-ui
```

## Environment Configuration
- `environment.development.ts` - Development settings
- `environment.staging.ts` - Staging settings
- `environment.prod.ts` - Production settings

## Architecture
- **src/app/pages/** - Feature modules
- **src/app/shared/** - Shared components and services
- **src/environments/** - Environment configurations
- **src/assets/** - Static assets and themes

## Security
- Keycloak SSO integration
- JWT token management
- SAML endpoint configuration

## Author
Tech Mahindra Ltd. - ISG
