import { Component, Input, OnInit, forwardRef } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { Item } from '../../types/view.types';
import { endpoints } from 'src/app/app-settings';
import { ProjectService } from '../project.service';
import { MessageService } from 'primeng/api';
import { TranslateService } from '@ngx-translate/core';

@Component({
  selector: 'app-project-work-items',
  templateUrl: './project-work-items.component.html',
  styleUrl: './project-work-items.component.scss',
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => ProjectWorkItemsComponent),
    },
  ],
  standalone: false,
})
export class ProjectWorkItemsComponent implements OnInit, ControlValueAccessor {
  @Input() item!: Item;
  @Input() tableWithTextArea: boolean = false;
  selectedItems: any;
  dropdownItem: any;
  selectedOption!: string;
  tableHeight = '260px';
  visible: boolean = false;
  currentProjectName!: string;

  constructor(
    private projectService: ProjectService,
    private messageService: MessageService,
    private translateService: TranslateService
  ) {}

  ngOnInit(): void {
    this.dropdownItem = {
      action: endpoints.getProjectList,
      label: 'SELECT_PROJECT',
      is_required: true,
    };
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
    this.selectedItems = obj;
  }

  setSelectedItems($event: any) {
    this.selectedItems = $event;
    this.visible = false;
    this.onChange(JSON.stringify(this.selectedItems));
  }
  getTableData(projectName: any) {
    if (projectName === this.currentProjectName) {
      this.visible = true;
      return;
    }
    this.currentProjectName = projectName;
    if (!this.item.action) {
      console.log('Endpoint not found for fetching table data');
      return;
    }
    this.projectService.getWorkPackages(this.item.datatype, projectName, this.item.action).subscribe({
      next: (resp: any) => {
        this.item.value = [...resp];
        this.visible = true;
      },
      error: (err: any) =>
        this.messageService.add({
          detail: this.translateService.instant(err?.error?.message || 'GENERIC_ERR'),
          severity: 'error',
        }),
    });
  }

  closeDialog() {
    this.visible = false;
  }
}
