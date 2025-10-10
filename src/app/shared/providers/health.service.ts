import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { environment } from '../../../environments/environment';

export interface HealthStatus {
  status: 'UP' | 'DOWN';
  timestamp: string;
  version: string;
  environment: string;
  services: {
    api: 'UP' | 'DOWN';
    keycloak: 'UP' | 'DOWN';
  };
}

@Injectable({
  providedIn: 'root',
})
export class HealthService {
  constructor(private http: HttpClient) {}

  getHealthStatus(): Observable<HealthStatus> {
    return of({
      status: 'UP',
      timestamp: new Date().toISOString(),
      version: '0.0.1',
      environment: environment.stage,
      services: {
        api: 'UP',
        keycloak: environment.disableKeyCloak ? 'DOWN' : 'UP',
      },
    });
  }
}
