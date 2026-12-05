import type { Language, VoiceAdapter, VoiceEvent } from "./contracts";

/** Technische V2-Felder prüfen; Ungültiges entfällt, die Antwort selbst bleibt. */
function sanitizeV2(event: Record<string, unknown>) {
  const isString = (value: unknown) => typeof value === "string";
  if (!["reviewed", "apertus", "v2", undefined].includes(event.dialectSource as string)) delete event.dialectSource;
  if (event.dialectFallback !== undefined && !isString(event.dialectFallback)) delete event.dialectFallback;
  if (event.dialectRequested !== undefined && !isString(event.dialectRequested)) delete event.dialectRequested;
  if (event.latencySeconds !== undefined && !Number.isFinite(event.latencySeconds)) delete event.latencySeconds;
  const v2 = event.v2 as Record<string, unknown> | undefined;
  if (v2 !== undefined) {
    const latency = v2 && typeof v2 === "object" ? (v2.latency as Record<string, unknown>) : undefined;
    const valid =
      v2 &&
      typeof v2 === "object" &&
      ["ok", "skipped", "unavailable", "timeout", "error"].includes(String(v2.status)) &&
      (v2.reason === undefined || v2.reason === null || isString(v2.reason)) &&
      latency &&
      typeof latency === "object" &&
      Object.values(latency).every((value) => Number.isFinite(value));
    if (!valid) delete event.v2;
  }
  if (event.apertusV2 !== undefined) {
    const status = event.apertusV2 as Record<string, unknown> | null;
    const valid =
      status !== null &&
      typeof status === "object" &&
      typeof status.configured === "boolean" &&
      (status.reachable === null || typeof status.reachable === "boolean");
    if (!valid) delete event.apertusV2;
  }
  if (event.lexicon !== undefined) {
    const valid =
      Array.isArray(event.lexicon) &&
      event.lexicon.length <= 10 &&
      event.lexicon.every(
        (item: unknown) =>
          item !== null &&
          typeof item === "object" &&
          ["lemma", "variant", "region", "status", "license"].every((key) =>
            isString((item as Record<string, unknown>)[key]),
          ),
      );
    if (!valid) delete event.lexicon;
  }
}

function validateEvent(event: Record<string, unknown>): VoiceEvent {
  const strings = (...values: unknown[]) =>
    values.every((value) => typeof value === "string");
  switch (event.type) {
    case "conversation.ready": {
      const caps = event.capabilities as Record<string, unknown> | undefined;
      if (
        !caps ||
        !["mock", "asr", "tts", "streaming"].every(
          (key) => typeof caps[key] === "boolean",
        )
      )
        break;
      return event as VoiceEvent;
    }
    case "transcript.partial":
    case "transcript.final":
      if (
        strings(event.text) &&
        (event.language === undefined || strings(event.language))
      ) {
        // Zusatzfelder von V2: ungültige still verwerfen statt den Zug zu verlieren.
        const optionalText = (value: unknown) => value === undefined || value === null || strings(value);
        if (!optionalText(event.whisperText) || event.whisperText === null) delete event.whisperText;
        if (!optionalText(event.normalizedText)) delete event.normalizedText;
        if (!optionalText(event.detectedDialect)) delete event.detectedDialect;
        if (event.questionSource !== "v2" && event.questionSource !== "whisper") delete event.questionSource;
        return event as VoiceEvent;
      }
      break;
    case "assistant.status":
      if (event.status === "thinking" || event.status === "speaking")
        return event as VoiceEvent;
      break;
    case "assistant.text": {
      if (!strings(event.text)) break;
      if (
        event.behavior !== undefined &&
        ![
          "antwort",
          "rueckfrage",
          "keine_empfehlung",
          "uebergabe",
          "medizin",
        ].includes(String(event.behavior))
      )
        break;
      const validList = (value: unknown) =>
        value === undefined ||
        (Array.isArray(value) &&
          value.length <= 50 &&
          value.every((item: unknown) => {
            if (!item || typeof item !== "object") return false;
            const entry = item as Record<string, unknown>;
            return (
              strings(entry.label) &&
              (entry.url === undefined || strings(entry.url)) &&
              (entry.detail === undefined || strings(entry.detail))
            );
          }));
      if (
        validList(event.sources) &&
        validList(event.contacts) &&
        (event.dialectText === undefined || strings(event.dialectText)) &&
        (event.dialect === undefined || strings(event.dialect))
      ) {
        sanitizeV2(event);
        return event as VoiceEvent;
      }
      break;
    }
    case "conversation.error":
      if (
        strings(event.message) &&
        (event.recoverable === undefined ||
          typeof event.recoverable === "boolean")
      )
        return event as VoiceEvent;
      break;
    case "assistant.interrupted":
    case "turn.complete":
      return event as VoiceEvent;
  }
  throw new Error("Ungültiges Sprachereignis");
}

class Events {
  private listeners = new Set<(event: VoiceEvent) => void>();
  onEvent(listener: (event: VoiceEvent) => void) {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }
  protected emit(event: VoiceEvent) {
    this.listeners.forEach((listener) => listener(event));
  }
}

