import { Component, Input, OnInit, forwardRef } from '@angular/core';
import { Item } from '../../types/view.types';
import { ActivatedRoute } from '@angular/router';
import { FileUploadService } from './file-upload.service';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { MessageService } from 'primeng/api';

@Component({
  selector: 'app-auto-file-upload',
  templateUrl: './auto-file-upload.component.html',
  styleUrls: ['./auto-file-upload.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => AutoFileUploadComponent),
    },
  ],
  standalone: false,
})
export class AutoFileUploadComponent implements OnInit, ControlValueAccessor {
  @Input() item!: Item;
  nav!: string;
  tab!: string;
  uploadedFiles: string[] = [];

  constructor(
    private route: ActivatedRoute,
    private uploadService: FileUploadService,
    private messageService: MessageService
  ) {}

  onChange(_: any) {}
  onTouch() {}
  registerOnChange(fn: any): void {
    this.onChange = fn;
  }

  registerOnTouched(fn: any): void {
    this.onTouch = fn;
  }

  writeValue(obj: any): void {
    this.uploadedFiles = obj || [];
  }

  ngOnInit(): void {
    this.nav = this.route.snapshot.params['nav'];
    this.tab = this.route.snapshot.queryParams['tab'];
  }

  onFileSelect(event: any, item: Item) {
    // const file = event?.target.files[0];
    const files = event?.target.files;
    const formData = new FormData();
    for (let file of files) formData.append(item.field_name, file);
    this.uploadService.uploadFile(formData, this.nav, this.tab).subscribe({
      next: data => {
        for (let file of files) this.uploadedFiles.push(file.name);
        this.onChange(this.uploadedFiles);
      },
      error: err => {
        this.messageService.add({
          severity: 'error',
          summary: 'Upload Error',
          detail: err?.error?.message || 'An error occurred, please try later!',
        });
      },
    });
  }
}
