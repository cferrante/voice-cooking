// Microphone capture in the audio thread: mono, resampled to 16 kHz, as 16-bit PCM in 20 ms
// chunks, the page's wire format (voice/wire.py). Linear interpolation is enough for speech.
const TARGET_RATE = 16000;
const CHUNK = TARGET_RATE / 50; // 20 ms

class Capture extends AudioWorkletProcessor {
  constructor() {
    super();
    this.step = sampleRate / TARGET_RATE; // input samples per output sample
    this.pos = 0; // position of the next output sample in the input, across calls
    this.last = 0; // the previous call's last input sample
    this.out = new Int16Array(CHUNK);
    this.filled = 0;
  }

  process(inputs) {
    const input = inputs[0][0];
    if (!input) return true;
    while (this.pos < input.length) {
      const i = Math.floor(this.pos);
      const frac = this.pos - i;
      const a = i === 0 ? this.last : input[i - 1];
      const b = input[i];
      const v = Math.max(-1, Math.min(1, a + (b - a) * frac));
      this.out[this.filled++] = v < 0 ? v * 0x8000 : v * 0x7fff;
      if (this.filled === CHUNK) {
        this.port.postMessage(this.out.buffer, [this.out.buffer]);
        this.out = new Int16Array(CHUNK);
        this.filled = 0;
      }
      this.pos += this.step;
    }
    this.pos -= input.length;
    this.last = input[input.length - 1];
    return true;
  }
}

registerProcessor("capture", Capture);
