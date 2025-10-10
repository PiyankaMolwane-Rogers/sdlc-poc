import { Component, Input, Output, EventEmitter } from '@angular/core';
import { Item, RequestItem } from '../../types/view.types';
import { ProjectService } from '../project.service';
import { MessageService } from 'primeng/api';
import { TranslateService } from '@ngx-translate/core';

interface Project {
  id: number;
  name: string;
}

@Component({
  selector: 'app-work-item',
  templateUrl: './work-item.component.html',
  styleUrl: './work-item.component.scss',
  standalone: false,
})
export class WorkItemComponent {
  @Input() item!: Item;
  @Input() id!: number | RequestItem[];
  @Output() submit = new EventEmitter<{ projectName: string; provider: string; items: any }>();
  visible: boolean = false;
  projectList!: Project[];
  selectedProjectName!: string;
  selectedItems: any[] = [];

  constructor(
    private projectService: ProjectService,
    private messageService: MessageService,
    private translateService: TranslateService
  ) {}
  ngOnInit(): void {
    console.log('Work item component item:', this.item);
    console.log('Work item component id:', this.id);
    this.getProjectList();
  }
  getProjectList() {
    this.projectService.getProjectList().subscribe({
      next: res => (this.projectList = res),
      error: (err: any) =>
        this.messageService.add({
          detail: this.translateService.instant(err?.error?.message || 'Server error'),
          severity: 'error',
        }),
    });
  }

  setSelectedItems($event: any) {
    console.log('Selection changed:', $event);
    this.selectedItems = $event || [];
  }

  showDialog() {
    this.visible = true;
  }

  onSubmit() {
    const data = {
      projectName: this.selectedProjectName,
      provider: this.item.datatype,
      items: this.selectedItems,
    };
    this.submit.emit(data);
    this.closeDialog();
    this.selectedProjectName = '';
  }

  closeDialog() {
    this.visible = false;
  }
}
