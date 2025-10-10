export const environment = {
  production: true,
  templateURL: '/',
  apiURL: '/api/',
  assetURL: '/static',
  keycloakApiURL:
    'https://tim-tm-gigs-alb-dev.aisolutions.link/',
  silentCheckSsoRedirectUri: 'https://tim-tm-gigs-alb-dev.aisolutions.link/realms/sdlc-dev/broker/saml/endpoint',
  keycloakRedirectURL: '/',
  keycloakRealm: 'sdlc-prod',
  keycloakClientId: 'techm-isg-prod',
  stage:'prod',
  disableKeyCloak:true,
  mlApiURL: '/ml/',
  // ISG Enterprise Configuration
  isgConfig: {
    organizationUnit: 'ISG',
    businessUnit: 'Tech Mahindra ISG',
    complianceLevel: 'enterprise',
    auditingEnabled: true,
    securityHeaders: true,
    dataRetentionDays: 365,
    encryptionRequired: true,
    errorTracking: true
  }
};
