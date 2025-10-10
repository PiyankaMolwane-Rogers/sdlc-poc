import { Injectable } from '@angular/core';
import { register } from 'extendable-media-recorder';

@Injectable({
  providedIn: 'root',
})
export class AudioRecorderService {
  isRegistered: boolean;
  constructor() {
    this.isRegistered = false;
  }
  async registerMediaRecorder(messagePort: MessagePort) {
    await register(messagePort);
    this.isRegistered = true;
  }
}
