import {
  AfterViewInit,
  Component,
  ElementRef,
  EventEmitter,
  forwardRef,
  Input,
  OnChanges,
  Output,
  SimpleChanges,
  ViewChild,
} from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';

@Component({
  selector: 'app-image-mask',
  templateUrl: './image-mask.component.html',
  styleUrls: ['./image-mask.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => ImageMaskComponent),
    },
  ],
  standalone: false,
})
export class ImageMaskComponent implements AfterViewInit, OnChanges, ControlValueAccessor {
  @Input() item: any;
  @Output() change = new EventEmitter<any>();
  @Input() inputFile!: File;

  @ViewChild('bgCanvas') bgCanvas!: ElementRef;
  @ViewChild('imageElement') imageElement!: ElementRef;
  @ViewChild('drawCanvas') drawCanvas!: ElementRef;
  @ViewChild('container') container!: ElementRef;
  @ViewChild('hiddenDiv') hidden!: ElementRef;

  private bgCtx!: CanvasRenderingContext2D;
  private drawCtx!: CanvasRenderingContext2D;
  private isDrawing!: boolean;
  private lastX: number = 0;
  private lastY: number = 0;
  private startX: number = 0;
  private startY: number = 0;
  hideCanvas: boolean = true;
  maskImage!: File;
  maskCanvas: any;
  isLoading: boolean = false;

  constructor() {}

  ngAfterViewInit() {
    this.bgCtx = this.bgCanvas.nativeElement.getContext('2d');
    this.drawCtx = this.drawCanvas.nativeElement.getContext('2d');
    this.maskCanvas = document.createElement('canvas');
  }

  ngOnChanges(changes: SimpleChanges): void {
    if (this.inputFile) this.loadBgCanvas(this.inputFile);
  }

  startDrawing(event: MouseEvent) {
    //clear previous rectangle
    this.drawCtx.clearRect(0, 0, this.drawCanvas.nativeElement.width, this.drawCanvas.nativeElement.height);

    this.isDrawing = true;
    this.drawCanvas.nativeElement.style.cursor = 'crosshair';
    this.startX = event.offsetX;
    this.startY = event.offsetY;
    console.log(this.startX, this.startY, this.lastX, this.lastY, 'start');
  }

  draw(event: MouseEvent) {
    if (!this.isDrawing) return;
    const prevX = this.lastX;
    const prevY = this.lastY;
    requestAnimationFrame(() => {
      this.drawCtx.clearRect(this.startX, this.startY, prevX - this.startX, prevY - this.startY);
      this.drawCtx.fillStyle = 'rgba(0, 0, 0)';
      this.drawCtx.fillRect(this.startX, this.startY, this.lastX - this.startX, this.lastY - this.startY);
    });
    this.lastX = event.offsetX;
    this.lastY = event.offsetY;
  }

  stopDrawing(e: MouseEvent) {
    console.log(this.startX, this.startY, this.lastX, this.lastY, 'stop');
    this.isDrawing = false;
    this.drawCanvas.nativeElement.style.cursor = 'default';
    this.saveAsImage();
  }

  loadBgCanvas(inputFile: File) {
    this.hideCanvas = true;
    this.isLoading = true;
    const reader = new FileReader();
    reader.onload = e => {
      const bgImage = new Image();
      bgImage.onload = () => {
        this.drawCanvas.nativeElement.width = bgImage.width;
        this.drawCanvas.nativeElement.height = bgImage.height;
        this.bgCanvas.nativeElement.width = bgImage.width;
        this.bgCanvas.nativeElement.height = bgImage.height;
        this.maskCanvas.width = bgImage.width;
        this.maskCanvas.height = bgImage.height;
        this.bgCtx.drawImage(bgImage, 0, 0);
        this.isLoading = false;
        this.hideCanvas = false;
      };
      bgImage.src = e.target?.['result']?.toString() || '';
    };
    reader.readAsDataURL(inputFile);
    this.bgCtx.clearRect(0, 0, this.bgCanvas.nativeElement.width, this.bgCanvas.nativeElement.height);
  }

  saveAsImage() {
    //fill canvas as per mask coordinates
    if (this.lastX || this.lastY) {
      const ctx = this.maskCanvas.getContext('2d');
      if (this.lastX || this.lastY) {
        ctx.fillStyle = 'rgba(0, 0, 0)';
        ctx.fillRect(0, 0, this.maskCanvas.width, this.maskCanvas.height);
        ctx.fillStyle = 'rgba(255, 255, 255)';

        ctx.fillRect(this.startX, this.startY, this.lastX - this.startX, this.lastY - this.startY);
      }
    }
    this.startX = this.startY = this.lastX = this.lastY = 0;
    //save as Blob
    const originalExtension = this.inputFile.name.split('.').pop();
    const imageName = `maskImage.${originalExtension}`;
    this.maskCanvas.toBlob((blob: any) => {
      this.maskImage = new File([blob], imageName, { type: 'image/png' });
      this.onChange(this.maskImage);
    }, 'image/png');
  }

  //resizes the image to fit the maxSize
  resizeImage(maxSize: number, bgImage: any) {
    let newWidth = bgImage.width;
    let newHeight = bgImage.height;
    if (newWidth > maxSize || newHeight > maxSize) {
      if (newWidth > newHeight) {
        newHeight *= maxSize / newWidth;
        newWidth = maxSize;
      } else {
        newWidth *= maxSize / newHeight;
        newHeight = maxSize;
      }
    }

    this.drawCanvas.nativeElement.width = newWidth;
    this.drawCanvas.nativeElement.height = newHeight;
    this.bgCanvas.nativeElement.width = newWidth;
    this.bgCanvas.nativeElement.height = newHeight;

    this.bgCtx.drawImage(bgImage, 0, 0, newWidth || 0, newHeight || 0);
  }

  //form control methods
  onChange(_: any) {}
  onTouch() {}
  registerOnChange(fn: any): void {
    this.onChange = fn;
  }

  registerOnTouched(fn: any): void {
    this.onTouch = fn;
  }

  writeValue(obj: any): void {
    this.maskImage = obj;
  }
}
