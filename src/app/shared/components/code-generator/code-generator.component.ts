import { Component, Input, OnInit, Output, EventEmitter } from '@angular/core';
import { Item } from '../../types/view.types';
import { APIService } from '../../providers/api.service';
import { endpoints } from 'src/app/app-settings';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { DomSanitizer, SafeResourceUrl } from '@angular/platform-browser';

interface Repo {
  id: string;
  name: string;
  branches: string[];
  owner: string;
}

@Component({
  selector: 'app-code-generator',
  templateUrl: './code-generator.component.html',
  styleUrl: './code-generator.component.scss',
  standalone: false,
})
export class CodeGeneratorComponent implements OnInit {
  @Input() item!: any;
  @Output() submit = new EventEmitter<{
    owner: string;
    repo: string;
    branch: string;
    provider: string;
  }>();
  visible: boolean = false;
  selectedBranch!: string;
  repoList!: Repo[];
  selectedRepo: Repo = {} as Repo;
  selectedXHTML: string = '';
  jsonResponse: any;
  sanitizeXHTML!: any;
  isCopied: boolean = false;
  constructor(
    private apiService: APIService,
    private http: HttpClient,
    private sanitizer: DomSanitizer
  ) {}
  ngOnInit(): void {
    this.getRepoList();
  }
  getRepoList() {
    this.apiService.get(endpoints.getRepoList).subscribe((data: any) => {
      this.repoList = data.repo_list;
    });
  }
  showDialog() {
    this.visible = true;
  }
  closeDialog() {
    this.visible = false;
    this.selectedBranch = '';
    this.selectedRepo = {} as Repo;
  }
  outputClick(output: string): void {
    this.apiService.post(endpoints.imgtocodeOutput, { file_name: output }).subscribe((data: any) => {
      this.selectedXHTML = data.output_response || '';
      this.jsonResponse = data.output_response;
      // const blob = new Blob([data.output_response], { type: 'text/html' });
      // const url = URL.createObjectURL(blob);
      this.sanitizeXHTML = this.sanitizer.bypassSecurityTrustHtml(data.output_response);
      this.isCopied = false;
    });
  }
  setCopiedState(copied: boolean): void {
    this.isCopied = copied;
  }
  downloadAsWord(): void {
    const xhtmlContent = this.jsonResponse;
    const blob = new Blob([xhtmlContent], {
      type: 'application/msword',
    });
    const downloadLink = document.createElement('a');
    const url = URL.createObjectURL(blob);
    downloadLink.href = url;
    downloadLink.download = 'output.doc';
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
  }
  openInNewTab(): void {
    const blob = new Blob([this.selectedXHTML], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    window.open(url, '_blank');
  }
}
