import { Component, Input, forwardRef, Output, EventEmitter } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';

@Component({
  selector: 'app-custom-rating',
  templateUrl: './custom-rating.component.html',
  styleUrls: ['./custom-rating.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      useExisting: forwardRef(() => CustomRatingComponent),
      multi: true,
    },
  ],
  standalone: false,
})
export class CustomRatingComponent implements ControlValueAccessor {
  @Input() disabled: boolean = false;
  // Add an EventEmitter to emit the rating when it changes.
  @Output() ratingChange: EventEmitter<number> = new EventEmitter<number>();
  value: number | null = null;
  active: string = '';

  onChange: any = () => {};
  onTouched: any = () => {};

  setValue(value: number) {
    if (!this.disabled) {
      if (value === 0 || value === 1) {
        this.value = value;
        this.onChange(value);
        this.onTouched();
        this.active = value === 1 ? 'thumbs-up-active' : 'thumbs-down-active';
        // Emit the rating value when it changes.
        this.ratingChange.emit(value);
      } else {
        this.value = null;
        this.active = '';
      }
    }
  }

  writeValue(value: number): void {
    this.value = value;
  }

  registerOnChange(fn: any): void {
    this.onChange = fn;
  }

  registerOnTouched(fn: any): void {
    this.onTouched = fn;
  }

  setDisabledState?(isDisabled: boolean): void {
    this.disabled = isDisabled;
  }
}
