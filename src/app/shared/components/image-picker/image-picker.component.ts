import { Component, forwardRef, Input } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { environment } from 'src/environments/environment';
import { Item } from '../../types/view.types';

@Component({
  selector: 'app-image-picker',
  templateUrl: './image-picker.component.html',
  styleUrls: ['./image-picker.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => ImagePickerComponent),
    },
  ],
  standalone: false,
})
export class ImagePickerComponent implements ControlValueAccessor {
  @Input() item!: Item;
  assetURL: string;
  selectedItem: string = '';

  constructor() {
    this.assetURL = environment.assetURL;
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
    this.selectedItem = obj;
  }

  onImageSelect(imgValue: string) {
    this.selectedItem = imgValue;
    this.onChange(this.selectedItem);
  }
}
