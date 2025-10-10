console.log('ENVIRONMENT DEVELOPMENT LOADED');
console.log('UI-NODE CONNECTION VARIABLES:');

console.log('ENVIRONMENT DEVELOPMENT LOADED');
console.log('UI-NODE CONNECTION VARIABLES:');

export const environment = {
  production: false,
  templateURL: '/',
  apiURL: '/api/',
  assetURL: '/static',
  keycloakApiURL: '',
  silentCheckSsoRedirectUri: '',
  keycloakRedirectURL: '',
  keycloakRealm: '',
  keycloakClientId: '',
  stage: 'dev',
  disableKeyCloak: true,
  mlApiURL: '',
  isgConfig: {
    organizationUnit: '',
    businessUnit: '',
    complianceLevel: '',
    auditingEnabled: false,
    securityHeaders: false,
    dataRetentionDays: 0,
    errorTracking: false
  }
};
