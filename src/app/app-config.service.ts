import { EventEmitter, Injectable } from '@angular/core';
import { APIService } from './shared/providers/api.service';
import { endpoints } from './app-settings';
import { Tenant } from './shared/types/tenant.types';
import { BehaviorSubject, lastValueFrom, map } from 'rxjs';
import { SessionService } from './shared/providers/session.service';

import { environment } from 'src/environments/environment';
import { ConfigService } from './config.service';

@Injectable({
  providedIn: 'root',
})
export class AppConfigService {
  public tenant_id!: number;
  public tenantUrl!: string;
  public tenantHeaderOptions: any;
  public tenant = new BehaviorSubject<Tenant | null>(null);
  public tenantData!: Tenant;
  constructor(
    private apiService: APIService,
    private sessionService: SessionService,

    private configService: ConfigService
  ) {}

  async loadAppConfig() {
    console.log('APP CONFIG SERVICE: loadAppConfig started');
    
    // Load runtime configuration first
    await this.configService.loadConfig();
    console.log('UI-NODE CONNECTION: Runtime config loaded');
    
    console.log('UI-NODE CONNECTION: About to load tenant config from Node API');
    
    //this.tenantUrl = window.location.href.split('tenant=')[1];
    let params = new URLSearchParams(window.location.search);
    console.log('params', params);
    this.tenantUrl = params.get('tenant')!;
    const storedTenant = sessionStorage.getItem('tenant');
    console.log('stored ', storedTenant);
    if (!this.tenantUrl && storedTenant && storedTenant?.length > 0) this.tenantUrl = storedTenant;
    
    // Use default tenant from .env if no tenant found
    if (!this.tenantUrl) {
      const dynamicConfig = this.configService.getConfig();
      this.tenantUrl = dynamicConfig.DEFAULT_TENANT_URL || 'sdlc-gen-ai.techm.com';
      console.log('Using default tenant from config:', this.tenantUrl);
    }
    
    sessionStorage.removeItem('tenant');
    if (this.tenantUrl?.length > 0) sessionStorage.setItem('tenant', this.tenantUrl);
    
    // ISG Configuration Loading from dynamic config
    const dynamicConfig = this.configService.getConfig();
    const isgConfig = {
      organizationUnit: dynamicConfig.ISG_ORGANIZATION_UNIT,
      businessUnit: dynamicConfig.ISG_BUSINESS_UNIT,
      complianceLevel: dynamicConfig.ISG_COMPLIANCE_LEVEL,
      auditingEnabled: dynamicConfig.ISG_AUDITING_ENABLED,
      securityHeaders: dynamicConfig.ISG_SECURITY_HEADERS,
      dataRetentionDays: dynamicConfig.ISG_DATA_RETENTION_DAYS,
      errorTracking: dynamicConfig.ISG_ERROR_TRACKING
    };
    console.log('Loading ISG Configuration from .env:', isgConfig);
    sessionStorage.setItem('isg_config', JSON.stringify(isgConfig));
    
    console.log('UI-NODE CONNECTION: Calling Node API endpoint', endpoints.getTenant);
    const response = await lastValueFrom(
      this.apiService.get<any>(endpoints.getTenant).pipe(map(response => response.data))
    );
    console.log('UI-NODE CONNECTION: Received response from Node API', response);
    this.tenant.next(response);
    this.tenantData = response;
    this.tenantHeaderOptions = response.options.filter(
      (x: { active: boolean; icon: string; url: string; isTheme: boolean; routing_type: string }) => x.active !== true
    );

  }

  getTabs(navRoute: string) {
    // console.log(this.tenant, 'App config ser');
    // return this.tenant.navigation.filter((nav) => nav.route === navRoute)[0]
    //   .tabs;
    return this.tenantData.navigation.filter((nav: any) => nav.route === navRoute)[0].tabs;
  }

  setUserRoles(roles: any[]) {
    this.sessionService.setUserRoles(roles);
  }
}