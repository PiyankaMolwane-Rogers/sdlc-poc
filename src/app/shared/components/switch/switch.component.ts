import { Component, Input, OnChanges, OnInit, SimpleChanges, forwardRef } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';

@Component({
  selector: 'app-switch',
  templateUrl: './switch.component.html',
  styleUrls: ['./switch.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => SwitchComponent),
    },
  ],
  standalone: false,
})
export class SwitchComponent implements OnInit, ControlValueAccessor {
  @Input() label!: string;
  @Input() value: any;
  checked: boolean = false;
  @Input() required!: boolean;
  @Input() default: any;
  trueValue!: boolean;
  falseValue!: boolean;

  ngOnInit() {
    [this.trueValue, this.falseValue] = this.value.split(',');
    this.checked = this.default ? (this.default == this.trueValue ? true : false) : false;
  }

  public onChangeFn = (_: any) => {
    console.log(_, 'iiiiiiiiiiii');
  };

  public onTouchedFn = () => {};

  public registerOnChange(fn: any): void {
    this.onChangeFn = fn;
  }

  public registerOnTouched(fn: any): void {
    this.onTouchedFn = fn;
  }
  writeValue(value: any): void {
    console.log('value from write value', value);
  }
}