/** Honest UI fixture: records real audio, but performs no ASR or insurance logic. */
export class MockAdapter extends Events implements VoiceAdapter {
  private generation = 0;
  private bytes = 0;
  private timer?: ReturnType<typeof setTimeout>;
  private abort?: AbortController;
  private speak = false;
  async startConversation(_language: Language) {
    this.emit({
      type: "conversation.ready",
      capabilities: { mock: true, asr: false, tts: true, streaming: false },
    });
  }
  startListening(_mimeType: string, speak: boolean, _dialect?: string, _dialectVoice?: boolean) {
    this.bytes = 0;
    this.speak = speak;
  }
  async sendAudioChunk(chunk: Blob) {
    this.bytes += chunk.size;
  }
  stopListening() {
    const generation = ++this.generation;
    this.emit({ type: "assistant.status", status: "thinking" });
    this.timer = setTimeout(() => {
      void this.respond(generation);
    }, 450);
  }
  sendText(text: string, _dialect?: string) {
    const generation = ++this.generation;
    clearTimeout(this.timer);
    this.emit({ type: "assistant.status", status: "thinking" });
    this.timer = setTimeout(() => {
      if (generation !== this.generation) return;
      this.emit({ type: "transcript.final", text });
      this.emit({
        type: "assistant.text",
        text: "Dies ist eine Demo der Oberfläche. Ihre Nachricht wurde empfangen. Die fachlichen Antworten sind hier noch nicht verbunden.",
        sources: [],
      });
      this.emit({ type: "turn.complete" });
    }, 450);
  }
  private async respond(generation: number) {
    if (generation !== this.generation) return;
    this.emit({
      type: "transcript.final",
      text: `Audio aufgenommen (${Math.round(this.bytes / 1024)} KB). Im UI-Mock wird keine Sprache erkannt.`,
    });
    this.emit({
      type: "assistant.text",
      text: "Dies ist eine Demo der Sprachoberfläche. Ihre Aufnahme wurde empfangen. Die Spracherkennung und die fachlichen Antworten sind hier noch nicht verbunden. Sie können diese Antwort jederzeit mit dem Mikrofonknopf unterbrechen.",
      sources: [],
    });
    if (!this.speak) {
      this.emit({ type: "turn.complete" });
      return;
    }
    this.abort = new AbortController();
    try {
      const response = await fetch("/demo-response.wav", {
        signal: this.abort.signal,
      });
      if (!response.ok) throw new Error();
      const audio = await response.blob();
      if (generation !== this.generation) return;
      this.emit({ type: "assistant.audio", audio, format: "audio/wav" });
    } catch (error) {
      if (
        generation === this.generation &&
        !(error instanceof DOMException && error.name === "AbortError")
      ) {
        this.emit({
          type: "conversation.error",
          message:
            "Die lokale Demo-Audiodatei fehlt. Die Textantwort bleibt verfügbar.",
          recoverable: true,
        });
      }
    }
    if (generation === this.generation) this.emit({ type: "turn.complete" });
  }
  interruptAssistant() {
    this.generation++;
    clearTimeout(this.timer);
    this.abort?.abort();
    this.emit({ type: "assistant.interrupted" });
  }
  closeConversation() {
    this.interruptAssistant();
    this.bytes = 0;
  }
}

type Envelope = { id: number; turn: number; event: Record<string, unknown> };

/** Same-origin WebSocket transport for the proposed local voice bridge. */
export class WebSocketAdapter extends Events implements VoiceAdapter {
  private socket?: WebSocket;
  private turn = 0;
  private lastId = -1;
  private pending = Promise.resolve();
  private connectReject?: (reason: Error) => void;
  private closed = false;
  private startTimer?: ReturnType<typeof setTimeout>;
  private turnTimer?: ReturnType<typeof setTimeout>;

