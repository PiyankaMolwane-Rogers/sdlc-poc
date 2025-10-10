import { Component, Input, OnInit, forwardRef } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';

@Component({
  selector: 'app-view-select',
  templateUrl: './view-select.component.html',
  styleUrls: ['./view-select.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => ViewSelectComponent),
    },
  ],
  standalone: false,
})
export class ViewSelectComponent implements ControlValueAccessor {
  @Input() label!: string;
  @Input() placeholder!: string;
  @Input() required!: boolean;
  @Input() options: any;

  disabled = false;
  selectedItem!: any;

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
}
