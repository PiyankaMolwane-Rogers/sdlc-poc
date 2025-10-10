import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { FormControl, FormGroup, Validators } from '@angular/forms';
import { FeedbackService } from '../feedback.service';
import { MessageService } from 'primeng/api';
import { TranslateService } from '@ngx-translate/core';

@Component({
  selector: 'app-feedback-item',
  templateUrl: './feedback-item.component.html',
  styleUrls: ['./feedback-item.component.scss'],
  standalone: false,
})
export class FeedbackItemComponent implements OnInit {
  @Input() requestId!: number;
  @Input() feedbackNotSubmitted!: number;
  @Output() submitted: EventEmitter<boolean> = new EventEmitter<boolean>();
  feedbackForm!: FormGroup;
  feedbackSubmit!: boolean;
  constructor(
    private feedbackService: FeedbackService,
    private messageService: MessageService,
    private translateService: TranslateService
  ) {}

  ngOnInit(): void {
    this.feedbackForm = new FormGroup({
      rating: new FormControl(null, [Validators.required, Validators.max(5), Validators.min(0)]),
      feedback: new FormControl('', [Validators.required, Validators.minLength(6)]),
    });
    this.feedbackSubmit = false;
  }

  updateRating(rating: number) {
    // Update the rating value in the feedbackForm immediately.
    this.feedbackForm.get('rating')?.setValue(rating);

    // Handle the server response as needed.
    this.feedbackService
      .updateRating({
        request_id: this.requestId,
        rating: rating,
      })
      .subscribe({
        next: response => {
          console.log('Update Rating Response:', response);
        },
        error: error => {
          console.error('Error updating rating:', error);
        },
      });
  }

  feedbackclick() {
    // console.log("Form values: ", this.feedbackForm.value);
    this.feedbackService
      .submitFeedback({
        request_id: this.requestId,
        ...this.feedbackForm.value,
      })
      .subscribe({
        next: data => {
          this.messageService.add({
            severity: 'success',
            detail: this.translateService.instant('FEEDBACK_SUCCESS'),
            styleClass: 'c-toast-success',
          });
          this.feedbackSubmit = true;
          this.submitted.emit(true);
        },
        error: err => {
          this.messageService.add({
            severity: 'error',
            detail: this.translateService.instant('GENERIC_ERR'),
            styleClass: 'c-toast-error',
          });
        },
      });
  }
}
