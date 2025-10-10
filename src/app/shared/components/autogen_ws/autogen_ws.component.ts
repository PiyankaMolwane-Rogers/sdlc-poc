import { Item } from './../../types/view.types';
import { HttpClient } from '@angular/common/http';
import { Component, ElementRef, Input, OnInit, ViewChild } from '@angular/core';
import { MermaidAPI } from 'ngx-markdown';

import io from 'socket.io-client';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-autogen_ws',
  templateUrl: './autogen_ws.component.html',
  styleUrls: ['./autogen_ws.component.css'],
  standalone: false,
})
export class AuthgenWsComponent implements OnInit {
  @Input() item!: Item;
  @ViewChild('vs') vs: any;
  socket: any;
  codeInput: string = '';
  codeOutput: string = '';
  events: any[] = [];
  dataReceived: boolean = false;
  isDisabled: boolean = false;
  loading = false;
  wsUrl = '';
  user = {
    Admin: { color: 'text-primary', icon: 'pi pi-user-plus', user: 'Admin', bgColor: 'text-primary-500' },
    code_creator_agent: {
      color: 'text-green-500',
      icon: 'pi pi-user-edit',
      user: 'Code Creator',
      bgColor: 'text-green-500',
    },
    code_reviewer_agent: {
      color: 'text-orange-500',
      icon: 'pi pi-eye',
      user: 'Code Reviewer',
      bgColor: 'text-orange-500',
    },
    testcase_generator_agent: {
      color: 'text-indigo-500',
      icon: 'pi pi-cog',
      user: 'Testcase Generator',
      bgColor: 'text-indigo-500',
    },
    testcase_executor_agent: {
      color: 'text-yellow-500',
      icon: 'pi pi-play',
      user: 'Testcase Executor',
      bgColor: 'text-yellow-500',
    },
    user_proxy: { color: 'text-cyan-500', icon: 'pi pi-discord', user: 'User proxy', bgColor: 'text-cyan-500' },
    code_artifacts_agent: {
      color: 'text-pink-500',
      icon: 'pi pi-github',
      user: 'Code Artifacts',
      bgColor: 'text-pink-500',
    },
    Code_Display_Agent: {
      color: 'text-red-500',
      icon: 'pi pi-code',
      user: 'Code Display Agent',
      bgColor: 'text-red-500',
    },
    codepush_generator_agent: {
      color: 'text-indigo-500',
      icon: 'pi pi-cog',
      user: 'Code Push Generator Agent',
      bgColor: 'text-indigo-500',
    },
  };
  mermaidOptions: MermaidAPI.Config = {
    fontFamily: '"trebuchet ms", verdana, arial, sans-serif',
    theme: MermaidAPI.Theme.Dark,
  };

  constructor(private http: HttpClient) {}
  ngOnInit() {
    this.wsUrl = this.item.action ? this.item.action : environment.templateURL;
    console.log('item', this.item);
    this.socket = io(this.wsUrl);

    let i = 0;
    this.socket.on('message', (data: any) => {
      this.dataReceived = true;
      this.isDisabled = true;
      if (!/TERMINATE/.test(data.content)) {
        this.events.map(event => {
          event.flag = true;
        });
        this.events[i] = {
          flag: false,
          status: this.user[data.sender]['user'],
          date: new Date().toLocaleString(),
          icon: this.user[data.sender]['icon'],
          color: this.user[data.sender]['color'],
          content: data.content,
          bgColor: this.user[data.sender]['bgColor'],
        };
        this.moveScroll();
        i++;
        this.loading = true;
      } else {
        this.isDisabled = false;
        this.codeInput = '';
        this.loading = false;
      }
    });
  }
  moveScroll() {
    setTimeout(() => {
      let scrollableHeight =
        this.vs.contentViewChild.nativeElement.scrollHeight - this.vs.contentViewChild.nativeElement.clientHeight;
      this.vs.contentViewChild.nativeElement.scrollTop = scrollableHeight;
    }, 1000);
  }
  generateCode() {
    this.loading = true;
    this.http.get(`${this.wsUrl}/ws/run?input=${this.codeInput}`).subscribe(
      data => {
        this.codeOutput = JSON.stringify(data, null, 2);
        this.loading = false;
      },
      error => {
        console.error('Error:', error);
      }
    );
  }
  giveIcon(event) {
    return event['icon'] + ' ' + event['bgColor'];
  }
}
