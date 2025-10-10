import { Component, Input, OnDestroy, OnInit } from '@angular/core';
import { Item, RequestItem, Row } from 'src/app/shared/types/view.types';
import { environment } from 'src/environments/environment';
import { ViewService } from '../view.service';
import { FormControl, FormGroup, Validators } from '@angular/forms';
import { MessageService } from 'primeng/api';
import { TranslateService } from '@ngx-translate/core';
import { PrimeIcons } from 'primeng/api';
import { KeyValue } from '@angular/common';
import { ActivatedRoute } from '@angular/router';
import { DomSanitizer, SafeResourceUrl } from '@angular/platform-browser';
import { AppConfigService } from 'src/app/app-config.service';

@Component({
  selector: 'app-gen-ai-output',
  templateUrl: './gen-ai-output.component.html',
  styleUrls: ['./gen-ai-output.component.scss'],
  standalone: false,
})
export class GenAiOutputComponent implements OnInit, OnDestroy {
  @Input() inputItems!: Row[];
  @Input() outputItems!: Row[];
  @Input() finalError!: string;
  @Input() requestId!: number | RequestItem[];
  assetURL!: string;
  templateUrl!: string;
  feedbackSubmit!: boolean;
  feedbackForm!: FormGroup;
  url!: string;
  tabName: any;
  src!: SafeResourceUrl;
  tenantUrl!: string;
  data: any;
  viewModes: { [key: string]: string } = {};

  constructor(
    private appConfigService: AppConfigService,
    private viewService: ViewService,
    private messageService: MessageService,
    private translateService: TranslateService,
    private route: ActivatedRoute,
    public sanitizer: DomSanitizer
  ) {
    this.feedbackForm = new FormGroup({
      rating: new FormControl(null, [Validators.required, Validators.max(5), Validators.min(0)]),
      feedback: new FormControl('', [Validators.required, Validators.minLength(6)]),
    });
  }

  ngOnInit() {
    this.route.queryParams.subscribe(params => {
      this.tabName = params['tab'];
    });

    this.assetURL = environment.assetURL;
    this.templateUrl = environment.templateURL;
    this.feedbackSubmit = false;
    this.viewService._selectedUrl.subscribe(result => {
      try {
        this.tenantUrl = this.appConfigService.tenantUrl;
        if (result) {
          const originalUrl = new URL(result);
          this.url = originalUrl.hostname.split('.').join('-');

          let filteredArray: any = this.outputItems.reduce((acc: any, element: any) => {
            return [
              ...acc,
              ...element.items.map((obj: any) =>
                obj.value != undefined || obj.value?.length > 0
                  ? `${this.translateService.instant(obj.label)}:${obj.value}`
                  : ''
              ),
            ];
          }, []);
          filteredArray = filteredArray.filter((item: any) => item && item.length > 0);
          const params = new URLSearchParams();
          filteredArray.forEach((obj: any) => {
            params.append('para_data', obj);
          });
          let apiUrl = `${this.templateUrl}website/templates?url=${this.url}&tenant_url=${this.tenantUrl}`;
          if (params.toString().length > 0) {
            apiUrl = apiUrl + `&${params.toString()}`;
          }
          this.src = this.sanitizer.bypassSecurityTrustResourceUrl(apiUrl);
        }
      } catch (err) {
        console.log('error', err);
      }
    });
  }
  onClick(item: Item) {}

  // updateRating(rating: number) {
  //   // Update the rating value in the feedbackForm immediately.
  //   this.feedbackForm.get('rating')?.setValue(rating);

  //   // Handle the server response as needed.
  //   this.viewService
  //     .updateRating({
  //       request_id: this.requestId,
  //       rating: rating,
  //     })
  //     .subscribe(
  //       (response) => {
  //         console.log('Update Rating Response:', response);
  //       },
  //       (error) => {
  //         console.error('Error updating rating:', error);
  //       }
  //     );
  // }

  // feedbackclick() {
  //   // console.log("Form values: ", this.feedbackForm.value);
  //   this.viewService
  //     .submitFeedback({
  //       request_id: this.requestId,
  //       ...this.feedbackForm.value,
  //     })
  //     .subscribe({
  //       next: (data) => {
  //         this.messageService.add({
  //           severity: 'success',
  //           detail: this.translateService.instant('FEEDBACK_SUCCESS'),
  //           styleClass: 'c-toast-success',
  //         });
  //         this.feedbackSubmit = true;
  //       },
  //       error: (err) => {
  //         this.messageService.add({
  //           severity: 'error',
  //           detail: this.translateService.instant('GENERIC_ERR'),
  //           styleClass: 'c-toast-error',
  //         });
  //       },
  //     });
  // }

  originalOrder = (a: KeyValue<number, string>, b: KeyValue<number, string>): number => {
    return 0;
  };
  updateSaveMarkdown(event: any) {
    console.log('Received from save', event);
    this.viewService.updateResponse(event).subscribe({
      next: (response: any) => {
        console.log('Update Rating Response:', response);
        this.messageService.add({
          detail: response.message,
          severity: 'success',
          icon: PrimeIcons.CHECK,
          styleClass: 'c-toast-success',
          life: 3000,
          closable: true,
        });
      },
      error: () => {
        console.log('Error updating response');
      },
    });
  }

  downloadMd($event: string) {
    this.viewService.downloadMd($event);
  }
  downloadMdArray($event: any) {
    console.log('Download Md Array', $event);
    this.viewService.downloadMdArray($event);
  }
  commitCode($event: any) {
    const data = { ...$event, id: this.requestId };
    this.viewService.commitCode(data).subscribe({
      next: (res: any) => this.messageService.add({ detail: res.message, severity: 'success' }),
      error: err => this.messageService.add({ detail: err?.error?.message, severity: 'error' }),
    });
  }
  onWorkItemSubmit($event: any, item: Item) {
    if (!item.action) return;
    this.viewService.workItemSubmit($event, item.action).subscribe({
      next: (res: any) => this.messageService.add({ detail: res.message, severity: 'success' }),
      error: err => this.messageService.add({ detail: err?.error?.message, severity: 'error' }),
    });
  }
  toggleView(itemId: string) {
    this.viewModes[itemId] = this.viewModes[itemId] === 'table' ? 'text' : 'table';
  }

  getViewMode(itemId: string): string {
    return this.viewModes[itemId] || 'table';
  }

  ngOnDestroy(): void {}
}
