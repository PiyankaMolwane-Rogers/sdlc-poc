import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { MermaidAPI } from 'ngx-markdown';
import { MdEditorOption } from 'ngx-markdown-editor';

@Component({
  selector: 'app-markdown-array-editor',
  templateUrl: './markdown_array_editor.component.html',
  styleUrl: './markdown_array_editor.component.scss',
  standalone: false,
})
export class MarkdownArrayEditorComponent implements OnInit {
  @Input() item!: any;
  @Input() id: any;
  @Output() contentChange = new EventEmitter<any>();
  @Output() download = new EventEmitter<string>();
  isEdit: boolean = false;
  isEditMd: boolean = false;
  isContext: boolean = false;
  fullContent: any;
  editData: any;
  revision: any;
  public options: MdEditorOption = {
    showPreviewPanel: false,
    enablePreviewContentClick: false,
    resizable: false,
    hideIcons: ['TogglePreview', 'Upload', 'Image', 'Link', 'FullScreen'],
    fontAwesomeVersion: '6',
    customIcons: {
      Bold: { fontClass: 'fa fa-bold' },
      Italic: { fontClass: 'fa fa-italic' },
      Heading: { fontClass: 'fa fa-header' },
      Reference: { fontClass: 'fa fa-quote-left' },
      Link: { fontClass: 'fa fa-link' },
      Image: { fontClass: 'fa fa-image' },
      UnorderedList: { fontClass: 'fa fa-list-ul' },
      OrderedList: { fontClass: 'fa fa-list-ol' },
      CodeBlock: { fontClass: 'fa fa-code' },
      ShowPreview: { fontClass: 'fa fa-eye' },
      HidePreview: { fontClass: 'fa fa-eye-slash' },
      FullScreen: { fontClass: 'fa fa-maximize' },
      CheckBox_UnChecked: { fontClass: 'fa-regular fa-square' },
      CheckBox_Checked: { fontClass: 'fa fa-check-square' },
    },
    markedjsOpt: {
      sanitize: true,
    },
  };
  public mermaidOptions: MermaidAPI.Config = {
    fontFamily: '"trebuchet ms", verdana, arial, sans-serif',
  };
  editContent: any;
  constructor() {}
  ngOnInit() {
    console.log('data', this.item);
    this.formulateData();
  }
  formulateData() {
    this.fullContent = '';
    this.item.value.forEach(element => {
      this.fullContent += '\n' + element.heading + '\n' + element.section;
    });
  }
  handleChange(event: any) {
    if (event.action == 'revise') {
      this.item.value.find((element: any, index: any) => {
        if (element.serialno == event.item.serialno) this.item.value[index] = event.item;
      });
    }
    if (event.action == 'edit') {
      this.item.value.find((element: any, index: any) => {
        if (element.serialno == event.item.serialno) this.editData = event;
        this.editContent = event.item.section;

        this.isEdit = true;
      });
    }
    if (event.action == 'delete') {
      this.item.value.find((element: any, index: any) => {
        if (element.serialno == event.item.serialno) this.item.value.splice(index, 1);
      });
    }
    //now update the parent to save in db
  }
  saveData() {
    this.editData.item.section = this.editContent;
    this.isEdit = false;
    //Now replace this item in item array
    this.item.value.find((element: any, index: any) => {
      if (element.serialno == this.editData.item.serialno) this.item.value[index] = this.editData.item;
    });
  }
  preRender(mdContent: any) {
    console.log(`preRender fired`);
    return mdContent;
  }

  postRender(html: any) {
    console.log(`postRender fired`);
    return html;
  }

  onPreviewDomChanged(dom: HTMLElement) {
    console.log(`onPreviewDomChanged fired`);
  }
  onEditorLoaded(editor: any) {
    console.log(`ACE Editor Ins: `, editor);
    editor.setShowPrintMargin(false);
  }
  changeMode() {
    this.isEditMd = !this.isEditMd;
  }
  saveMarkdown() {
    this.formulateData();
    this.changeMode();
    this.contentChange.emit({ id: this.id, content: this.item.value });
  }
  downloadMd() {
    this.download.emit(this.id);
  }
}
