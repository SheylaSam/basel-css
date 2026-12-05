/** Capture is independent of ASR/transport. Encoded chunks belong to one container. */
export class Microphone {
  private stream?: MediaStream;
  private recorder?: MediaRecorder;
  private context?: AudioContext;
  private frame?: number;
  private maxTimer?: ReturnType<typeof setTimeout>;
  private silenceTimer?: ReturnType<typeof setTimeout>;
  private cancelled = false;
  private finish?: () => void;

  async start(
    onStart: (mimeType: string) => void,
    onChunk: (chunk: Blob) => void,
    onLevel: (level: number) => void,
    onSilence: () => void,
    onLimit: () => void,
    onFailure: (message: string) => void,
  ) {
    this.cancelled = false;
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia)
      throw new Error(
        "Mikrofonzugriff benötigt HTTPS oder localhost und einen unterstützten Browser.",
      );
    if (!window.MediaRecorder)
      throw new Error(
        "Dieser Browser unterstützt keine Audioaufnahme. Verwende eine aktuelle Version von Safari, Firefox oder Chrome.",
      );
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
        channelCount: 1,
      },
    });
    if (this.cancelled) {
      stream.getTracks().forEach((track) => track.stop());
      return;
    }
    this.stream = stream;
    try {
      const mimeType = [
        "audio/webm;codecs=opus",
        "audio/mp4",
        "audio/ogg;codecs=opus",
      ].find((type) => MediaRecorder.isTypeSupported(type));
      const recorder = new MediaRecorder(
        stream,
        mimeType ? { mimeType } : undefined,
      );
      this.recorder = recorder;
      recorder.ondataavailable = (event) => {
        if (!this.cancelled && event.data.size) onChunk(event.data);
      };
      recorder.onerror = () =>
        onFailure(
          "Die Audioaufnahme ist fehlgeschlagen. Bitte erneut aufnehmen.",
        );
      stream.getAudioTracks().forEach((track) => {
        track.onended = () => {
          if (!this.cancelled)
            onFailure("Das Mikrofon wurde getrennt. Bitte erneut verbinden.");
        };
      });
      onStart(recorder.mimeType);
      recorder.start(250);
      this.maxTimer = setTimeout(onLimit, 60_000);
      this.silenceTimer = setTimeout(onSilence, 8_000);
      // Meter only: no automatic barge-in or unsupported full-duplex claim.
      try {
        this.context = new AudioContext();
        const source = this.context.createMediaStreamSource(stream);
        const analyser = this.context.createAnalyser();
        analyser.fftSize = 512;
        source.connect(analyser);
        const data = new Uint8Array(analyser.fftSize);
        let lastMeterUpdate = 0;
        const update = (timestamp = 0) => {
          analyser.getByteTimeDomainData(data);
          const rms = Math.sqrt(
            data.reduce((sum, value) => sum + ((value - 128) / 128) ** 2, 0) /
              data.length,
          );
          if (timestamp - lastMeterUpdate >= 80) {
            onLevel(Math.min(1, rms * 6));
            lastMeterUpdate = timestamp;
          }
          if (rms > 0.014) {
            clearTimeout(this.silenceTimer);
            this.silenceTimer = setTimeout(onSilence, 8_000);
          }
          this.frame = requestAnimationFrame(update);
        };
        update();
      } catch {
        /* A missing meter must not prevent recording. */
      }
    } catch (error) {
      this.cancel();
      throw error;
    }
  }
  stop(): Promise<void> {
    const recorder = this.recorder;
    if (!recorder || recorder.state === "inactive") {
      this.release();
      return Promise.resolve();
    }
    return new Promise((resolve) => {
      this.finish = resolve;
      recorder.onstop = () => {
        this.release();
        this.finish?.();
        this.finish = undefined;
      };
      recorder.stop(); // Last dataavailable event precedes stop.
    });
  }
  cancel() {
    this.cancelled = true;
    if (this.recorder && this.recorder.state !== "inactive")
      this.recorder.stop();
    this.release();
    this.finish?.();
    this.finish = undefined;
  }
  private release() {
    clearTimeout(this.maxTimer);
    clearTimeout(this.silenceTimer);
    if (this.frame) cancelAnimationFrame(this.frame);
    this.stream?.getTracks().forEach((track) => {
      track.onended = null;
      track.stop();
    });
    this.stream = undefined;
    void this.context?.close().catch(() => {});
    this.context = undefined;
    this.recorder = undefined;
  }
}

