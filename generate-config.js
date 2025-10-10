const fs = require('fs');
const path = require('path');

// Load environment variables
require('dotenv').config();

// Auto-detect environment
const isKubernetes = process.env.KUBERNETES_SERVICE_HOST !== undefined;
const isDocker = process.env.HOSTNAME && process.env.HOSTNAME.length === 12; // Docker container ID
const isLocal = !isKubernetes && !isDocker;

console.log('Environment Detection:');
console.log('- Kubernetes:', isKubernetes);
console.log('- Docker:', isDocker);
console.log('- Local:', isLocal);

// Dynamic URL configuration
let nodeBaseUrl, nodeStaticUrl, mlApiUrl;

if (isKubernetes) {
  // Kubernetes service discovery
  nodeBaseUrl = "http://node-service:5000";
  nodeStaticUrl = "http://node-service:5000/static";
  mlApiUrl = "http://ml-service:5005/ml/";
  console.log('Using Kubernetes service URLs');
} else if (isDocker) {
  // Docker compose or container networking
  nodeBaseUrl = process.env.NODE_BASE_URL || "http://node-service:5000";
  nodeStaticUrl = process.env.NODE_STATIC_URL || "http://node-service:5000/static";
  mlApiUrl = process.env.ML_API_URL || "http://ml-service:5005/ml/";
  console.log('Using Docker service URLs');
} else {
  // Local development
  nodeBaseUrl = "http://localhost:5000";
  nodeStaticUrl = "http://localhost:5000/static";
  mlApiUrl = "http://localhost:5005/ml/";
  console.log('Using localhost URLs for local development');
}

const config = {
  NODE_API_PATH: process.env.NODE_API_PATH || "/api/",
  NODE_STATIC_URL: nodeStaticUrl,
  NODE_BASE_URL: nodeBaseUrl,
  ML_API_URL: mlApiUrl,
  DISABLE_KEYCLOAK: process.env.DISABLE_KEYCLOAK === 'true',
  KEYCLOAK_API_URL: process.env.KEYCLOAK_API_URL || "https://tim-tm-gigs-alb-dev.aisolutions.link/",
  KEYCLOAK_REDIRECT_URL: process.env.KEYCLOAK_REDIRECT_URL || "https://internal-k8s-mgmtaisdlc-30f54cf5c0-499605303.ap-south-1.elb.amazonaws.com/",
  KEYCLOAK_REALM: process.env.KEYCLOAK_REALM || "sdlc-dev",
  KEYCLOAK_CLIENT_ID: process.env.KEYCLOAK_CLIENT_ID || "techm-dev",
  KEYCLOAK_SSO_REDIRECT_URI: process.env.KEYCLOAK_SSO_REDIRECT_URI || "https://tim-tm-gigs-alb-dev.aisolutions.link/realms/sdlc-dev/broker/saml/endpoint",
  PRODUCTION: process.env.PRODUCTION === 'true',
  STAGE: process.env.STAGE || "dev",
  ISG_ORGANIZATION_UNIT: process.env.ISG_ORGANIZATION_UNIT || "ISG",
  ISG_BUSINESS_UNIT: process.env.ISG_BUSINESS_UNIT || "Tech Mahindra ISG",
  ISG_COMPLIANCE_LEVEL: process.env.ISG_COMPLIANCE_LEVEL || "enterprise",
  ISG_AUDITING_ENABLED: process.env.ISG_AUDITING_ENABLED === 'true',
  ISG_SECURITY_HEADERS: process.env.ISG_SECURITY_HEADERS === 'true',
  ISG_DATA_RETENTION_DAYS: parseInt(process.env.ISG_DATA_RETENTION_DAYS) || 90,
  ISG_ERROR_TRACKING: process.env.ISG_ERROR_TRACKING === 'true',
  SKIP_TENANT_INIT: process.env.SKIP_TENANT_INIT === 'true',
  DEFAULT_TENANT_URL: process.env.DEFAULT_TENANT_URL || "sdlc-gen-ai.techm.com"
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

console.log('\n=== Generated App Configuration ===');
console.log('Environment:', isKubernetes ? 'Kubernetes' : isDocker ? 'Docker' : 'Local');
console.log('NODE_API_PATH:', config.NODE_API_PATH);
console.log('NODE_STATIC_URL:', config.NODE_STATIC_URL);
console.log('NODE_BASE_URL:', config.NODE_BASE_URL);
console.log('ML_API_URL:', config.ML_API_URL);
console.log('DISABLE_KEYCLOAK:', config.DISABLE_KEYCLOAK);
console.log('STAGE:', config.STAGE);
console.log('=====================================\n');