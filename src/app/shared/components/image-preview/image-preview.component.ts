import { Component, Input, OnChanges, SimpleChanges } from '@angular/core';
import { Item } from '../../types/view.types';

@Component({
  selector: 'app-image-preview',
  templateUrl: './image-preview.component.html',
  styleUrls: ['./image-preview.component.scss'],
  standalone: false,
})
export class ImagePreviewComponent implements OnChanges {
  @Input() item!: Item;
  @Input() inputFile!: any;
  imageSrc: string = '';
  isLoading: boolean = false;
  constructor() {}
  ngOnChanges(changes: SimpleChanges): void {
    if ('inputFile' in changes && this.inputFile) {
      const reader = new FileReader();
      this.imageSrc = '';
      this.isLoading = true;
      reader.onload = (e: any) => {
        this.imageSrc = e.target.result;
        this.isLoading = false;
      };
      reader.readAsDataURL(this.inputFile);
    }
  }
}
