import { Injectable, Input } from '@angular/core';
import { BehaviorSubject } from 'rxjs';
import { v4 as uuid4 } from 'uuid';

import { environment } from 'src/environments/environment';

@Injectable({
  providedIn: 'root',
})
export class SessionService {
  _userRoles: BehaviorSubject<any> = new BehaviorSubject<any>([]);
  sessionId!: string;
  constructor() {}

  @Input() selectedType: string | null = null;
  generateSessionId() {
    this.sessionId = uuid4();
    console.log('generatedSessionId', this.sessionId);
    // ISG Audit Trail
    if (environment.isgConfig?.auditingEnabled) {
      this.logAuditEvent('SESSION_CREATED', { sessionId: this.sessionId });
    }
  }

  private logAuditEvent(event: string, data: any) {
    const auditLog = {
      timestamp: new Date().toISOString(),
      event,
      data,
      organizationUnit: environment.isgConfig?.organizationUnit,
      businessUnit: environment.isgConfig?.businessUnit
    };
    console.log('ISG Audit Log:', auditLog);
    // Store audit logs for ISG compliance
    const existingLogs = JSON.parse(sessionStorage.getItem('isg_audit_logs') || '[]');
    existingLogs.push(auditLog);
    sessionStorage.setItem('isg_audit_logs', JSON.stringify(existingLogs));
  }

  selectedLLMModel$ = new BehaviorSubject<string>('');
  selectedType$ = new BehaviorSubject<string>('');
  selectedNavId$ = new BehaviorSubject<string>('');
  setSelectedType(type: string) {
    this.selectedType$.next(type);
  }

  // private previousToken: string | null = null;

  clearSession() {
    console.log('Clearing session storage and local storage');
    sessionStorage.clear();
    localStorage.clear();
    
    // Clear all cookies
    document.cookie.split(';').forEach(c => {
      document.cookie = c.trim().split('=')[0] + '=;expires=Thu, 01 Jan 1970 00:00:00 UTC;path=/';
    });
    
    console.log('Session cleared successfully');
  }
  private preventBackNavigation() {
    window.history.forward();
    setTimeout(() => window.history.forward(), 0);
    window.onunload = function () {
      return null;
    };
  }

  selectedNavName$ = new BehaviorSubject<string>('');
  setSelectedNavName(type: string) {
    this.selectedNavName$.next(type);
  }

  isExpanded$ = new BehaviorSubject<boolean>(true);
  expanded(type: boolean) {
    this.isExpanded$.next(type);
  }

  getSelectedType(): string | null {
    return this.selectedType$.getValue() || this.selectedType;
  }

  getSelectedLLMModel(): string {
    return this.selectedLLMModel$.getValue();
  }

  setSelectedLLMModel(model: string) {
    this.selectedLLMModel$.next(model);
  }

  setSelectNavId(navId: string) {
    this.selectedNavId$.next(navId);
  }

  setUserRoles(data: any[]) {
    this._userRoles.next(data);
  }
}
