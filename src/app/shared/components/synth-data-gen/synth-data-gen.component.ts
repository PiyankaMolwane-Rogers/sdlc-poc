import { Component, Input, OnInit, forwardRef } from '@angular/core';
import { AttributeItem, Item } from '../../types/view.types';
import { environment } from 'src/environments/environment';
import { SynthDataGenService } from './synth-data-gen.service';
import { MessageService } from 'primeng/api';
import { ActivatedRoute } from '@angular/router';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { ViewService } from 'src/app/pages/layout/view/view.service';
import { TranslateService } from '@ngx-translate/core';

const defaultAttributeItem = {
  id: '1',
  attribute: 'Attribute Name',
  value: 'Value',
  description: 'Description',
};
@Component({
  selector: 'app-synth-data-gen',
  templateUrl: './synth-data-gen.component.html',
  styleUrl: './synth-data-gen.component.scss',
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => SynthDataGenComponent),
    },
  ],
  standalone: false,
})
export class SynthDataGenComponent implements OnInit, ControlValueAccessor {
  @Input() label!: string | string[];
  @Input() placeholder!: string | string[];
  @Input() required!: boolean;
  @Input() options: any;
  @Input() item!: Item;
  @Input() dataGenRequestId!: string;
  attributes: AttributeItem[] = [];
  domain!: string;
  prompt!: string;
  noOfRecords!: number | null;
  clonedAttributes: { [s: string]: AttributeItem } = {};

  onChange(_: any) {}
  onTouch() {}
  registerOnChange(fn: any): void {
    this.onChange = fn;
  }

  registerOnTouched(fn: any): void {
    this.onTouch = fn;
  }

  writeValue(obj: any): void {
    // this.file = obj;
  }

  constructor(
    private route: ActivatedRoute,
    private datagenService: SynthDataGenService,
    private messageService: MessageService,
    private viewService: ViewService,
    private translateService: TranslateService
  ) {}

  ngOnInit(): void {
    this.label = (this.label as string).split('|');
    this.placeholder = (this.placeholder as string).split('|');
  }
  generateSample() {
    const nav = this.route.snapshot.params['nav'];
    const tab = this.route.snapshot.queryParams['tab'];
    const formData = new FormData();
    formData.append('domain', this.domain);
    formData.append('prompt', this.prompt);
    // formData.append('noOfRecords', this.noOfRecords);
    formData.append('dataGenRequestId', this.dataGenRequestId);
    if (this.attributes && this.attributes.length > 0)
      formData.append('additional_info', JSON.stringify(this.attributes));
    this.datagenService.requestSampleRecord(formData, nav, tab).subscribe({
      next: (data: any) => {
        this.attributes = data.data.map((item: AttributeItem, index: number) => ({
          ...item,
          id: index,
        }));
        this.onChangePayload();
      },
      error: err => {
        this.messageService.add({
          severity: 'error',
          summary: 'Sample Generation Error',
          detail: this.translateService.instant(err?.error?.meta.message) || 'An error occurred, please try later!',
        });
      },
    });
  }
  addNew() {
    this.attributes.push({
      ...defaultAttributeItem,
      id: this.attributes.length + 1,
    });
  }
  deleteSelectedAttribute(index: number) {
    this.attributes.splice(index, 1);
    this.onChangePayload();
  }
  onChangePayload() {
    // console.log(this.domain, this.prompt, this.attributes);

    if (this.attributes.length === 0 || !this.noOfRecords || this.noOfRecords < 0) {
      this.onChange(undefined);
    } else
      this.onChange(
        JSON.stringify({
          domain: this.domain,
          prompt: this.prompt,
          dataGenRequestId: this.dataGenRequestId,
          additional_info: this.attributes,
          number_records: this.noOfRecords,
        })
      );
  }
  onDomainChangePayload() {
    // console.log(this.domain, this.prompt, this.attributes);
    if (this.domain) {
      this.attributes = [];
      this.noOfRecords = null;
      this.onChange(undefined);
    }
    this.viewService.refreshOutput();
  }
  getColumnKeys(): string[] {
    if (this.attributes.length === 0) {
      return [];
    }
    return Object.keys(this.attributes[0]);
  }

  onRowEditInit(att: any, index: number) {
    const selectedIndex = this.attributes.findIndex(
      obj => obj.attribute === 'Attribute Name' && obj.value === 'Value' && obj.description === 'Description'
    );
    if (selectedIndex != -1 && selectedIndex === index) {
      this.attributes[selectedIndex].attribute = '';
      this.attributes[selectedIndex].value = '';
      this.attributes[selectedIndex].description = '';
    }
    this.clonedAttributes[index] = { ...att };
  }

  onRowEditSave(att: any, index: number) {
    delete this.clonedAttributes[index];
  }

  onRowEditCancel(att: any, index: number) {
    this.attributes[index] = this.clonedAttributes[index];
    delete this.clonedAttributes[index];
  }
}
