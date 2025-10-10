import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';

export interface AppConfig {
  NODE_API_PATH: string;
  NODE_STATIC_URL: string;
  NODE_BASE_URL: string;
  ML_API_URL: string;
  SKIP_TENANT_INIT: boolean;
  PRODUCTION: boolean;
  STAGE: string;
  DEFAULT_TENANT_URL: string;
  ISG_ORGANIZATION_UNIT: string;
  ISG_BUSINESS_UNIT: string;
  ISG_COMPLIANCE_LEVEL: string;
  ISG_AUDITING_ENABLED: boolean;
  ISG_SECURITY_HEADERS: boolean;
  ISG_DATA_RETENTION_DAYS: number;
  ISG_ERROR_TRACKING: boolean;
}

@Injectable({
  providedIn: 'root'
})
export class ConfigService {
  private config: AppConfig | null = null;

  constructor(private http: HttpClient) {}

  async loadConfig(): Promise<AppConfig> {
    if (!this.config) {
      console.log('CONFIG SERVICE: Loading runtime configuration from .env');
      try {
        this.config = await firstValueFrom(
          this.http.get<AppConfig>('/assets/config/app-config.json')
        );
        console.log('UI-NODE CONNECTION: Loaded config from .env:', this.config);
      } catch (error) {
        console.warn('Failed to load config, using defaults');
        this.config = this.getDefaultConfig();
      }
    }
    return this.config;
  }

  getConfig(): AppConfig {
    return this.config || this.getDefaultConfig();
  }

  private getDefaultConfig(): AppConfig {
    return {
      NODE_API_PATH: '/api/',
      NODE_BASE_URL: 'http://localhost:5000',
      NODE_STATIC_URL: 'http://localhost:5000/static',
      ML_API_URL: 'http://localhost:5001/ml/',
      SKIP_TENANT_INIT: false,
      PRODUCTION: false,
      STAGE: 'dev',
      DEFAULT_TENANT_URL: 'sdlc-gen-ai.techm.com',
      ISG_ORGANIZATION_UNIT: 'ISG',
      ISG_BUSINESS_UNIT: 'Tech Mahindra ISG',
      ISG_COMPLIANCE_LEVEL: 'enterprise',
      ISG_AUDITING_ENABLED: true,
      ISG_SECURITY_HEADERS: true,
      ISG_DATA_RETENTION_DAYS: 90,
      ISG_ERROR_TRACKING: true
    };
  }
}