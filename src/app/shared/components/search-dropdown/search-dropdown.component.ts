import { Component, Input, OnInit, forwardRef, NgZone } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { Item } from '../../types/view.types';

@Component({
  selector: 'app-search-dropdown',
  templateUrl: './search-dropdown.component.html',
  styleUrls: ['./search-dropdown.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => SearchDropdownComponent),
    },
  ],
  standalone: false,
})
export class SearchDropdownComponent implements OnInit, ControlValueAccessor {
  @Input() label!: string;
  @Input() placeholder!: string;
  @Input() required!: boolean;
  @Input() options: string = '';
  @Input() item!: Item;
  disabled = false;
  selectedItem!: any;
  @Input() value: any;
  filteredValues: any[] = [];
  public onChangeFn = (_: any) => {};

  public onTouchedFn = () => {};

  public registerOnChange(fn: any): void {
    this.onChangeFn = fn;
  }

  public registerOnTouched(fn: any): void {
    this.onTouchedFn = fn;
  }
  writeValue(value: any): void {}
  constructor(private ngZone: NgZone) {}
  ngOnInit() {
    this.filteredValues = this.options.split(',').map(x => {
      return { code: x, value: x };
    });
  }
}
