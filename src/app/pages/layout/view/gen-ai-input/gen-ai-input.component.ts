import { Component, EventEmitter, Input, OnChanges, Output } from '@angular/core';
import {
  AbstractControl,
  FormBuilder,
  FormControl,
  FormControlOptions,
  FormGroup,
  ValidatorFn,
  Validators,
} from '@angular/forms';
import { TranslateService } from '@ngx-translate/core';
import { MessageService } from 'primeng/api';
import { SessionService } from 'src/app/shared/providers/session.service';
import { Item, Row } from 'src/app/shared/types/view.types';
import { environment } from 'src/environments/environment';
import { ViewService } from '../view.service';
@Component({
  selector: 'app-gen-ai-input',
  templateUrl: './gen-ai-input.component.html',
  styleUrls: ['./gen-ai-input.component.scss'],
  standalone: false,
})
export class GenAiInputComponent implements OnChanges {
  @Input() inputItems!: Row[];
  @Input() helpURL!: string;
  @Input() dataGenRequestId!: string;
  @Output() buttonClick: EventEmitter<{ item: Item; formData: any }> = new EventEmitter();
  inputForm!: FormGroup;
  assetURL: string;
  projectList: [] = [];

  constructor(
    private fb: FormBuilder,
    private messageService: MessageService,
    private translateService: TranslateService,
    private sessionService: SessionService,
    private viewService: ViewService
  ) {
    this.assetURL = environment.assetURL;
  }

  ngOnChanges(): void {
    this.inputForm = this.fb.group({});
    this.createForm();
  }

  ngOnInit() {}

  createForm() {
    for (const row of this.inputItems) {
      for (const item of row.items) {
        if (item.display_type !== 'button' && item.field_name) {
          if (item.display_type == 'hidden' && item.datatype == 'session')
            item.default_value = this.sessionService.sessionId;
          let validators: ValidatorFn | FormControlOptions | ValidatorFn[] | null | undefined = [];
          if (item.is_required) validators.push(Validators.required);
          if (item.min_val) validators.push(Validators.min(item.min_val));
          if (item.max_val) validators.push(Validators.max(item.max_val));
          if (item.regex && (item.display_type === 'text' || item.display_type === 'text area')) {
            const isValid: boolean = this.isRegexValid(item.regex);
            if (isValid) {
              validators.push(this.inversePatternValidator(new RegExp(item.regex)));
            }
          }
          const type = this.sessionService.selectedType$.getValue();
          if (type) {
            if (item.default_value == 'var_modelType') {
              this.inputForm.addControl(item.field_name, new FormControl(type, validators));
            }
          }
          this.inputForm.addControl(item.field_name, new FormControl(item.default_value, validators));
          if (item.display_type === 'multiselect model drop down') {
            item.settings = {
              singleSelection: false,
              defaultOpen: false,
              idField: 'item_id',
              textField: 'item_text',
              // selectAllText: 'Select All',
              // unSelectAllText: 'UnSelect All',
              enableCheckAll: true,
              itemsShowLimit: item.max_val,
              limitSelection: item.max_val,
              allowSearchFilter: true,
            };
          }
        }
      }
    }
  }

  onFileSelect(event: any, item: Item) {
    const files = [...event.target.files];
    const fileCtrl = this.inputForm.get(item.field_name);
    fileCtrl?.markAsTouched();
    const totalFileSize = files.reduce((acc, f) => (acc += f.size), 0);
    if (totalFileSize / 1000 > item.max_val) {
      fileCtrl?.setErrors({ sizeexceed: true });
      return;
    }
    for (const file of files) {
      const extension: string = file.name.split('.').at(-1).toLocaleLowerCase() ?? '';
      if (!item.value.includes('.' + extension)) {
        fileCtrl?.setErrors({ wrongextension: true });
        break;
      } else {
        fileCtrl?.setErrors({ wrongextension: false });
        item.display_type === 'file upload' || item.display_type === 'img upload preview'
          ? fileCtrl?.setValue(files[0])
          : fileCtrl?.setValue(files);
      }
    }
  }

  onClick(item: Item) {
    const isEmpty = this.isFormEmpty(this.inputForm.value);
    if (isEmpty) {
      this.messageService.add({
        severity: 'error',
        detail: this.translateService.instant('FORM_ERR'),
      });
      return;
    }
    //  will only work for feild_name is web_url
    if (this.inputForm.value.web_url) {
      this.viewService.setSelectedUrl(this.inputForm.value.web_url);
    }
    this.buttonClick.emit({ item, formData: this.inputForm.value });
  }

  //form methods
  isFormEmpty(formValue: any) {
    let formEmpty = true;
    for (const [key, value] of Object.entries(formValue)) {
      if (value !== '' && value !== undefined && value !== null) {
        formEmpty = false;
        return formEmpty;
      }
    }
    return formEmpty;
  }

  getControl(field_name: string) {
    return this.inputForm.get(field_name) as FormControl;
  }

  isRegexValid(pattern: string): boolean {
    try {
      new RegExp(pattern);
      return true; // The pattern is valid
    } catch (error) {
      return false; // The pattern is not valid
    }
  }

  inversePatternValidator(pattern: RegExp): ValidatorFn {
    return (control: AbstractControl): { [key: string]: any } | null => {
      const value = control.value;

      if (value && pattern.test(value)) {
        return { pattern: true }; // Validation error: pattern is present
      }

      return null; // No error
    };
  }
  openExternalLink = (str: any) => {
    window.open(
      str.action,
      '_blank' // <- This is what makes it open in a new window.
    );
  };
}
