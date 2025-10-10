import { KeyValue } from '@angular/common';
import { Component, Input, OnInit, forwardRef } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';

@Component({
  selector: 'app-radio-button',
  templateUrl: './radio-button.component.html',
  styleUrls: ['./radio-button.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => RadioButtonComponent),
    },
  ],
  standalone: false,
})
export class RadioButtonComponent implements OnInit, ControlValueAccessor {
  @Input() required!: boolean;
  @Input() label!: string;
  @Input() value: any;
  @Input() default: any;
  @Input() orientation: 'flex-row' | 'flex-column' = 'flex-row';
  checked: any;
  ngOnInit() {
    console.log(this.label, 'label', this.value, 'value', this.required, 'required');
    this.value = this.value.split(',');
    this.checked = this.default ? this.default : this.value[0];
  }

  public onChangeFn = (_: any) => {};

  public onTouchedFn = () => {};

  public registerOnChange(fn: any): void {
    this.onChangeFn = fn;
  }

  public registerOnTouched(fn: any): void {
    this.onTouchedFn = fn;
  }
  writeValue(): void {}
}