export function microphoneError(error: unknown): string {
  if (error instanceof DOMException) {
    if (error.name === "NotSupportedError")
      return "Ihr Browser kann das Mikrofon nicht verwenden. Versuchen Sie eine aktuelle Version von Safari, Firefox oder Chrome und prüfen Sie die Mikrofoneinstellungen.";
    if (error.name === "NotAllowedError" || error.name === "SecurityError")
      return "Mikrofonzugriff abgelehnt. Erlauben Sie den Zugriff in den Website-Einstellungen Ihres Browsers und versuchen Sie es erneut.";
    if (error.name === "NotFoundError")
      return "Kein Mikrofon gefunden. Verbinden Sie ein Mikrofon und versuchen Sie es erneut.";
    if (error.name === "NotReadableError")
      return "Das Mikrofon ist nicht verfügbar. Prüfen Sie, ob eine andere Anwendung es verwendet.";
  }
  return error instanceof Error
    ? error.message
    : "Die Audioaufnahme konnte nicht gestartet werden.";
}

/** Ordered, cancellable playback with an explicit autoplay-recovery path. */
export class Speaker {
  private queue: Blob[] = [];
  private audio?: HTMLAudioElement;
  private url?: string;
  private generation = 0;
  private context?: AudioContext;
  private meterFrame?: number;
  constructor(
    private onState: (state: "playing" | "idle" | "blocked" | "error") => void,
    private onLevel?: (level: number) => void,
  ) {}
  enqueue(audio: Blob) {
    this.queue.push(audio);
    if (!this.audio) this.next();
  }
  private next() {
    this.cleanup();
    const blob = this.queue.shift();
    if (!blob) {
      this.onState("idle");
      return;
    }
    const generation = this.generation;
    this.url = URL.createObjectURL(blob);
    const audio = new Audio(this.url);
    this.audio = audio;
    audio.onended = () => {
      if (generation === this.generation) this.next();
    };
    audio.onerror = () => {
      if (generation === this.generation) {
        this.stop();
        this.onState("error");
      }
    };
    this.startMeter(audio, generation);
    void this.play(audio, generation);
  }
  /** Optionaler Wiedergabepegel für den Avatar; ohne WebAudio bleibt die Wiedergabe unverändert. */
  private startMeter(audio: HTMLAudioElement, generation: number) {
    if (!this.onLevel) return;
    try {
      this.context ??= new AudioContext();
      void this.context.resume().catch(() => {});
      const source = this.context.createMediaElementSource(audio);
      const analyser = this.context.createAnalyser();
      analyser.fftSize = 512;
      source.connect(analyser);
      analyser.connect(this.context.destination);
      const data = new Uint8Array(analyser.fftSize);
      let lastUpdate = 0;
      const update = (timestamp = 0) => {
        if (generation !== this.generation) return;
        analyser.getByteTimeDomainData(data);
        const rms = Math.sqrt(
          data.reduce((sum, value) => sum + ((value - 128) / 128) ** 2, 0) /
            data.length,
        );
        if (timestamp - lastUpdate >= 80) {
          this.onLevel?.(Math.min(1, rms * 5));
          lastUpdate = timestamp;
        }
        this.meterFrame = requestAnimationFrame(update);
      };
      update();
    } catch {
      /* Pegel ist optional; die direkte Wiedergabe bleibt der Rückfallweg. */
    }
  }
  private async play(audio: HTMLAudioElement, generation: number) {
    try {
      if (this.context?.state === "suspended")
        void this.context.resume().catch(() => {});
      await audio.play();
      if (generation === this.generation) this.onState("playing");
    } catch (error) {
      if (generation !== this.generation) return;
      if (error instanceof DOMException && error.name === "NotAllowedError")
        this.onState("blocked");
      else {
        this.stop();
        this.onState("error");
      }
    }
  }
  resume() {
    if (this.audio) void this.play(this.audio, this.generation);
  }
  stop() {
    this.generation++;
    this.queue = [];
    this.cleanup();
    this.onLevel?.(0);
  }
  private cleanup() {
    if (this.meterFrame) cancelAnimationFrame(this.meterFrame);
    this.meterFrame = undefined;
    if (this.audio) {
      this.audio.onended = null;
      this.audio.onerror = null;
      this.audio.pause();
      this.audio.removeAttribute("src");
      this.audio.load();
    }
    if (this.url) URL.revokeObjectURL(this.url);
    this.audio = undefined;
    this.url = undefined;
  }
}
