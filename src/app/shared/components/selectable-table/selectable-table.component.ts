import { Component, OnInit, Input, Output, EventEmitter } from '@angular/core';
import { Item } from '../../types/view.types';

@Component({
  selector: 'app-selectable-table',
  templateUrl: './selectable-table.component.html',
  styleUrl: './selectable-table.component.scss',
  standalone: false,
})
export class SelectableTableComponent implements OnInit {
  @Input() item!: Item;
  @Input() scrollHeight: string = '500px';
  @Output() selectionChange = new EventEmitter<any>();
  result: any;
  headers!: { field: string; header: string }[];
  selectedItems: any[] = [];
  ngOnInit(): void {
    console.log('Selectable table item:', this.item);

    if (this.item?.value?.data && this.item?.value?.columns) {
      this.result = this.item.value?.data;
      // Map field names to proper headers
      const headerMap = {
        id: 'Test Case ID',
        title: 'Title',
        description: 'Description',
        steps: 'Steps',
        expected_results: 'Expected Result',
      };
      this.headers = this.item.value?.columns.map(key => ({
        header: headerMap[key] || key,
        field: key,
      }));
      console.log('Using data/columns structure:', this.result, this.headers);
    } else if (this.item?.value && Array.isArray(this.item?.value) && this.item?.value.length > 0) {
      if (typeof this.item.value[0] === 'string' || this.item.value[0] instanceof String) {
        this.headers = [{ field: 'response', header: 'Response' }];
        this.result = this.item.value.map((item: any) => ({ response: item }));
        console.log('Using string array structure:', this.result, this.headers);
      } else {
        this.result = this.item.value;
        this.headers = Object.keys(this.item.value[0]).map((key: any) => ({
          field: key,
          header: key,
        }));
        console.log('Using object array structure:', this.result, this.headers);
      }
    } else if (typeof this.item?.value === 'string' && this.item.value.length > 0) {
      // Handle single string response - split into selectable lines/sections
      const lines = this.item.value.split('\n').filter(line => line.trim().length > 0);
      this.headers = [{ field: 'content', header: 'Test Case Content' }];
      this.result = lines.map((line, index) => ({ content: line, id: index }));
      console.log('Using string response structure:', this.result, this.headers);
    } else {
      console.log('No valid data structure found in item.value:', this.item?.value);
    }
  }

  setSelectedItems() {
    console.log('Table selection changed:', this.selectedItems);
    this.selectionChange.emit(this.selectedItems || []);
  }
}
