import { Component, OnInit } from '@angular/core';
import { map } from 'rxjs';
import { AppConfigService } from 'src/app/app-config.service';
import { endpoints } from 'src/app/app-settings';
import { APIService } from 'src/app/shared/providers/api.service';
import { SessionService } from 'src/app/shared/providers/session.service';
import { ThemeService } from 'src/app/shared/providers/theme.service';
import { Navigation, Tenant } from 'src/app/shared/types/tenant.types';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-home',
  templateUrl: './home.component.html',
  styleUrls: ['./home.component.scss'],
  standalone: false,
})
export class HomeComponent implements OnInit {
  public navItems!: Navigation[];
  readonly assetURL: string;
  appLogo!: string;
  public navArray!: string[];
  video: any;

  constructor(
    private appConfigService: AppConfigService,
    private themeService: ThemeService,
    private apiService: APIService,
    private sessionService: SessionService,

  ) {
    this.assetURL = environment.assetURL;
  }
  types = [
    { label: 'Custom Model', value: 'Custom Model' },
    { label: 'SaaS Model', value: 'SaaS Model' },
  ];
  selectedType!: string;
  onTypeChange(event: any) {
    this.selectedType = event.value;
    this.sessionService.setSelectedType(this.selectedType);
    console.log(this.selectedType);
  }
  ngOnInit(): void {
    this.appLogo = 'assets/images/techm-amplifai-logo-unit.png';
    this.selectedType = this.sessionService.getSelectedType() || '';
    this.appConfigService.tenant.subscribe((tenant: any) => {
      this.video = tenant?.properties?.video_recording;
    });

    // if (sessionStorage.length === 0) {
    //   console.log("Session storage length",sessionStorage.length);
    //   window.location.href = 'https://internal-k8s-keycloak-keycloak-391f35e79c-670712217.ap-south-1.elb.amazonaws.com/admin/master/console/#/sdlc-dev/realm-settings/keys';
    //   // window.location.reload();
    // } else {
    //   // Check if the token exists in session storage
    //   const token = sessionStorage.getItem('token');
    //   if (!token) {
    //     console.log("Token is missing, redirecting to login page");
    //     window.location.href = 'https://internal-k8s-keycloak-keycloak-391f35e79c-670712217.ap-south-1.elb.amazonaws.com/admin/master/console/#/sdlc-dev/realm-settings/keys';
    //   }
    // }
    // this.apiService
    //   .get<any>(endpoints.getDashboard)
    //   .pipe(map((response) => response.data.navigation))
    //   .subscribe((data) => {
    //     this.navItems = data.map((nav) => ({
    //       ...nav,
    //       icon_logo: `${this.assetURL}/${theme}/${nav.icon_logo}`,
    //     }));
    //   });
    this.appConfigService.tenant.subscribe((tenant: any) => {
      this.navArray = tenant?.nav;
      this.themeService.currentTheme.subscribe(theme => {
        this.navItems = tenant?.navigation
          .filter((nav: any) => nav.is_enabled)
          .map((nav: any) => ({
            ...nav,
            icon_logo: `${this.assetURL}/${theme}/${nav.icon_logo}`,
          })) as Navigation[];
      });
    });
    // this.themeService.currentTheme.subscribe((theme) => {
    //   this.navItems = this.appConfigService.tenant?.navigation.map((nav: any) => ({
    //     ...nav,
    //     icon_logo: `${this.assetURL}/${theme}/${nav.icon_logo}`,
    //   }));
    // });
  }

  selectNav(navId: any, navName: any) {
    this.sessionService.setSelectNavId(navId);
    this.sessionService.setSelectedNavName(navName);
  }

  url_redirect = (str: string) => {
    window.open(
      str,
      '_blank' // <- This is what makes it open in a new window.
    );
  };

  logout() {
    console.log('Logout button clicked');
    this.sessionService.clearSession();
  }
}
