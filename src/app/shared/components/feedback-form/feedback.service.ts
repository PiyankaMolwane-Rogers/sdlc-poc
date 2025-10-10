import { Injectable } from '@angular/core';
import { Feedback } from '../../types/view.types';
import { endpoints } from 'src/app/app-settings';
import { APIService } from '../../providers/api.service';

@Injectable({
  providedIn: 'root',
})
export class FeedbackService {
  constructor(private apiService: APIService) {}

  submitFeedback(feedbackData: Feedback) {
    return this.apiService.post(endpoints.feedback, feedbackData, {}, [], 'Feedback call');
  }

  updateRating(ratingData: { request_id: number; rating: number }) {
    return this.apiService.post(endpoints.rating, ratingData, {}, [], 'Update rating call');
  }
}
