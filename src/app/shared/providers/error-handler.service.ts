import { Injectable, ErrorHandler } from '@angular/core';
import { LoggerService } from './logger.service';
import { environment } from 'src/environments/environment';

@Injectable({
  providedIn: 'root',
})
export class GlobalErrorHandler implements ErrorHandler {
  constructor(private logger: LoggerService) {}

  handleError(error: any): void {
    const errorMessage = error?.message || 'An unexpected error occurred';
    const errorStack = error?.stack || '';

    const errorLog = {
      message: errorMessage,
      stack: errorStack,
      timestamp: new Date().toISOString(),
      url: window.location.href,
      userAgent: navigator.userAgent,
      // ISG Audit Fields
      organizationUnit: environment.isgConfig?.organizationUnit,
      businessUnit: environment.isgConfig?.businessUnit,
      severity: 'CRITICAL',
      errorId: this.generateErrorId()
    };

    this.logger.error('Global Error Handler:', errorLog);

    // ISG Audit Trail
    if (environment.isgConfig?.auditingEnabled) {
      this.logToAuditTrail(errorLog);
    }

    if (typeof error === 'object' && error !== null) {
      console.error('Error details:', error);
    }
  }

  private generateErrorId(): string {
    return `ERR-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }

  private logToAuditTrail(errorLog: any): void {
    const auditLogs = JSON.parse(sessionStorage.getItem('isg_audit_logs') || '[]');
    auditLogs.push({ ...errorLog, eventType: 'ERROR' });
    sessionStorage.setItem('isg_audit_logs', JSON.stringify(auditLogs));
  }
}
