// This file is replaced during build by environment.development.ts or environment.prod.ts
// This file is replaced during build by environment.development.ts or environment.prod.ts
export const environment = {
  production: false,
  templateURL: '/',
  apiURL: '/api/',
  assetURL: '/static/',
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