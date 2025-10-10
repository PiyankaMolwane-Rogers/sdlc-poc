import { Component, EventEmitter, Input, Output } from '@angular/core';
import { MermaidAPI } from 'ngx-markdown';
import { MdEditorOption } from 'ngx-markdown-editor';
import { ViewService } from 'src/app/pages/layout/view/view.service';

@Component({
  selector: 'app-markdown-listitem',
  templateUrl: './markdown_listitem.component.html',
  styleUrl: './markdown_listitem.component.scss',
  standalone: false,
})
export class MarkdownListitemComponent {
  @Input() item!: any;
  @Input() action!: any;
  @Output() contentChange = new EventEmitter<any>();
  constructor(private __service: ViewService) {}
  editContent: any;
  isEdit: boolean = false;
  isContext: boolean = false;
  instruction: any;
  reviseData(item: any) {
    this.isContext = true;
    // this.informParent(item,'revise');
  }
  getRevisedData() {
    console.log(this.item);
    console.log('ITEM', this.item, 'INSTRUCTION', this.instruction);
    const __data = {
      action: this.action,
      context: this.item.heading + '\n' + this.item.section,
      prompt: this.instruction,
    };
    this.__service.revise(__data).subscribe(res => {
      console.log(res);
      this.item.section = res;
      this.isContext = false;
      console.log(this.item);
      this.informParent(this.item, 'revise');
    });
  }
  saveData() {
    this.item.value = this.editContent;
    this.isEdit = false;
    this.informParent(this.item, 'edit');
  }
  editData(item: any) {
    this.informParent(item, 'edit');
  }
  deleteData(item: any) {
    console.log('Delete Data');
    this.informParent(item, 'delete');
  }
  informParent(item: any, action: any) {
    this.contentChange.emit({ action: action, item: item });
  }
}
