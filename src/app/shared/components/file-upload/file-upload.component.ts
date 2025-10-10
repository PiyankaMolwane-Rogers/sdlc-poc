import { Component, forwardRef, Input, Self, Optional, EventEmitter, Output } from '@angular/core';
import { ControlValueAccessor, NgControl } from '@angular/forms';
import { TranslateService } from '@ngx-translate/core';

@Component({
  selector: 'app-file-upload',
  templateUrl: './file-upload.component.html',
  styleUrls: ['./file-upload.component.scss'],
  standalone: false,
})
export class FileUploadComponent implements ControlValueAccessor {
  @Input() id!: string;
  @Input() label!: string;
  @Input() multiple: boolean = false;
  @Input() accept: string | undefined;
  @Input() required = false;
  @Input() ngShow: string | undefined;
  @Input() minlength = 0;
  @Input() placeholder: string = 'BROWSE';
  @Input() disabled = false;
  @Input() data: string | undefined;

  @Output() submit = new EventEmitter<void>();

  private errorMessages = new Map();

  constructor(
    @Self() @Optional() public control: NgControl,
    public translate: TranslateService
  ) {
    this.control && (this.control.valueAccessor = this);

    this.errorMessages.set('required', () => `${this.label}` + translate.instant('KEY'));
    this.errorMessages.set('minlength', () => translate.instant('MINLENGTH') + ' ' + `${this.minlength}`);
  }

  public get invalid() {
    return this.control ? this.control.invalid : false;
  }

  public get showError() {
    if (!this.control) {
      return false;
    }

    const { dirty, touched } = this.control;

    return this.invalid ? dirty || touched : false;
  }

  public get errors(): Array<string> {
    if (!this.control) {
      return [];
    }

    const { errors } = this.control;
    if (errors && this.errorMessages) {
      return Object.keys(errors).map(key =>
        this.errorMessages.has(key) ? this.errorMessages.get(key)() : <string>errors[key] || key
      );
    } else return [];
  }
  public onChangeFn = (_: any) => {};

  public onTouchedFn = () => {};

  public registerOnChange(fn: any): void {
    this.onChangeFn = fn;
  }

  public registerOnTouched(fn: any): void {
    this.onTouchedFn = fn;
  }

  public setDisabledState(isDisabled: boolean): void {
    this.disabled = isDisabled;
  }

  public writeValue(obj: any): void {
    this.data = obj;
  }

  public onChange() {
    this.onChangeFn(this.data);
  }
  click() {}
  onSubmit() {
    this.submit.next();
  }
  select(event: any) {
    if (event?.target.files.length > 1) {
      this.placeholder = `${event.target.files.length} files`;
      return;
    }
    this.placeholder = event.target.files[0].name;
  }

  onTouch(event: any) {
    console.log('on touh');
    console.log(event.target);
  }
}
