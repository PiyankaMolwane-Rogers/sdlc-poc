import { Component, OnInit, Output, EventEmitter, Input } from '@angular/core';
import { Router } from '@angular/router';
import { TranslateService } from '@ngx-translate/core';
import { ThemeService } from '../../providers/theme.service';
import { AppConfigService } from 'src/app/app-config.service';
import { SessionService } from 'src/app/shared/providers/session.service';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
  styleUrls: ['./header.component.scss'],
  standalone: false,
})
export class HeaderComponent implements OnInit {
  appLogo!: string;
  themeVal!: string;
  headerOptions: any;
  navName!: string;
  currentURL!: string;
  ishome: boolean = false;
  expand!: any;
  selectedModel!: any;
  assetURL: any;
  isExpanded = true;
  video: any;
  stage: any;

  constructor(
    private router: Router,
    public translationSvc: TranslateService,
    private themeService: ThemeService,
    private appConfigService: AppConfigService,
    private sessionService: SessionService
  ) {
    this.assetURL = environment.assetURL;
    this.stage = environment.stage ? environment.stage : 'dev';
  }
  ngOnInit() {
    this.expand = this.sessionService.isExpanded$.value;
    console.log(this.expand);
    // this.currentURL= window.location.pathname;
    // if(this.currentURL==='/'){
    //   this.ishome=true;
    // }
    this.sessionService.selectedNavName$.subscribe(result => {
      this.navName = result;
    });
    //  this.setTranslation();
    this.appLogo = 'assets/images/techm-amplifai-logo-unit.png';
    this.themeVal = this.themeService.currentTheme.value;
    this.themeService.currentTheme.subscribe(theme => {
      this.themeVal = theme;
    });
    this.headerOptions = this.appConfigService.tenantHeaderOptions;
    console.log(this.headerOptions);
    // console.log(this.appConfigService.tenant.navigation[0].model_selection,'54545465ruygiaufhsiudfhsdkhf', typeof this.appConfigService.tenant.navigation[0].model_selection);
    // console.log(this.navName,'NAV NAME');

    // this.selectModel = JSON.parse(this.appConfigService.tenant.navigation[0].model_selection||'{}');

    this.appConfigService.tenant.subscribe((tenant: any) => {
      // this.selectModel = JSON.parse(tenant.navigation[0].model_selection);
      this.video = tenant?.properties?.video_recording;
    });

    const modelDropdown = this.headerOptions.filter(option => option.type === 'dropdown')[0];
    this.selectedModel = modelDropdown.defaultValue;
    console.log('selected model', this.selectedModel);
    this.onModelChange(this.selectedModel);
  }
  changeTheme() {
    this.appLogo =
      this.themeVal === 'dark' ? 'assets/images/techm-amplifai-logo-unit.png' : 'assets/images/techm-amplifai-logo.png';
    this.themeVal = this.themeVal === 'dark' ? 'light' : 'dark';
    this.themeService.switchTheme(this.themeVal);
  }
  // goToDashboard() {
  //   const dashboardURL = environment.analyticsDashboardURL;
  //   const tenant_url = this.appConfigService.tenantUrl;
  //   const url = `${dashboardURL}?tenant_url=${tenant_url}&theme=${this.themeVal}`;
  //   window.open(url, '_blank');
  // }
  routernavigate = (str: string) => {
    this.router.navigate(str.split(','), {
      queryParams: { tenant_url: this.appConfigService.tenantUrl },
    });
  };
  url_redirect = (str: string) => {
    window.open(
      str,
      '_blank' // <- This is what makes it open in a new window.
    );
  };
  goTo(routingType: string, route: string, isThemeNeeded: boolean) {
    if (routingType == 'url_redirect') {
      if (isThemeNeeded) {
        route = route + `&theme=${this.themeVal}`;
      }
      console.log('ROUTE', route);
      this.url_redirect(route);
    } else {
      this.routernavigate(route);
    }
  }
  onModelChange(model: string) {
    this.sessionService.setSelectedLLMModel(model);
  }
  toggleSidebar() {
    this.isExpanded = !this.isExpanded;
    this.sessionService.expanded(this.isExpanded);
  }
}