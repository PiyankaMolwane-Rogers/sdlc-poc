export const environment = {
  production: true,
  templateURL: 'http://localhost:5000/',
  apiURL: 'http://localhost:5000/api/',
  assetURL: 'http://localhost:5000/static',
  keycloakApiURL: 'https://tim-tm-gigs-alb-dev.aisolutions.link/',
  silentCheckSsoRedirectUri: 'https://tim-tm-gigs-alb-dev.aisolutions.link/realms/sdlc-dev/broker/saml/endpoint',
  keycloakRedirectURL: 'http://localhost:4200/',
  keycloakRealm: 'sdlc-dev',
  keycloakClientId: 'techm-dev',
  disableKeyCloak: true,
  stage: 'dev',
  isgConfig: {
    organizationUnit: 'ISG',
    businessUnit: 'Tech Mahindra ISG',
    complianceLevel: 'enterprise',
    auditingEnabled: true,
    securityHeaders: true,
    dataRetentionDays: 90,
    errorTracking: true
  }
};