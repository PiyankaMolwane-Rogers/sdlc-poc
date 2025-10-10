import { Component, Input, OnInit, forwardRef } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { Item } from '../../types/view.types';
import { KeyValue } from '@angular/common';

@Component({
  selector: 'app-view-select-table',
  templateUrl: './view-select-table.component.html',
  styleUrls: ['./view-select-table.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => ViewSelectTableComponent),
    },
  ],
  standalone: false,
})
export class ViewSelectTableComponent implements OnInit, ControlValueAccessor {
  @Input() label!: string;
  @Input() placeholder!: string;
  @Input() required!: boolean;
  @Input() options: any;
  disabled = false;
  selectedItem!: any;
  @Input() item!: Item;
  row: string[] | undefined;
  ngOnInit() {
    if (this.selectedItem.length > 0 && this.selectedItem[0].content.length > 0) {
      this.item.value = Object.keys(this.selectedItem[0].content[0]);
    }
    console.log(this.options, 'options');
    console.log(this.item.value, 'items');
  }
  public onChangeFn = (_: any) => {};

  public onTouchedFn = () => {};

  public registerOnChange(fn: any): void {
    this.onChangeFn = fn;
  }

  public registerOnTouched(fn: any): void {
    this.onTouchedFn = fn;
  }
  writeValue(value: any): void {
    if (value != this.selectedItem) this.selectedItem = value;
  }

  originalOrder = (a: KeyValue<number, string>, b: KeyValue<number, string>): number => {
    return 0;
  };
}
