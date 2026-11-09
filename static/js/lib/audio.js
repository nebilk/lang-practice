/* Audio helpers: WAV encoding, base64, microphone recording. */

function writeStr(view, off, str) {
  for (let i = 0; i < str.length; i++) view.setUint8(off + i, str.charCodeAt(i));
}

export function encodeWAV(samples, sampleRate) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);
  writeStr(view, 0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  writeStr(view, 8, "WAVE");
  writeStr(view, 12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeStr(view, 36, "data");
  view.setUint32(40, samples.length * 2, true);
  let o = 44;
  for (let i = 0; i < samples.length; i++, o += 2) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7fff, true);
  }
  return new Blob([view], { type: "audio/wav" });
}

export function blobToBase64(blob) {
  return new Promise((resolve, reject) => {
    const fr = new FileReader();
    fr.onload = () => resolve(String(fr.result).split(",")[1]);
    fr.onerror = reject;
    fr.readAsDataURL(blob);
  });
}

/**
 * Checks if the current context is secure (HTTPS or localhost).
 * iOS Safari requires secure context for getUserMedia.
 */
function isSecureContext() {
  return window.isSecureContext === true;
}

/**
 * Gets user-friendly error message for getUserMedia failures.
 */
function getMediaErrorMessage(err) {
  const name = err?.name || "";
  const msg = err?.message || "";
  if (name === "NotAllowedError" || msg.includes("Permission denied") || msg.includes("denied")) {
    return "Mikrofon izni reddedildi. iOS'ta: Ayarlar → Safari → Mikrofon → İzin ver. Android'de: Site ayarları → Mikrofon → İzin ver.";
  }
  if (name === "NotFoundError" || msg.includes("No audio input") || msg.includes("not found")) {
    return "Mikrofon bulunamadı. Cihazınızda çalışan bir mikrofon olduğundan emin olun.";
  }
  if (name === "NotReadableError" || msg.includes("in use") || msg.includes("busy")) {
    return "Mikrofon başka bir uygulamada kullanılıyor. Diğer uygulamaları kapatın ve tekrar deneyin.";
  }
  if (name === "OverconstrainedError" || msg.includes("constraint")) {
    return "Mikrofon ayarları uyumsuz. Basit mod deneniyor...";
  }
  if (!isSecureContext()) {
    return "Güvenli bağlam gerekli (HTTPS veya localhost). iOS'ta LAN IP (192.168.x.x) ile mikrofon çalışmaz. localhost veya HTTPS kullanın.";
  }
  return `Mikrofon hatası: ${msg || name || "Bilinmeyen hata"}`;
}

/**
 * Records microphone audio as 16 kHz mono WAV, which is what the
 * Whisper / phoneme pipeline expects.
 */
export class WavRecorder {
  constructor() {
    this.ctx = null;
    this.stream = null;
    this.proc = null;
    this.source = null;
    this.gain = null;
    this.chunks = [];
    this.active = false;
  }

  get recording() {
    return this.active;
  }

  async start() {
    if (this.active) return;

    // Check secure context first (iOS requirement)
    if (!isSecureContext()) {
      const err = new Error("Güvenli bağlam gerekli (HTTPS veya localhost). iOS'ta LAN IP ile mikrofon çalışmaz.");
      err.name = "InsecureContextError";
      throw err;
    }

    // Try with full constraints first
    let constraints = {
      audio: {
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
        sampleRate: 16000,
        channelCount: 1,
      },
    };

    try {
      this.stream = await navigator.mediaDevices.getUserMedia(constraints);
    } catch (err) {
      // If OverconstrainedError, retry with minimal constraints (helps on iOS)
      if (err.name === "OverconstrainedError" || err.message?.includes("constraint")) {
        try {
          constraints = { audio: true }; // Simplest possible
          this.stream = await navigator.mediaDevices.getUserMedia(constraints);
        } catch (err2) {
          throw new Error(getMediaErrorMessage(err2));
        }
      } else {
        throw new Error(getMediaErrorMessage(err));
      }
    }

    this.ctx = new AudioContext({ sampleRate: 16000 });
    this.chunks = [];
    this.source = this.ctx.createMediaStreamSource(this.stream);
    this.proc = this.ctx.createScriptProcessor(4096, 1, 1);
    this.proc.onaudioprocess = (e) => {
      if (this.active) this.chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
    };
    this.gain = this.ctx.createGain();
    this.gain.gain.value = 0; // Mute local playback
    this.source.connect(this.proc);
    this.proc.connect(this.gain);
    this.gain.connect(this.ctx.destination);
    this.active = true;
  }

  stop() {
    this.active = false;
    const sampleRate = this.ctx ? this.ctx.sampleRate : 16000;
    try { this.proc?.disconnect(); } catch (_) { /* noop */ }
    try { this.source?.disconnect(); } catch (_) { /* noop */ }
    try { this.gain?.disconnect(); } catch (_) { /* noop */ }
    try { this.stream?.getTracks().forEach((t) => t.stop()); } catch (_) { /* noop */ }
    try { this.ctx?.close(); } catch (_) { /* noop */ }
    this.ctx = null;
    this.stream = null;
    this.proc = null;
    this.source = null;
    this.gain = null;

    const total = this.chunks.reduce((a, c) => a + c.length, 0);
    const merged = new Float32Array(total);
    let off = 0;
    for (const c of this.chunks) {
      merged.set(c, off);
      off += c.length;
    }
    this.chunks = [];
    const blob = encodeWAV(merged, sampleRate);
    return {
      blob,
      sampleRate,
      duration: total / sampleRate,
      url: URL.createObjectURL(blob),
    };
  }

  cancel() {
    this.active = false;
    try { this.proc?.disconnect(); } catch (_) { /* noop */ }
    try { this.source?.disconnect(); } catch (_) { /* noop */ }
    try { this.gain?.disconnect(); } catch (_) { /* noop */ }
    try { this.stream?.getTracks().forEach((t) => t.stop()); } catch (_) { /* noop */ }
    try { this.ctx?.close(); } catch (_) { /* noop */ }
    this.ctx = null;
    this.stream = null;
    this.proc = null;
    this.source = null;
    this.gain = null;
    this.chunks = [];
  }
}

/** MediaRecorder wrapper used by the voice-cloning form (webm/mp4/ogg). */
export function pickMime() {
  const opts = ["audio/webm", "audio/mp4", "audio/ogg"];
  for (const m of opts) {
    if (window.MediaRecorder && MediaRecorder.isTypeSupported(m)) return m;
  }
  return "";
}

export function playB64(audioEl, b64) {
  audioEl.src = "data:audio/wav;base64," + b64;
  return audioEl.play().catch(() => {});
}
