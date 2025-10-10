import { Component, Input, OnInit, forwardRef } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { Item } from '../../types/view.types';
import { TranslateService } from '@ngx-translate/core';

@Component({
  selector: 'app-comparison-dropdown',
  templateUrl: './comparison-dropdown.component.html',
  styleUrls: ['./comparison-dropdown.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      useExisting: forwardRef(() => ComparisonDropdownComponent),
      multi: true,
    },
  ],
  standalone: false,
})
export class ComparisonDropdownComponent implements OnInit, ControlValueAccessor {
  @Input() item!: Item;

  model1!: string;
  model2!: string;
  placeholder1!: string;
  placeholder2!: string;
  options1!: string[];
  options2!: string[];

  constructor(private translateService: TranslateService) {}

  ngOnInit(): void {
    this.options1 = this.item.value;
    this.options2 = this.item.value;
    this.model1 = '';
    this.model2 = '';
    const placeholder = this.item.placeholder.split('|');
    this.placeholder1 = this.translateService.instant(placeholder[0].trim());
    this.placeholder2 = this.translateService.instant(placeholder[1].trim());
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
    this.model1 = obj || '';
    this.model2 = obj || '';
  }

  option1Change() {
    this.model2 = '';
    this.options2 = this.options1.filter((val: any) => val != this.model1);
  }

  option2Change() {
    const tempJson = { model1: this.model1, model2: this.model2 };
    this.onChange(JSON.stringify(tempJson));
  }
  // this.onChange(this.uploadedFiles);
}
