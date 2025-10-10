import { Injectable } from '@angular/core';
import { TranslateLoader } from '@ngx-translate/core';
import { Observable, catchError, map } from 'rxjs';
import { endpoints } from './app-settings';
import { APIService } from './shared/providers/api.service';

@Injectable({
  providedIn: 'root',
})
export class CustomTranslationService implements TranslateLoader {
  public fallbackPrefix: string = 'assets/i18n/';
  public fallbackSuffix: string = '.json';

  constructor(private apiService: APIService) {}
  public getTranslation(lang: string): Observable<Object> {
    const options = {
      params: {
        lang,
      },
    };
    return this.apiService.get<any>(endpoints.getLocale, options).pipe(
      map(response => response.data),
      catchError(error => {
        console.log('Translation: Failed to get translations from server', error);
        console.log('Translation: Falling back to local files ' + this.fallbackPrefix);

        return this.apiService.getFromLocal<any>(`${this.fallbackPrefix}${lang}${this.fallbackSuffix}`);
      })
    );
  }
}
