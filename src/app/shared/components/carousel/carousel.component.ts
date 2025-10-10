import { Component, Input, OnInit } from '@angular/core';
import { Item } from '../../types/view.types';
import { environment } from 'src/environments/environment';
import { HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-carousel',
  templateUrl: './carousel.component.html',
  styleUrls: ['./carousel.component.scss'],
  standalone: false,
})
export class CarouselComponent implements OnInit {
  @Input() item!: Item;
  assetURL!: string;
  @Input() canDownload: boolean = false;

  constructor(private http: HttpClient) {}
  ngOnInit() {
    this.assetURL = environment.assetURL;
  }

  downloadImage(url: string) {
    this.http.get(this.assetURL + url, { responseType: 'blob' }).subscribe(val => {
      const downloadUrl = URL.createObjectURL(val);
      const timestamp = new Date().getTime();
      let a = document.createElement('a');
      document.body.appendChild(a);
      a.href = downloadUrl;
      a.download = `image-${timestamp}.png`;
      a.click();
      URL.revokeObjectURL(url);
    });
  }
}
