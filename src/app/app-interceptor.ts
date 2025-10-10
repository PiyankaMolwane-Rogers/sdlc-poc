import { Injectable } from '@angular/core';
import {
  HttpEvent,
  HttpInterceptor,
  HttpHandler,
  HttpRequest,
  HttpResponse,
  HttpErrorResponse,
} from '@angular/common/http';
import { NgxSpinnerService } from 'ngx-spinner';
import { Observable, throwError } from 'rxjs';
import { map, catchError } from 'rxjs/operators';
import { AppConfigService } from './app-config.service';
import { KeycloakService } from 'keycloak-angular';
import { environment } from 'src/environments/environment';
// import { KeycloakLocalService } from './shared/auth/auth.service';

@Injectable()
export class AppInterceptor implements HttpInterceptor {
  constructor(
    private spinner: NgxSpinnerService,
    private appConfigService: AppConfigService
    // private keycloakService: KeycloakService,
    // private keycloakLocalService: KeycloakLocalService
  ) {}

  intercept(req: HttpRequest<any>, next: HttpHandler): Observable<HttpEvent<any>> {
    let storedToken;
    if (/\/api\//.test(req.url)) {
      console.log('HTTP INTERCEPTOR: Detected API call to Node');
      console.log('UI-NODE CONNECTION: Request URL', req.url);
      this.spinner.show();
    }
    // if (this.keycloakService.isLoggedIn()) {
    //   this.keycloakService.getToken().then(token =>
    //     storedToken = token
    //     )
    // } else {
    if (sessionStorage.getItem('token')) {
      storedToken = sessionStorage.getItem('token');
    }
    // }
    // ISG Security Headers
    const securityHeaders: any = {};
    if (environment.isgConfig?.securityHeaders) {
      securityHeaders['X-Content-Type-Options'] = 'nosniff';
      securityHeaders['X-Frame-Options'] = 'DENY';
      securityHeaders['X-XSS-Protection'] = '1; mode=block';
      securityHeaders['Referrer-Policy'] = 'strict-origin-when-cross-origin';
    }
    if (storedToken) {
      securityHeaders['Authorization'] = `Bearer ${storedToken}`;
    }

    const modifiedReq = this.appConfigService.tenantUrl
      ? req.clone({
          params: req.params.append('tenant_url', this.appConfigService.tenantUrl),
          setHeaders: securityHeaders
        })
      : req.clone({ setHeaders: securityHeaders });
    
    if (/\/api\//.test(req.url)) {
      console.log('UI-NODE CONNECTION: Modified request with headers and tenant', modifiedReq.url);
    }
    return next.handle(modifiedReq).pipe(
      map((event: HttpEvent<any>) => {
        if (event instanceof HttpResponse) {
          this.spinner.hide();
        }
        return event;
      }),
      catchError((error: HttpErrorResponse) => {
        this.spinner.hide();
        const started = Date.now();
        const elapsed = Date.now() - started;
        console.log(`Request for ${req.urlWithParams} failed after ${elapsed} ms.`);
        console.log(error);
        if (error.status === 401) {
          sessionStorage.removeItem('token');
          // this.keycloakLocalService.loginKeycloak();
        }

        return throwError(error);
      })
    );
  }
}
