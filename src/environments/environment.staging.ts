export const environment = {
    production: false,
    templateURL: 'http://internal-generative-ai-studio-staging-828445391.ap-south-1.elb.amazonaws.com:8080/',
    apiURL:
      'https://internal-generative-ai-studio-staging-828445391.ap-south-1.elb.amazonaws.com/api/',
      //#'http://generative-ai-alb-1732175615.ap-south-1.elb.amazonaws.com/api/',
    assetURL:
      'https://internal-generative-ai-studio-staging-828445391.ap-south-1.elb.amazonaws.com/static',
      //#'http://generative-ai-alb-1732175615.ap-south-1.elb.amazonaws.com/static',
    keycloakApiURL:
      'https://tim-tm-gigs-alb-staging.aisolutions.link/',
    silentCheckSsoRedirectUri: 'https://tim-tm-gigs-alb-staging.aisolutions.link/realms/sdlc-staging/broker/saml/endpoint',
    keycloakRedirectURL: 'https://internal-generative-ai-studio-staging-828445391.ap-south-1.elb.amazonaws.com/',
    keycloakRealm: 'sdlc-staging',
    keycloakClientId: 'techm-isg-staging',
    stage:'staging',
    disableKeyCloak:true,
    mlApiURL: 'https://internal-generative-ai-studio-staging-828445391.ap-south-1.elb.amazonaws.com/ml/',
    // ISG Enterprise Configuration
    isgConfig: {
      organizationUnit: 'ISG',
      businessUnit: 'Tech Mahindra ISG',
      complianceLevel: 'enterprise',
      auditingEnabled: true,
      securityHeaders: true,
      dataRetentionDays: 180,
      errorTracking: true
    }
  };