  startConversation(language: Language): Promise<void> {
    this.closed = false;
    this.lastId = -1;
    const url = new URL("/voice/ws", location.href);
    url.protocol = location.protocol === "https:" ? "wss:" : "ws:";
    this.socket = new WebSocket(url);
    return new Promise((resolve, reject) => {
      this.connectReject = reject;
      this.startTimer = setTimeout(() => {
        reject(
          new Error(
            "Der Sprachserver antwortet nicht. Starten Sie den lokalen Adapter oder wählen Sie den UI-Mock.",
          ),
        );
        this.closeConversation();
      }, 12_000);
      this.socket!.onopen = () =>
        this.send({ type: "conversation.start", language });
      this.socket!.onmessage = (message) => {
        try {
          const envelope = JSON.parse(String(message.data)) as Envelope;
          if (
            !Number.isSafeInteger(envelope.id) ||
            !Number.isSafeInteger(envelope.turn) ||
            envelope.id <= this.lastId
          )
            return;
          this.lastId = envelope.id;
          if (envelope.event.type === "conversation.ready") {
            clearTimeout(this.startTimer);
            this.connectReject = undefined;
            this.emit(validateEvent(envelope.event));
            resolve();
            return;
          }
          if (envelope.turn !== this.turn) return; // Ignore late/cancelled turns.
          if (
            envelope.event.type === "turn.complete" ||
            envelope.event.type === "conversation.error"
          )
            clearTimeout(this.turnTimer);
          if (envelope.event.type === "assistant.audio") {
            const base64 = envelope.event.base64;
            const format = envelope.event.format;
            if (
              typeof base64 !== "string" ||
              base64.length > 24_000_000 ||
              typeof format !== "string" ||
              !format.startsWith("audio/")
            )
              throw new Error();
            const bytes = Uint8Array.from(atob(base64), (char) =>
              char.charCodeAt(0),
            );
            this.emit({
              type: "assistant.audio",
              audio: new Blob([bytes], { type: format }),
              format,
            });
          } else {
            this.emit(validateEvent(envelope.event));
          }
        } catch {
          this.emit({
            type: "conversation.error",
            message: "Der Sprachserver hat ein ungültiges Ereignis geliefert.",
          });
        }
      };
      this.socket!.onerror = () =>
        reject(
          new Error("Keine Verbindung zum Sprachserver. Prüfen Sie, ob er läuft."),
        );
      this.socket!.onclose = (close) => {
        clearTimeout(this.startTimer);
        clearTimeout(this.turnTimer);
        this.connectReject?.(
          new Error("Die Verbindung zum Sprachserver wurde geschlossen."),
        );
        this.connectReject = undefined;
        if (!this.closed)
          this.emit({
            type: "conversation.error",
            message:
              close.code === 4000
                ? "Die Sitzung wurde nach 10 Minuten ohne Aktivität beendet. Starten Sie das Gespräch erneut."
                : "Verbindung unterbrochen. Starten Sie das Gespräch erneut.",
          });
      };
    });
  }
  private send(value: object) {
    if (this.socket?.readyState !== WebSocket.OPEN)
      throw new Error("Die Verbindung zum Sprachserver ist nicht bereit.");
    this.socket.send(JSON.stringify(value));
  }
  startListening(mimeType: string, speak: boolean, dialect?: string, dialectVoice?: boolean) {
    this.turn++;
    this.pending = Promise.resolve();
    this.send({
      type: "audio.start",
      turn: this.turn,
      mimeType,
      speak,
      ...(dialect ? { dialect } : {}),
      ...(dialect && dialectVoice ? { dialectVoice: true } : {}),
    });
  }
  async sendAudioChunk(chunk: Blob) {
    const turn = this.turn;
    // Blob conversion is asynchronous; preserve capture order and cancellation.
    this.pending = this.pending.then(async () => {
      const data = await chunk.arrayBuffer();
      if (turn !== this.turn || this.closed) return;
      if (!this.socket || this.socket.readyState !== WebSocket.OPEN)
        throw new Error("Verbindung verloren. Bitte erneut aufnehmen.");
      if (this.socket.bufferedAmount > 2_000_000)
        throw new Error(
          "Die Verbindung ist zu langsam. Bitte erneut aufnehmen.",
        );
      this.socket.send(data);
    });
    return this.pending;
  }
  stopListening() {
    const turn = this.turn;
    void this.pending
      .then(() => {
        if (turn === this.turn && !this.closed) {
          this.send({ type: "audio.end", turn });
          this.turnTimer = setTimeout(() => {
            // Invalidate the turn so late server events are dropped and the
            // server releases its work for this turn.
            this.interruptAssistant();
            this.emit({
              type: "conversation.error",
              message:
                "Die Verarbeitung dauert zu lange. Bitte erneut aufnehmen.",
              recoverable: true,
            });
          }, 120_000);
        }
      })
      .catch((error: Error) =>
        this.emit({ type: "conversation.error", message: error.message }),
      );
  }
  sendText(text: string, dialect?: string, speak?: boolean, dialectVoice?: boolean) {
    clearTimeout(this.turnTimer);
    this.turn++;
    this.pending = Promise.resolve();
    this.send({
      type: "text.query",
      turn: this.turn,
      text,
      ...(dialect ? { dialect } : {}),
      // Gleiche Felder wie audio.start; nur gesetzt, wenn gewünscht.
      ...(speak ? { speak: true } : {}),
      ...(speak && dialect && dialectVoice ? { dialectVoice: true } : {}),
    });
    this.turnTimer = setTimeout(
      () =>
        this.emit({
          type: "conversation.error",
          message: "Die Verarbeitung dauert zu lange. Bitte erneut versuchen.",
        }),
      120_000,
    );
  }
  interruptAssistant() {
    clearTimeout(this.turnTimer);
    this.turn++;
    if (this.socket?.readyState === WebSocket.OPEN)
      this.send({ type: "assistant.interrupt", turn: this.turn });
  }
  closeConversation() {
    this.closed = true;
    this.turn++;
    clearTimeout(this.startTimer);
    clearTimeout(this.turnTimer);
    this.connectReject?.(new Error("Verbindungsaufbau abgebrochen."));
    this.connectReject = undefined;
    this.socket?.close(1000);
    this.socket = undefined;
  }
}
