import { Component, Input, OnInit } from '@angular/core';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-image-card',
  templateUrl: './image_card.component.html',
  styleUrl: './image_card.component.css',
  standalone: false,
})
export class ImageCardComponent implements OnInit {
  @Input() item!: any;
  @Input() id: any;
  ngOnInit(): void {}
  returnUrl(url) {
    return environment.assetURL + url;
  }
}
