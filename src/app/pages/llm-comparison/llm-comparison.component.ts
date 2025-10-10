import { Component, OnInit } from '@angular/core';
import { LLMComparisonService } from './llm-comparison.service';
import { MessageService } from 'primeng/api';

@Component({
  selector: 'app-llm-comparison',
  templateUrl: './llm-comparison.component.html',
  styleUrls: ['./llm-comparison.component.scss'],
  standalone: false,
})
export class LlmComparisonComponent implements OnInit {
  rows: any;
  columns: any;
  filterColumns: any;
  taskoptions!: string[];
  m1options!: any;
  m2options!: string[];
  placeholder!: string;
  options!: any;
  task!: any;
  model1!: string;
  model2!: string;
  isData!: boolean;
  data: any[] = [];
  constructor(
    private llmService: LLMComparisonService,
    private messageService: MessageService
  ) {
    this.rows = [];
    this.columns = [];
    this.placeholder = 'Select task';
    this.isData = false;
  }
  ngOnInit(): void {
    this.llmService.getTaskList().subscribe({
      next: data => {
        this.taskoptions = data.tasks.map(({ task }) => task);
        this.options = data;
      },
      error: err => {
        this.handleError(err);
      },
    });
  }

  taskOptionChange() {
    this.m1options = this.options.tasks.filter(({ task }: any) => task == this.task).map(({ model1 }: any) => model1);
  }

  m1Change() {
    this.m2options = this.options.tasks
      .filter(({ task, model1 }: any) => task == this.task && model1 == this.model1)
      .map(({ model2 }: any) => model2);
  }
  m2Change() {
    if (this.task && this.model1 && this.model2) {
      const inp = { task: this.task, model1: this.model1, model2: this.model2 };
      this.llmService.getTableData(inp).subscribe({
        next: ({ tableData, tableColumns, filterColumns }: any) => {
          this.rows = tableData;
          this.columns = tableColumns;
          this.filterColumns = filterColumns;
          this.isData = true;
        },
        error: err => {
          this.handleError(err);
        },
      });
    }
    this.refreshDropdowns();
  }
  refreshDropdowns() {
    this.task = [];
    this.m1options = [];
  }
  showPaginator(): boolean {
    return this.data.length >= 10;
  }
  handleError(err: any) {
    this.messageService.add({
      severity: 'error',
      summary: 'Get API Error',
      detail: err?.error?.message || 'An error occurred, please try later!',
    });
  }

  // showAll = true;
  // limitSelection = false;
  // limitShow = false;
  // disableBangalore = true;
  // showFilter = true;
  // cities = [
  //   // { item_id: 1, item_text: 'New DelhiDelhiDelhi DelhiDelhiDelhi' },
  //   // { item_id: 2, item_text: 'Mumbai' },
  //   // { item_id: 3, item_text: 'Bangalore', isDisabled: this.disableBangalore },
  //   // { item_id: 4, item_text: 'Pune' },
  //   // { item_id: 5, item_text: 'Chennai' },
  //   // { item_id: 6, item_text: 'Navsari' },
  //   'New',
  //   'Mumbai',
  //   'Bangalore',
  //   'Pune',
  //   'Chennai',
  //   'Navsari',
  // ];
  // dropdownSettings = {
  //   singleSelection: false,
  //   defaultOpen: false,
  //   idField: 'item_id',
  //   textField: 'item_text',
  //   selectAllText: 'Select All',
  //   unSelectAllText: 'UnSelect All',
  //   enableCheckAll: this.showAll,
  //   itemsShowLimit: 3,
  //   limitSelection: 3,
  //   allowSearchFilter: this.showFilter,
  // };

  // selectedCities!: any[];
  // cities2 = [
  //   { name: 'New York', code: 'NY' },
  //   { name: 'Rome', code: 'RM' },
  //   { name: 'London', code: 'LDN' },
  //   { name: 'Istanbul', code: 'IST' },
  //   { name: 'Paris', code: 'PRS' },
  // ];
}
