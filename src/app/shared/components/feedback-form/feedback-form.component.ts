import { Component, Input, OnInit } from '@angular/core';
import { FormGroup } from '@angular/forms';
import { RequestItem } from '../../types/view.types';

@Component({
  selector: 'app-feedback-form',
  templateUrl: './feedback-form.component.html',
  styleUrls: ['./feedback-form.component.scss'],
  standalone: false,
})
export class FeedbackFormComponent implements OnInit {
  @Input() feedbackSubmit!: boolean;
  @Input() requestId!: number | RequestItem[];

  feedbackItems!: RequestItem[];
  feedbackNotSubmitted!: number;
  ngOnInit() {
    if (typeof this.requestId === 'number') this.feedbackItems = [{ id: this.requestId, status: 'success' }];
    else this.feedbackItems = this.requestId;

    this.feedbackNotSubmitted = this.feedbackItems.filter((item: RequestItem) => item.status == 'success').length;
  }
  feedbackSubmitHandle() {
    this.feedbackNotSubmitted--;
  }
}
