import { Component, Input, OnInit, forwardRef } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';

@Component({
  selector: 'app-checkbox',
  templateUrl: './checkbox.component.html',
  styleUrls: ['./checkbox.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => CheckboxComponent),
    },
  ],
  standalone: false,
})
export class CheckboxComponent implements OnInit, ControlValueAccessor {
  @Input() label!: string;
  @Input() value: any;
  checked: any[] = [];
  @Input() required!: boolean;
  @Input() orientation: 'flex-row' | 'flex-column' = 'flex-row';
  ngOnInit() {
    this.value = this.value.split(',').map((x: any) => {
      return { name: x, key: x };
    });
  }
  public handleChange() {
    this.onChangeFn(this.checked);
  }
  public onChangeFn = (_val: any) => {};

  public onTouchedFn = () => {};

  public registerOnChange(fn: any): void {
    this.onChangeFn = fn;
  }

  public registerOnTouched(fn: any): void {
    this.onTouchedFn = fn;
  }
  writeValue(value: any): void {}
}
