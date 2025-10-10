import { Component, OnInit, Input, Output, EventEmitter } from '@angular/core';
import { Item } from '../../types/view.types';
import { FormArray, FormBuilder, FormGroup, Validators } from '@angular/forms';

@Component({
  selector: 'app-story-refinement',
  templateUrl: './story-refinement.component.html',
  styleUrl: './story-refinement.component.scss',
  standalone: false,
})
export class StoryRefinementComponent implements OnInit {
  @Input() item!: Item;
  @Input() scrollHeight: string = '450px';
  @Output() selectionChange = new EventEmitter<any>();
  @Output() hideDialog = new EventEmitter();
  result: any;
  headers!: { field: string; header: string }[];
  selectedItems: any = [];
  storiesForm!: FormGroup;

  constructor(private fb: FormBuilder) {}

  ngOnInit(): void {
    this.getTableData(this.item.value);
    this.storiesForm = this.fb.group({
      rows: this.fb.array(this.result.map(record => this.createRowGroup(record))),
    });
  }

  getTableData(data) {
    if (data && Array.isArray(data) && data.length > 0) {
      this.result = data;
      this.headers = Object.keys(data[0]).map((key: any) => ({
        field: key,
        header: key,
      }));
    }
  }

  get rows(): FormArray<FormGroup> {
    return this.storiesForm.get('rows') as FormArray;
  }

  createRowGroup(record): FormGroup {
    const group = {
      context: '',
    };
    this.headers.forEach(col => (group[col.field] = this.fb.control(record[col.field])));
    return this.fb.group(group);
  }

  handleSelectionChange($event, isSelected: boolean) {
    const rowIndex = this.result.indexOf($event.data);
    const rowFormGroup = this.rows.at(rowIndex) as FormGroup;
    const contextCtrl = rowFormGroup.get('context');
    if (isSelected) {
      contextCtrl?.setValidators(Validators.required);
    } else {
      contextCtrl?.removeValidators([Validators.required]);
      contextCtrl?.setValue('');
      contextCtrl?.markAsPristine();
    }
    contextCtrl?.updateValueAndValidity();
  }

  formSubmit() {
    if (this.storiesForm.valid && this.selectedItems.length > 0) {
      const selectedItemValues = this.selectedItems.map(row => {
        const rowIndex = this.result.indexOf(row);
        return this.rows.at(rowIndex).value;
      });
      console.log('form data', selectedItemValues);
      this.selectionChange.emit([...selectedItemValues]);
    }
  }

  closeDialog() {
    this.hideDialog.emit();
  }
}
