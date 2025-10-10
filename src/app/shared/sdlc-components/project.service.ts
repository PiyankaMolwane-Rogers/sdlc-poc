import { Injectable } from '@angular/core';
import { APIService } from '../providers/api.service';
import { endpoints } from 'src/app/app-settings';
import { map } from 'rxjs';

@Injectable({
  providedIn: 'root',
})
export class ProjectService {
  constructor(private apiService: APIService) {}

  getProjectList() {
    return this.apiService.get<any>(endpoints.getProjectList).pipe(map(response => response.project_list));
  }

  getWorkPackages(provider: string, projectName: string, endpoint) {
    const options = {
      params: {
        provider,
        projectName,
      },
    };
    return this.apiService.get<any>(endpoint, options).pipe(map(response => response.data));
  }
}
