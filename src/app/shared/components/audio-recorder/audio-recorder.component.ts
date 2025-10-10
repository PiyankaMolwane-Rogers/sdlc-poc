import { Component, EventEmitter, forwardRef, Input, OnInit, Output } from '@angular/core';

import { MessageService } from 'primeng/api';
import { DomSanitizer } from '@angular/platform-browser';
import { MediaRecorder, register } from 'extendable-media-recorder';
import { connect } from 'extendable-media-recorder-wav-encoder';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { AudioRecorderService } from './audio-recorder.service';

@Component({
  selector: 'app-audio-recorder',
  templateUrl: './audio-recorder.component.html',
  styleUrls: ['./audio-recorder.component.scss'],
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      multi: true,
      useExisting: forwardRef(() => AudioRecorderComponent),
    },
  ],
  standalone: false,
})
export class AudioRecorderComponent implements ControlValueAccessor {
  @Output() save = new EventEmitter<any>();
  @Input() accept!: string[];
  @Input() placeholder: string = '';
  viewDialog: boolean = false;
  tenantId: string = '';
  @Input() id!: string;
  @Input() label!: string;
  @Input() required = false;
  file: any;
  isUploadedFile!: boolean;

  blobFile: any;
  recordAudio: any;
  sendObj: any;
  recorder: any;
  audio: any;
  audioUrl: any;
  overlayPosition!: string;
  initialOverlayPosSet!: boolean;
  isPlay!: boolean;
  isPaused!: boolean;
  isStopped!: boolean;
  timer!: number;
  timerIntervalId: any;
  status!: string;
  messagePort!: MessagePort;
  //file!:File;
  constructor(
    private sanitizer: DomSanitizer,
    private messageService: MessageService,
    private audioRecorderService: AudioRecorderService
  ) {}

  onChange(_: any) {}

  onTouch() {}

  registerOnChange(fn: any): void {
    this.onChange = fn;
  }

  registerOnTouched(fn: any): void {
    this.onTouch = fn;
  }

  writeValue(obj: any): void {
    this.file = obj;
  }
  fileFlag: boolean = false;
  onSave() {
    this.onChange(this.file);
    // console.log('save', this.file);
    this.viewDialog = false;
    //this.fileFlag=true;
  }

  viewprogram() {
    this.viewDialog = true;
    // console.log('open', this.file);
  }
  modalClose() {
    // if (this.isPlay || this.isStopped) this.handleReset();
    //this.removeFile();
    this.onTouch();
    this.overlayPosition = '';
    this.initialOverlayPosSet = false;
    // console.log(this.file,"modal close");
  }
  addfile(file: File) {
    // this.fileUploadService.postFile(file, this.tenantId).subscribe(
    //   (res: any) => {
    //     console.log(res, 'after file post request');
    //     if (res.status == 'uploaded') {
    //       this.viewDialog = false;
    //       const eventId = res.eventId;
    //       this.messageService.add({
    //         severity: 'success',
    //         summary: 'Call recording sent for processing successfully',
    //         detail: 'Recording Id: ' + eventId,
    //       });
    //       this.appCompService.AudioPoolRequest.emit(eventId);
    //       console.log('file uploaded waiting for processing');
    //     }
    //   },
    //   (error: any) => {
    //     console.log(error.error);
    //     this.messageService.add({
    //       severity: 'error',
    //       summary: error.error,
    //       detail: 'Please try again later.',
    //     });
    //   }
    // );
  }

