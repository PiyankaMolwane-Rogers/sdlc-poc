import { Component, Input, OnChanges, ViewChild } from '@angular/core';
import { SessionService } from '../../providers/session.service';

export interface ChatData {
  botUserFlag: 'user' | 'bot';
  msg: string;
}

@Component({
  selector: 'app-chat',
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss'],
  standalone: false,
})
export class ChatComponent implements OnChanges {
  @Input() value: any;
  @ViewChild('scrollableChat') scrollableChat: any;
  data: ChatData[] = [];
  questionArray!: string[];
  answerArray!: string[];

  constructor(private sessionService: SessionService) {}
  ngOnChanges(): void {
    this.questionArray = this.value.question_array;
    this.answerArray = this.value.answer_array;
    if (this.value.session_id == this.sessionService.sessionId) {
      this.data.push(
        {
          botUserFlag: 'user',
          msg: this.questionArray.pop() || '',
        },
        {
          botUserFlag: 'bot',
          msg: this.answerArray.pop() || '',
        }
      );
    } else {
      this.data = [];
      this.questionArray.forEach((msg, index) => {
        this.data.push(
          {
            botUserFlag: 'user',
            msg,
          },
          {
            botUserFlag: 'bot',
            msg: this.answerArray[index],
          }
        );
      });
    }
    //setting scroll to bottom
    setTimeout(() => {
      this.scrollableChat.nativeElement.scrollTop = this.scrollableChat.nativeElement.scrollHeight;
    }, 100);
  }
}
