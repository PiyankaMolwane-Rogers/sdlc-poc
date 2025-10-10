import { Injectable } from '@angular/core';
import { endpoints } from 'src/app/app-settings';
import { APIService } from 'src/app/shared/providers/api.service';
import { LLMTask } from 'src/app/shared/types/tenant.types';

@Injectable({
  providedIn: 'root',
})
export class LLMComparisonService {
  constructor(private apiService: APIService) {}

  getTableData(task: any) {
    const options = {
      params: {
        ...task,
      },
    };
    return this.apiService.get(endpoints.llmComparison, options);
  }
  getTaskList() {
    return this.apiService.get<{ tasks: LLMTask[] }>(endpoints.llmComparisonTasks);
  }
}
