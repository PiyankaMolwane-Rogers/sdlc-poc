import { Injectable } from '@angular/core';
import { ActivatedRouteSnapshot, Router, RouterStateSnapshot } from '@angular/router';
import { KeycloakAuthGuard, KeycloakService } from 'keycloak-angular';
import { SessionService } from '../providers/session.service';
import { environment } from 'src/environments/environment.development';

@Injectable({
  providedIn: 'root',
})
export class AuthGuard extends KeycloakAuthGuard {
  constructor(
    router: Router,
    protected readonly keycloak: KeycloakService,
    private sessionService: SessionService
  ) {
    super(router, keycloak);
  }

  public async isAccessAllowed(route: ActivatedRouteSnapshot, state: RouterStateSnapshot) {
    if (!this.authenticated) {
      if (environment.keycloakRedirectURL) {
        window.location.href = environment.keycloakRedirectURL;
      } else {
        this.router.navigate(['/']);
      }
      return false;
    }

    if (await this.keycloak.isLoggedIn()) {
      console.log('User is logged in with Keycloak.');
      try {
        const token = await this.keycloak.getToken();
        this.handleToken(token);

        const keycloakInstance = this.keycloak.getKeycloakInstance();
        this.handleKeycloakInstance(keycloakInstance);
      } catch (error) {
        console.error('Error accessing Keycloak instance', error);
      }
      return true;
    }
    return false;
  }

  private handleToken(token: string | null) {
    if (token) {
      console.log('Token found:', token);
      localStorage.setItem('token', token);
    } else {
      console.log('Failed to receive token from Keycloak.');
    }
  }

  private handleKeycloakInstance(keycloakInstance: any) {
    if (keycloakInstance && keycloakInstance.resourceAccess) {
      console.log('Resource access found:', keycloakInstance.resourceAccess);
    } else {
      console.error('Keycloak instance or resource access is undefined.');
    }
  }
}

@Injectable({
  providedIn: 'root',
})
export class KeycloakLocalService {
  constructor(
    protected readonly keycloak: KeycloakService,
    private router: Router
  ) {}

  public async logoutKeycloak() {
    console.log('Logging out...');
    await this.keycloak
      .logout()
      .then(() => {
        console.log('Keycloak logout successful.');

        // Check and clear Keycloak token
        const keycloakToken = this.keycloak.getToken();
        console.log('Keycloak token before clearing:', keycloakToken);
        this.keycloak.clearToken();
        console.log('Keycloak token cleared.');
        console.log('Keycloak token after clearing:', this.keycloak.getToken());

        // Check and clear cookies
        console.log('Cookies before clearing:', document.cookie);
        this.clearAllCookies();
        console.log('All cookies cleared.');
        console.log('Cookies after clearing:', document.cookie);

        // Check and clear local storage token
        console.log('Local storage token before removing:', localStorage.getItem('token'));
        localStorage.removeItem('token');
        console.log('Local storage token removed.');
        console.log('Local storage token after removing:', localStorage.getItem('token'));

        // Adding a delay of 4 seconds (4000 milliseconds) before navigating
        setTimeout(() => {
          this.router.navigate(['/'], { replaceUrl: true }).then(() => {
            console.log('Navigated to home page.');
            // Clear the browser history
            window.history.pushState(null, '', window.location.href);
            console.log('Browser history cleared.');
          });
        }, 4000); // 4 seconds delay
      })
      .catch(error => {
        console.error('Error during Keycloak logout:', error);
      });
  }

  private clearAllCookies() {
    const cookies = document.cookie.split(';');
    for (const cookie of cookies) {
      const eqPos = cookie.indexOf('=');
      const name = eqPos > -1 ? cookie.substr(0, eqPos) : cookie;
      document.cookie = name + '=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';
    }
  }
}
