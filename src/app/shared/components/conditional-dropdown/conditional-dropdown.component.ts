import { Component, Input, OnInit, forwardRef, ChangeDetectorRef } from '@angular/core';
import { Item } from '../../types/view.types';
import { ControlValueAccessor, FormControl, NG_VALUE_ACCESSOR } from '@angular/forms';
import { SessionService } from '../../providers/session.service';

@Component({
  selector: 'app-conditional-dropdown',
  templateUrl: './conditional-dropdown.component.html',
  styleUrls: ['./conditional-dropdown.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      useExisting: forwardRef(() => ConditionalDropdownComponent),
      multi: true,
    },
  ],
  standalone: false,
})
export class ConditionalDropdownComponent implements OnInit, ControlValueAccessor {
  selectedName: string | null = null;
  @Input() selectedType: string | null = null;
  @Input() item!: Item;
  options: string[] = [];
  control: FormControl = new FormControl();
  constructor(
    private cdr: ChangeDetectorRef,
    private sessionService: SessionService
  ) {}
  onChange: any = () => {};
  onTouch: any = () => {};
  registerOnChange(fn: any): void {
    this.onChange = fn;
  }
  registerOnTouched(fn: any): void {
    this.onTouch = fn;
  }
  writeValue(value: any): void {
    this.selectedName = value;
  }
  ngOnInit() {
    setTimeout(() => {
      this.sessionService.selectedType$.subscribe(type => {
        if (type) {
          this.selectedType = type;
          this.options = this.getOptionsByType(type);
        } else {
          this.selectedType = '';
          this.options = [];
        }
      });
      this.updateNames();
      this.cdr.detectChanges(); // To Avoid ExpressionChangedAfterItHasBeenCheckedError
    });
  }
  ngOnChanges() {
    this.updateNames();
  }
  updateNames() {
    if (this.selectedType !== null) {
      this.options = this.getOptionsByType(this.selectedType);
    } else {
      this.options = [];
    }
    this.selectedName = null;
    this.onChange(this.selectedName);
    //this.onTouch();
    console.log(this.selectedName);
  }
  convertToDropdownOptions(value: string): { [key: string]: string[] } {
    const options: { [key: string]: string[] } = {};
    const pairs = value.split(' | ');
    for (const pair of pairs) {
      const [key, values] = pair.split(':');
      const valueArr = values.split(',');
      options[key.trim()] = valueArr.map(val => val.trim());
    }
    return options;
  }
  getOptionsByType(type: string): string[] {
    const options = this.convertToDropdownOptions(this.item.value);
    const data = Object.keys(options).find(key => key.toLowerCase() === type.toLowerCase());
    if (data) {
      return options[data];
    } else {
      return [];
    }
  }
}
