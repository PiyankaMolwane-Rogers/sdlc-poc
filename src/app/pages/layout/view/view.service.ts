import { Injectable } from '@angular/core';
import { endpoints } from 'src/app/app-settings';
import { APIService } from 'src/app/shared/providers/api.service';
import { AppConfigService } from 'src/app/app-config.service';
import { BehaviorSubject, Subject, map } from 'rxjs';
import { Feedback, CommitInput } from 'src/app/shared/types/view.types';
import { environment } from 'src/environments/environment';
import { SessionService } from 'src/app/shared/providers/session.service';

@Injectable({
  providedIn: 'root',
})
export class ViewService {
  constructor(
    private apiService: APIService,
    private appConfigService: AppConfigService,
    private sessionService: SessionService
  ) {}

  _selectedUrl: BehaviorSubject<any> = new BehaviorSubject<any>({});
  _selectedNavItem: BehaviorSubject<any> = new BehaviorSubject<any>([]);
  _dashboard: BehaviorSubject<any> = new BehaviorSubject<boolean>(false);
  refreshShowOutput: Subject<any> = new Subject();
  dataGenRequestId!: string;

  getView(nav: string, tab: string) {
    const options = {
      params: {
        nav,
        tab,
      },
    };

    return this.apiService.get<any>(endpoints.getView, options).pipe(map(response => response.data));
  }

  process(formData: any, nav: string, tab: string, version?: number) {
    const options = {
      params: { nav, tab },
    };
    formData.append('__model', this.sessionService.getSelectedLLMModel());
    const endpoint = version && version == 2 ? endpoints.processCompare : endpoints.process;
    return this.apiService.post(endpoint, formData, options, [], 'Submit call', '');
  }
  revise(formData: any) {
    return this.apiService.post(endpoints.revise, formData);
  }
  submitFeedback(feedbackData: Feedback) {
    return this.apiService.post(endpoints.feedback, feedbackData, {}, [], 'Feedback call');
  }

  updateRating(ratingData: { request_id: any; rating: number }) {
    return this.apiService.post(endpoints.rating, ratingData, {}, [], 'Update rating call');
  }
  setSelectedUrl(data: any) {
    this._selectedUrl.next(data);
  }

  refreshOutput() {
    this.refreshShowOutput.next(1);
  }
  setSelectedNavItem(data: any) {
    this._selectedNavItem.next(data);
  }
  setSelectedDashboard(data: any) {
    this._dashboard.next(data);
  }

  setDataGenRequestId(qid: string) {
    this.dataGenRequestId = qid;
  }
  downloadMd(event: any) {
    const id = event;
    window.open(
      `${environment.apiURL}/${this.apiService.parseParams(endpoints.datagenMdDownload)}?id=${id}&tenant_url=${this.appConfigService.tenantUrl}`,
      '_blank'
    );
  }
  downloadMdArray(event: any) {
    const id = event;
    window.open(
      `${environment.apiURL}/${this.apiService.parseParams(endpoints.datagenMdDownload)}?id=${id}&ismerge=1&tenant_url=${this.appConfigService.tenantUrl}`,
      '_blank'
    );
  }
  updateOutput(nav: string, tab: string, OutputData: any, requestId: any) {
    const options = {
      params: { nav, tab, request_id: requestId },
    };
    return this.apiService.post(endpoints.updateOutput, OutputData, options, [], 'Update Output call');
  }
  updateResponse(data: any) {
    const { id, content } = data;
    return this.apiService.post(
      endpoints.updateResponse,
      { request_id: id, content: content },
      {},
      [],
      'Update Response'
    );
  }
  commitCode(data: CommitInput) {
    return this.apiService.post(endpoints.commitCode, data);
  }
  workItemSubmit(data: any, endpoint: string) {
    return this.apiService.post(endpoint, data);
  }
}
