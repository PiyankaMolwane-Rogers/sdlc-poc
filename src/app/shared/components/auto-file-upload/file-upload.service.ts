import { Injectable } from '@angular/core';
import { APIService } from '../../providers/api.service';
import { SessionService } from '../../providers/session.service';
import { endpoints } from 'src/app/app-settings';

@Injectable({
  providedIn: 'root',
})
export class FileUploadService {
  constructor(
    private apiService: APIService,
    private sessionService: SessionService
  ) {}

  uploadFile(formData: any, nav: string, tab: string) {
    const options = {
      params: { nav, tab },
    };
    formData.append('session_id', this.sessionService.sessionId);
    return this.apiService.post(endpoints.autoUpload, formData, options);
  }
}
