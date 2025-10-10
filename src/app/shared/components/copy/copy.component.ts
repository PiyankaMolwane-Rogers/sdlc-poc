import { Component, EventEmitter, Input, Output } from '@angular/core';

@Component({
  selector: 'app-copy',
  templateUrl: './copy.component.html',
  styleUrls: ['./copy.component.scss'],
  standalone: false,
})
export class CopyComponent {
  @Input() value!: string;
  @Input() isCopied: boolean = false;
  @Output() copiedChange = new EventEmitter<boolean>();
  copied(value: string) {
    //this.isCopied = true;
    this.copiedChange.emit(true);
    setTimeout(() => {
      this.copiedChange.emit(false);
    }, 5000);
    if (navigator.clipboard) navigator.clipboard.writeText(value);
    else this.fallbackCopyText(value);
  }

  fallbackCopyText(value: string) {
    let textArea = document.createElement('textarea');
    textArea.value = value;
    // make the textarea out of viewport
    textArea.style.position = 'fixed';
    textArea.style.left = '-999999px';
    textArea.style.top = '-999999px';
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();
    document.execCommand('copy');
    textArea.remove();
  }
}
