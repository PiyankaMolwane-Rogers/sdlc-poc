import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { AppConfigService } from 'src/app/app-config.service';
import { Tab } from 'src/app/shared/types/tenant.types';
import { Item, Row } from 'src/app/shared/types/view.types';
import { ViewService } from './view.service';
import { TranslateService } from '@ngx-translate/core';

@Component({
  selector: 'app-view',
  templateUrl: './view.component.html',
  styleUrls: ['./view.component.scss'],
  standalone: false,
})
export class ViewComponent implements OnInit {
  activeNav!: string;
  activeTab!: string;
  menuItems!: Tab[];
  inputItems!: Row[];
  outputItems!: Row[];
  requestId!: number;
  dataGenRequestId!: string;
  isLoading: boolean = true;
  showOutput: boolean = false;
  selectedIndex: number = 0;
  refreshOutputId: boolean = false; // to decide if output component should be refreshed
  helpURL!: string;
  finalError!: string;
  inputSectionWidth!: number;
  outputSectionWidth!: number;
  constructor(
    private route: ActivatedRoute,
    private appConfigService: AppConfigService,
    private viewService: ViewService,
    private router: Router,
    private translateService: TranslateService
  ) {}

  ngOnInit(): void {
    this.route.params.subscribe((data: any) => {
      this.activeNav = data.nav;
      const allTabs = this.appConfigService.getTabs(this.activeNav);
      this.menuItems = allTabs.filter(tab => tab.is_enabled);
      this.activeTab = this.route.snapshot.queryParamMap.get('tab') || '';
      this.selectedIndex = this.activeTab ? this.menuItems.findIndex(i => i.route === this.activeTab) : 0;
      if (!this.activeTab)
        this.router.navigate([], {
          queryParams: { tab: this.menuItems[0].route },
          relativeTo: this.route,
        });
    });

    this.route.queryParams.subscribe(data => {
      if (!data['tab']) {
        this.router.navigate([], {
          queryParams: { tab: this.menuItems[0].route },
          relativeTo: this.route,
        });
        return;
      }
      this.inputItems = [];
      this.outputItems = [];
      this.showOutput = false;
      this.activeTab = data['tab'];
      if (this.activeTab) this.getViewData(this.activeNav, this.activeTab);
      this.selectedIndex = this.activeTab ? this.menuItems.findIndex(i => i.route === this.activeTab) : 0;
      if (this.selectedIndex >= 0) {
        this.inputSectionWidth = this.menuItems[this.selectedIndex].input_span || 4;
        this.outputSectionWidth = 12 - this.inputSectionWidth;
      }
    });

    this.viewService.refreshShowOutput.subscribe(() => {
      this.showOutput = false;
    });
  }

  getViewData(nav: string, tab: string) {
    this.viewService.getView(nav, tab).subscribe(data => {
      this.viewService.setSelectedUrl(null);
      this.inputItems = data?.tab?.input_rows;
      this.dataGenRequestId = data?.request_id; // request id synthetic data gen
      this.viewService.setDataGenRequestId(this.dataGenRequestId);
      const outputrows = data?.tab?.output_rows.map((row: any) => row.items).flat();
      //don't hide the output on submit if chat is present
      this.refreshOutputId = outputrows.find((item: Item) => item.display_type === 'chat') ? true : false;
      console.log(this.refreshOutputId, 'refresh before submit');
      this.helpURL = data?.tab?.help_url;
      this.isLoading = false;
    });
  }

  onButtonClick(event: { item: Item; formData: any }) {
    switch (event.item.action_type) {
      case 'download':
        console.log('first download');
        break;
      default:
        this.submit(event.formData, this.activeNav, this.activeTab, event.item?.action_version);
        break;
    }
  }

  submit(data: any, nav: string, tab: string, version?: number) {
    // console.log(this.refreshOutputId, this.outputItems.length, 'refresh');
    this.showOutput = this.refreshOutputId && this.outputItems.length > 0 ? true : false;
    const formData = new FormData();
    for (const key in data) {
      if (data[key] === null) continue;
      if (Array.isArray(data[key])) {
        data[key].forEach((val: any) => {
          formData.append(key, val);
          console.log(formData, 'FORMDATA');
        });
      } else formData.append(key, data[key]);
    }

    this.viewService.process(formData, nav, tab, version).subscribe({
      next: (data: any) => {
        console.log('API Response:', data);
        this.showOutput = true;
        this.outputItems = data.data.output_rows;
        console.log('Output Items:', this.outputItems);
        this.requestId = data.request_id;
      },
      error: err => {
        this.showOutput = true;
        this.outputItems = [];
        this.finalError =
          this.translateService.instant(err?.error?.meta.message) || 'An error occurred, please try later!';
      },
    });
  }
}