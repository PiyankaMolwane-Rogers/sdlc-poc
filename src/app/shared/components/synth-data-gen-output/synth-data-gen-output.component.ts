import { Component, Input, OnInit } from '@angular/core';
import { Item } from '../../types/view.types';
import { ViewService } from 'src/app/pages/layout/view/view.service';
import { endpoints } from 'src/app/app-settings';
import { environment } from 'src/environments/environment';
import { AppConfigService } from 'src/app/app-config.service';

@Component({
  selector: 'app-synth-data-gen-output',
  templateUrl: './synth-data-gen-output.component.html',
  styleUrls: ['../synth-data-gen/synth-data-gen.component.scss', './synth-data-gen-output.component.scss'],
  standalone: false,
})
export class SynthDataGenOutputComponent implements OnInit {
  @Input() item!: Item;
  result!: any;
  headers!: any;
  showError = false;
  downloadUrl!: string;
  constructor(
    private viewService: ViewService,
    private appConfigService: AppConfigService
  ) {}

  ngOnInit(): void {
    if (this.item?.value && Array.isArray(this.item?.value) && this.item?.value.length > 0) {
      this.result = this.item.value;
      this.headers = Object.keys(this.item.value[0]).map((key: any) => ({
        field: key,
        header: key,
      }));
      const paramsObj = {
        tenant_url: this.appConfigService.tenantUrl,
        request_id: this.viewService.dataGenRequestId,
      };
      const searchParams = new URLSearchParams(paramsObj);
      this.downloadUrl = environment.apiURL + endpoints.datagenDownload + '?' + searchParams;
      console.log(this.downloadUrl, 'downloadUrldownloadUrl');
    } else this.showError = true;
  }
  // downloadCsv() {
  //   fetch(url, options)
  //     .then((res) => res.blob())
  //     .then((blob) => {
  //       var file = window.URL.createObjectURL(blob);
  //       window.location.assign(file);
  //     });
  // }
}
