import { Component, Input, OnInit, Output, EventEmitter } from '@angular/core';
import { Item } from '../../types/view.types';
import { APIService } from '../../providers/api.service';
import { endpoints } from 'src/app/app-settings';

interface Repo {
  id: string;
  name: string;
  branches: string[];
  owner: string;
}

@Component({
  selector: 'app-code-commit',
  templateUrl: './code-commit.component.html',
  styleUrl: './code-commit.component.scss',
  standalone: false,
})
export class CodeCommitComponent implements OnInit {
  @Input() item!: Item;
  @Output() submit = new EventEmitter<{ owner: string; repo: string; branch: string; provider: string }>();
  visible: boolean = false;
  selectedBranch!: string;
  repoList!: Repo[];
  selectedRepo: Repo = {} as Repo;

  constructor(private apiService: APIService) {}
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
  commitCode() {
    this.visible = false;
    this.submit.emit({
      owner: this.selectedRepo.owner,
      repo: this.selectedRepo.name,
      branch: this.selectedBranch,
      provider: this.item.datatype,
    });
    this.selectedBranch = '';
    this.selectedRepo = {} as Repo;
  }
}
