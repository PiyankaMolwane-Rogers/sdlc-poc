import { Inject, Injectable } from '@angular/core';
import { DOCUMENT } from '@angular/common';
import { BehaviorSubject } from 'rxjs';

@Injectable({
  providedIn: 'root',
})
export class ThemeService {
  currentTheme: BehaviorSubject<string>;

  constructor(@Inject(DOCUMENT) private document: Document) {
    this.currentTheme = new BehaviorSubject<string>('light');
    this.currentTheme.subscribe(theme => {});
  }

  switchTheme(theme: string) {
    let themeLink = this.document.getElementById('app-theme') as HTMLLinkElement;
    if (themeLink) themeLink.href = `mdc-${theme}-indigo.css`;
    this.currentTheme.next(theme);
  }
}
