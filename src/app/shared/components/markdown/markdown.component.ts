import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import mermaid from 'mermaid';
import { MermaidAPI } from 'ngx-markdown';
import { marked } from 'marked';
import { MdEditorOption } from 'ngx-markdown-editor';
import { ViewService } from 'src/app/pages/layout/view/view.service';
import { firstValueFrom } from 'rxjs';

@Component({
  selector: 'app-markdown',
  templateUrl: './markdown.component.html',
  styleUrl: './markdown.component.scss',
  standalone: false,
})
export class MarkdownComponent implements OnInit {
  @Input() item!: any;
  @Input() id: any;
  @Output() contentChange = new EventEmitter<any>();
  @Output() download = new EventEmitter<string>();
  public content: any;
  public mode: string = 'preview';
  public isEdit: boolean = false;
  public mermaidOptions: MermaidAPI.Config = {
    fontFamily: '"trebuchet ms", verdana, arial, sans-serif',
  };

  svgsByType: { [key: string]: any[] } = {};
  galleryVisibility: any = {};
  public editContent: any;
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
  constructor(private __service: ViewService) {}
  async ngOnInit(): Promise<void> {
    const data = await this.santizeMermaid(this.item.value);
    this.content = data;
    if (this.item.value !== this.content) {
      this.contentChange.emit({ content: this.content, id: this.id });
    }
    mermaid.initialize({});
    await this.getSvgsByType(this.content);
  }
  changeMode() {
    this.isEdit = !this.isEdit;
    this.editContent = this.content;
    console.log(this.editContent);
    // this.editContent=marked.parse(this.content);
  }
  async saveMarkdown() {
    this.content = this.editContent;
    this.contentChange.emit({ content: this.content, id: this.id });
    this.getSvgsByType(this.content);
    this.isEdit = !this.isEdit;
  }
  downloadMarkdown() {
    this.download.emit(this.id);
  }
  async santizeMermaid(mdContent: any) {
    const regex = /```mermaid([\s\S]*?)```/g;
    const matches = mdContent.matchAll(regex);
    for (const match of matches) {
      // console.log('Please find this',match[0]);
      let snippet = match[0].trim();
      snippet = snippet.replace(/\(\)/g, '');
      snippet = snippet.replace(/\[\]/g, '');
      snippet = await this.getCorrectSnip(snippet);
      // console.log('Snippet:::',snippet);
      mdContent = mdContent.replace(match[0], snippet);
    }
    return mdContent;
  }
  async getCorrectSnip(snippet) {
    try {
      const cleanedMermaid = snippet.replace(/^\s*```mermaid/, '').replace(/```\s*$/, '');
      await mermaid.parse(cleanedMermaid, { suppressErrors: false });
      return snippet;
    } catch (e) {
      const __data = {
        action:
          'https://internal-k8s-mgmtaisdlc-30f54cf5c0-499605303.ap-south-1.elb.amazonaws.com/generate/update_response',
        context: snippet,
        prompt:
          'Be concise, Please correct the mermaid string only give me mermaid string no explanation for the correction needed',
      };
      const resp = await firstValueFrom(this.__service.revise(__data));
      return resp;
    }
  }
  async getSvgsByType(mdContent: any) {
    this.svgsByType = {};
    this.galleryVisibility = {};
    const regex = /```mermaid([\s\S]*?)```/g;
    const matches = mdContent.matchAll(regex);
    let i = 0;
    for (const match of matches) {
      let content = match[1].trim();
      let diagramType = mermaid.detectType(content);
      diagramType = diagramType == 'flowchart-v2' ? 'flowchart' : diagramType;
      if (!this.svgsByType.hasOwnProperty(diagramType)) {
        this.svgsByType[diagramType] = [];
      }
      try {
        const { svg } = await mermaid.render('graphDiv' + i, content);
        const svgUrl = 'data:image/svg+xml;base64,' + btoa(svg);
        this.svgsByType[diagramType].push({ img: svgUrl, flag: true });
      } catch (error) {
        this.svgsByType[diagramType].push({ img: content, flag: false });
      }
      i++;
    }
    Object.keys(this.svgsByType).forEach(key => {
      this.galleryVisibility[key] = false;
    });
  }
  toggleGallery(key: string): void {
    this.galleryVisibility[key] = !this.galleryVisibility[key];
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
}
