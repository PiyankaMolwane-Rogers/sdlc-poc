import { Component, OnInit } from '@angular/core';
import { KeycloakService } from 'keycloak-angular';
import { environment } from 'src/environments/environment.development';
import { AppConfigService } from 'src/app/app-config.service';
import { Router, NavigationStart } from '@angular/router';
import { PlatformLocation } from '@angular/common';

@Component({
  selector: 'app-landing',
  templateUrl: './landing.component.html',
  styleUrls: ['./landing.component.scss'],
})
export class LandingComponent implements OnInit {
  isKeycloakEnabled: boolean = environment.disableKeyCloak;

  constructor(
    private keycloak: KeycloakService,
    private appConfig: AppConfigService,
    private router: Router,
    private platformLocation: PlatformLocation
  ) {}

  async ngOnInit() {
    try {
      console.log('Checking login status...');
      const isLoggedIn = await this.keycloak.isLoggedIn();
      console.log('Checking whether logged in or not');

      if (isLoggedIn) {
        console.log('Session not expired', isLoggedIn);
        this.router.navigate(['/home'], { replaceUrl: true });
      } else {
        console.log('Session expired');
        // Stay on login page, do nothing
      }
    } catch (error) {
      console.error('Error checking login status', error);
      // Stay on login page, do nothing
    }
  }

  async login() {
    try {
      console.log('Initializing Keycloak...');
      await this.keycloak.init({
        config: {
          url: environment.keycloakApiURL,
          realm: environment.keycloakRealm,
          clientId: environment.keycloakClientId,
        },
        initOptions: {
          onLoad: 'login-required',
          silentCheckSsoRedirectUri: environment.silentCheckSsoRedirectUri,
          redirectUri: environment.keycloakRedirectURL,
          checkLoginIframe: false,
        },
      });
      console.log('Keycloak initialized.');

      console.log('Getting token...');
      const token = await this.keycloak.getToken();
      console.log('Token:', token);
      localStorage.setItem('token', token);
      sessionStorage.setItem('token', token);
      await this.appConfig.loadAppConfig();
      this.router.navigate(['/home'], { replaceUrl: true });

      console.log('Home component navigated');
    } catch (error) {
      console.error('Login failed', error);
    }
  }
}
