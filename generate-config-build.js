const fs = require('fs');
const path = require('path');

// Default configuration for build time
const config = {
  NODE_API_PATH: "/api/",
  NODE_STATIC_URL: "http://localhost:5000/static",
  NODE_BASE_URL: "http://localhost:5000",
  ML_API_URL: "http://localhost:5001/ml/",
  DISABLE_KEYCLOAK: true,
  KEYCLOAK_API_URL: "https://tim-tm-gigs-alb-dev.aisolutions.link/",
  KEYCLOAK_REDIRECT_URL: "https://internal-k8s-mgmtaisdlc-30f54cf5c0-499605303.ap-south-1.elb.amazonaws.com/",
  KEYCLOAK_REALM: "sdlc-dev",
  KEYCLOAK_CLIENT_ID: "techm-dev",
  KEYCLOAK_SSO_REDIRECT_URI: "https://tim-tm-gigs-alb-dev.aisolutions.link/realms/sdlc-dev/broker/saml/endpoint",
  PRODUCTION: false,
  STAGE: "dev",
  ISG_ORGANIZATION_UNIT: "ISG",
  ISG_BUSINESS_UNIT: "Tech Mahindra ISG",
  ISG_COMPLIANCE_LEVEL: "enterprise",
  ISG_AUDITING_ENABLED: true,
  ISG_SECURITY_HEADERS: true,
  ISG_DATA_RETENTION_DAYS: 90,
  ISG_ERROR_TRACKING: true
};

// Ensure config directory exists
const configDir = path.join(__dirname, 'src', 'assets', 'config');
if (!fs.existsSync(configDir)) {
  fs.mkdirSync(configDir, { recursive: true });
}

// Write configuration file
fs.writeFileSync(
  path.join(configDir, 'app-config.json'),
  JSON.stringify(config, null, 2)
);

console.log('Generated build-time app configuration');
console.log('NODE_API_PATH:', config.NODE_API_PATH);
console.log('NODE_BASE_URL:', config.NODE_BASE_URL);
console.log('STAGE:', config.STAGE);