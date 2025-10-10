import { Injectable } from '@angular/core';
import { environment } from '../../../environments/environment';

export enum LogLevel {
  ERROR = 0,
  WARN = 1,
  INFO = 2,
  DEBUG = 3,
}

@Injectable({
  providedIn: 'root',
})
export class LoggerService {
  private logLevel: LogLevel = environment.production ? LogLevel.ERROR : LogLevel.DEBUG;

  error(message: string, ...args: any[]): void {
    this.log(LogLevel.ERROR, 'ERROR', message, args);
  }

  warn(message: string, ...args: any[]): void {
    this.log(LogLevel.WARN, 'WARN', message, args);
  }

  info(message: string, ...args: any[]): void {
    this.log(LogLevel.INFO, 'INFO', message, args);
  }

  debug(message: string, ...args: any[]): void {
    this.log(LogLevel.DEBUG, 'DEBUG', message, args);
  }

  private log(level: LogLevel, levelName: string, message: string, args: any[]): void {
    if (level <= this.logLevel) {
      const timestamp = new Date().toISOString();
      const logMessage = `[${timestamp}] [${levelName}] [ISG] ${message}`;

      // ISG Compliance: Add organizational context
      const isgContext = environment.isgConfig ? {
        org: environment.isgConfig.organizationUnit,
        bu: environment.isgConfig.businessUnit
      } : {};

      switch (level) {
        case LogLevel.ERROR:
          console.error(logMessage, isgContext, ...args);
          break;
        case LogLevel.WARN:
          console.warn(logMessage, isgContext, ...args);
          break;
        case LogLevel.INFO:
          console.info(logMessage, isgContext, ...args);
          break;
        case LogLevel.DEBUG:
          console.debug(logMessage, isgContext, ...args);
          break;
      }
    }
  }
}