  ngOnInit(): void {
    this.file = undefined;
    this.overlayPosition = '';
    this.initialOverlayPosSet = false;
    this.isUploadedFile = false;
    this.isPlay = false;
    this.isPaused = false;
    this.isStopped = false;
    this.timer = 0;
    this.sendObj = { audio: this.blobFile };
    this.initialize();
  }
  async initialize() {
    this.messagePort = await connect();

    if (!this.audioRecorderService.isRegistered) this.audioRecorderService.registerMediaRecorder(this.messagePort);

    // await register();
    this.recordAudio = () => {
      return new Promise(resolve => {
        navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
          const mediaRecorder = new MediaRecorder(stream, {
            mimeType: 'audio/wav',
            // numberOfAudioChannels: 1,
            bitsPerSecond: 128,
            audioBitsPerSecond: 16000,
          });
          const audioChunks: any[] = [];

          mediaRecorder.addEventListener('dataavailable', event => {
            audioChunks.push(event.data);
          });

          const start = () => {
            mediaRecorder.start();
          };
          const pause = () => {
            mediaRecorder.pause();
          };
          const resume = () => {
            mediaRecorder.resume();
          };
          const stop = () => {
            return new Promise(resolve => {
              mediaRecorder.addEventListener('stop', () => {
                const audioBlob = new Blob(audioChunks, {
                  type: 'audio/wav; codecs=FLAC',
                });
                const timestamp = Date.now();
                const imageFile = new File([audioBlob], `recording-${timestamp}.wav`, {
                  type: 'audio/wav; codecs=FLAC',
                });
                this.file = imageFile;
                const reader = new FileReader();
                reader.readAsDataURL(audioBlob);
                reader.addEventListener(
                  'load',
                  () => {
                    const base64data = reader.result;
                    this.sendObj.audio = base64data;
                  },
                  false
                );
                const URL = window.URL;
                const audioUrl = URL.createObjectURL(audioBlob);
                this.audioUrl = this.sanitizer.bypassSecurityTrustResourceUrl(URL.createObjectURL(audioBlob));
                const audio = new Audio(audioUrl);

                const play = () => {
                  audio.play();
                };
                resolve({ audioBlob, audioUrl, play });
              });

              mediaRecorder.stop();
              // To remove recording icon after mediarecorder stop api
              stream.getTracks().forEach(track => track.stop());
            });
          };
          resolve({ start, stop, pause, resume });
        });
      });
    };
  }
  fileBrowseHandler(event: any) {
    this.onFileDropped(event.target.files);
  }
  onFileDropped(files: any) {
    let file = files[0];
    const extension: string = file.name.split('.').at(-1).toLocaleLowerCase() ?? '';
    if (this.accept.includes('.' + extension)) {
      this.file = file;
      // this.save.emit(this.file);
      this.isUploadedFile = true;
    } else {
      this.messageService.add({
        severity: 'error',
        summary: 'Incorrect file format uploaded',
        detail: `Please upload ${this.accept} file format`,
      });
    }
  }
  submitFile() {
    this.addfile(this.file);
  }
  removeFile() {
    this.file = undefined;
    // this.save.emit(null);
    this.isUploadedFile = false;
  }
  changeOverlayPosition(pos: string) {
    console.log(pos, 'pos');
    if (this.initialOverlayPosSet && pos.length === 0) {
      // console.log(this.overlayPosition,'play', this.isPlay, 'pause', this.isPaused, 'stop', this.isStopped)
      //This condition for removing files on side change
      if (this.overlayPosition === 'right' && (this.isPlay || this.isPaused || this.isStopped)) this.handleReset();
      this.overlayPosition = this.overlayPosition === 'left' ? 'right' : 'left';
    } else {
      this.overlayPosition = pos;
      this.initialOverlayPosSet = true;
    }
    // console.log(this.overlayPosition);
  }
  async handleReset() {
    this.isPlay && (await this.recorder.stop());
    this.file = undefined;
    this.onChange(this.file);
    this.isPlay = false;
    this.isPaused = false;
    this.isStopped = false;
    if (this.timerIntervalId) clearInterval(this.timerIntervalId);
    this.timer = 0;
    this.status = '';
    // this.save.emit(null);
  }
  async handleMicClick() {
    if (this.isPlay) {
      this.audio = await this.recorder.stop();
      this.isPlay = false;
      this.isStopped = true;
      clearInterval(this.timerIntervalId);
      // this.save.emit(this.file);
      this.status = 'Recording Stopped';
    } else {
      this.recorder = await this.recordAudio();
      this.isPlay = true;
      this.recorder.start();
      this.timerIntervalId = setInterval(() => {
        this.timer++;
      }, 1000);
      this.status = 'Recording Started';
    }
    // console.log('play', this.isPlay, 'pause', this.isPaused, 'stop', this.isStopped);
  }
  handlePauseClick() {
    if (this.isPlay && !this.isPaused) {
      this.isPaused = true;
      this.recorder.pause();
      clearInterval(this.timerIntervalId);
      this.status = 'Recording Paused';
    } else {
      this.isPaused = false;
      this.recorder.resume();
      this.timerIntervalId = setInterval(() => {
        this.timer++;
      }, 1000);
      this.status = 'Recording Resumed';
    }
    // console.log(
    //   'play',
    //   this.isPlay,
    //   'pause',
    //   this.isPaused,
    //   'stop',
    //   this.isStopped
    // );
  }
  toHHMMSS(sec: number) {
    var hours = Math.floor(sec / 3600);
    var minutes = Math.floor(sec / 60) % 60;
    var seconds = sec % 60;

    return [hours, minutes, seconds]
      .map(v => (v < 10 ? '0' + v : v))
      .filter((v, i) => v !== '00' || i > 0)
      .join(':');
  }
}
