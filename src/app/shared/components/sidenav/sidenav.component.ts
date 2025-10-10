import { TranslateService } from '@ngx-translate/core';
import { Component, OnDestroy, OnInit, ViewChild } from '@angular/core';
import { Subject, takeUntil } from 'rxjs';
import { AppConfigService } from 'src/app/app-config.service';
import { environment } from 'src/environments/environment';
import { ThemeService } from '../../providers/theme.service';
import { Navigation } from '../../types/tenant.types';
import { SessionService } from '../../providers/session.service';
import { ViewService } from '../../../pages/layout/view/view.service';
import { ActivatedRoute, Router } from '@angular/router';
import { Tab } from 'src/app/shared/types/tenant.types';
import { MatSidenav } from '@angular/material/sidenav';
import { MatIconRegistry } from '@angular/material/icon';
import { DomSanitizer } from '@angular/platform-browser';

import { Sidebar } from 'primeng/sidebar';

@Component({
  selector: 'app-sidenav',
  templateUrl: './sidenav.component.html',
  styleUrls: ['./sidenav.component.scss'],
  standalone: false,
})
export class SidenavComponent implements OnInit, OnDestroy {
  @ViewChild(MatSidenav) sidenav!: MatSidenav;
  public navItems!: Navigation[];
  readonly assetURL: string;
  destroy$ = new Subject();
  selectedNav: any;
  route: any;
  firstNav!: any;
  appLogo!: string;
  sdlcLogo!: string;
  menuLogo!: string;
  opened: boolean = true;
  events: string[] = [];
  activeNav!: string;
  activeTab!: string;
  menuItems!: Tab[];
  selectedLogo!: string;
  selectedIndex: number = 0;
  isExpanded: boolean = true;
  pass!: boolean;
  selectedNavItem: any;
  constructor(
    private appConfigService: AppConfigService,
    private themeService: ThemeService,
    private sessionService: SessionService,
    private viewService: ViewService,
    private router: Router,
    private matIconRegistry: MatIconRegistry,
    private domSanitizer: DomSanitizer,
    private translateService: TranslateService
  ) {
    this.assetURL = environment.assetURL;
  }

  ngOnInit(): void {
    this.appLogo = 'assets/images/techm-amplifai-logo-unit.png';
    this.menuLogo = 'assets/images/menu.svg';
    this.sessionService.selectedNavId$.subscribe(result => {
      this.firstNav = result;
      this.selectedNavItem = this.firstNav - 1;
    });
    this.sessionService.isExpanded$.subscribe(result => {
      this.isExpanded = result;
    });
    // isExpanded!: boolean=false

    this.themeService.currentTheme.pipe(takeUntil(this.destroy$)).subscribe(theme => {
      this.sdlcLogo = `${this.assetURL}/${theme}/SDLC.svg`;
      this.menuLogo = `${this.assetURL}/${theme}/sidebar.svg`;
      this.appConfigService.tenant.subscribe((tenant: any) => {
        this.navItems = tenant?.navigation
          .filter((nav: any) => nav.is_enabled)
          .map((nav: any) => ({
            ...nav,
            icon_logo: `${this.assetURL}/${theme}/sidenav/${nav.icon_logo}`,
            isActive: nav.nav_id == this.firstNav ? true : false,
            selectedNav: `${this.assetURL}/${theme}/sidenav/${nav.icon_logo}`,
          }));
      });
    });
    this.viewService._selectedNavItem.subscribe(result => {
      if (result.length > 0) {
        this.navItems = result;
        // this.registerIcons()
        this.selectedLogo = this.navItems[0].updated_icon_name;
        this.activeNav = result[0]?.name;
        this.menuItems = this.getTabs(this.activeNav);
        this.activeTab = this.route.snapshot.queryParamMap.get('tab') || '';
        this.selectedIndex = this.activeTab ? this.menuItems.findIndex(i => i.name === this.activeTab) : 0;
        if (this.activeNav && !this.activeTab)
          this.router.navigate([], {
            queryParams: { nav: this.activeNav, tab: this.menuItems[0].name },
            relativeTo: this.route,
          });
      }
    });
  }
  ngOnDestroy(): void {
    this.destroy$.next(true);
    this.destroy$.complete();
  }
  toggleNav(nav_id: any, navName: any) {
    this.selectedNavItem = nav_id;
    this.navItems = this.navItems.map(nav => ({
      ...nav,
      isActive: nav.nav_id == nav_id ? true : false,
    }));
    this.sessionService.setSelectedNavName(navName);
  }
  onClick(logo: string, index: number) {
    console.log(this.selectedNavItem, 'NAVVVVVVVV');
    this.viewService.setSelectedDashboard(false);
    this.selectedLogo = logo;
    this.activeNav = this.navItems[index].name;
    this.menuItems = this.navItems[index].tabs;
    this.activeTab = this.navItems[index].tabs[0].name;
    const nav = this.navItems[index].name;
    this.router.navigate([], {
      queryParams: { nav: nav, tab: this.activeTab },
      relativeTo: this.route,
    });
  }

  getTabs(navRoute: string) {
    return this.navItems.filter(nav => nav.name === navRoute)[0].tabs;
  }

  sidebarVisible: boolean = true;
  // isExpanded: boolean = false;

  textTransform = (str: string) => {
    //split the word at length 100 and join with <br>
    //  const text=str.slice(100).join('<br>');
    return this.translateService.instant(str);
    //  return conStr.match(/.{1,24}/g).join('<br>');
  };
}
