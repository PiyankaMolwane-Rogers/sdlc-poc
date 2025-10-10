import { Component, Input } from '@angular/core';
import { Item } from '../../types/view.types';

@Component({
  selector: 'app-download',
  templateUrl: './download.component.html',
  styleUrls: ['./download.component.scss'],
  standalone: false,
})
export class DownloadComponent {
  @Input() item!: Item;

  downloadFile(data: any) {
    const timestamp = new Date().getTime();
    let myBlob = new Blob([JSON.stringify(data)], { type: this.item.datatype });
    let url = window.URL.createObjectURL(myBlob);
    let a = document.createElement('a');
    document.body.appendChild(a);
    a.href = url;
    a.download = `ouput-${timestamp}`;
    a.click();
  }
}
