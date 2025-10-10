import { Component, Input } from '@angular/core';
import { Item } from '../../types/view.types';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-downloadfile',
  templateUrl: './downloadfile.component.html',
  styleUrls: ['./downloadfile.component.scss'],
  standalone: false,
})
export class DownloadfileComponent {
  @Input() item!: Item;

  async downloadFile(url: any) {
    const timestamp = new Date().getTime();
    const filename = `${timestamp}-` + url[0].split('/').at(-1);
    const finalUrl = environment.assetURL + url[0];
    const data = await fetch(finalUrl);
    const blob = await data.blob();
    const objectUrl = URL.createObjectURL(blob);

    let a = document.createElement('a');
    document.body.appendChild(a);
    a.setAttribute('href', objectUrl);
    a.setAttribute('download', filename);

    a.click();
    document.body.removeChild(a);
  }
}
