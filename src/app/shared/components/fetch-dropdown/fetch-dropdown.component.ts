import { Component, Input, OnInit, Output, EventEmitter, forwardRef } from '@angular/core';
import { Item } from '../../types/view.types';
import { APIService } from '../../providers/api.service';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';

@Component({
  selector: 'app-fetch-dropdown',
  templateUrl: './fetch-dropdown.component.html',
  styleUrls: ['./fetch-dropdown.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => FetchDropdownComponent),
    },
  ],
  standalone: false,
})
export class FetchDropdownComponent implements OnInit, ControlValueAccessor {
  @Input() item!: Item;
  @Input() optionsKey!: string;
  @Output() onSelection = new EventEmitter<any>();
  selectedOption!: string;
  options: any;

  constructor(private apiService: APIService) {}
  ngOnInit() {
    if (this.item.action) this.getOptions(this.item.action);
  }
  onChange(_: any) {}
  onTouch() {}
  registerOnChange(fn: any): void {
    this.onChange = fn;
  }

  registerOnTouched(fn: any): void {
    this.onTouch = fn;
  }

  writeValue(obj: any): void {
    this.selectedOption = obj;
  }

  onSelectionChange(option: string) {
    this.selectedOption = option;
    this.onChange(this.selectedOption);
    this.onSelection.emit(this.selectedOption);
  }

  getOptions(endpoint: string) {
    this.apiService.get(endpoint).subscribe({
      next: (data: any) => {
        this.options = this.optionsKey ? data[this.optionsKey] : data;
      },
      error: err => {
        console.log(err);
      },
    });
  }
}
