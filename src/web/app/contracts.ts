/** Additive transport proposal. src/contracts.py remains authoritative for core. */
export type Language = "de" | "de-CH" | "it" | "fr" | "auto";
export type Behavior =
  "antwort" | "rueckfrage" | "keine_empfehlung" | "uebergabe" | "medizin";
export type Source = { label: string; url?: string };
export type Contact = { label: string; url?: string; detail?: string };
export type Capabilities = {
  mock: boolean;
  asr: boolean;
  tts: boolean;
  streaming: boolean;
};
export type VoiceEvent =
  | { type: "conversation.ready"; capabilities: Capabilities }
  | {
      type: "transcript.partial" | "transcript.final";
      text: string;
      language?: string;
    }
  | { type: "assistant.status"; status: "thinking" | "speaking" }
  | {
      type: "assistant.text";
      text: string;
      sources?: Source[];
      behavior?: Behavior;
      contacts?: Contact[];
    }
  | { type: "assistant.audio"; audio: ArrayBuffer | Blob; format: string }
  | { type: "assistant.interrupted" }
  | { type: "turn.complete" }
  | {
      type: "conversation.error";
      message: string;
      /** Session and history stay intact; the user can simply ask again. */
      recoverable?: boolean;
    };

export interface VoiceAdapter {
  startConversation(language: Language): Promise<void>;
  /** speak: ask the backend for an audio answer (stretch goal, off by default). */
  startListening(mimeType: string, speak: boolean): void;
  sendAudioChunk(chunk: Blob): Promise<void>;
  stopListening(): void;
  interruptAssistant(): void;
  closeConversation(): void;
  onEvent(listener: (event: VoiceEvent) => void): () => void;
}

export const languages: { value: Language; label: string; note: string }[] = [
  {
    value: "de",
    label: "Hochdeutsch",
    note: "Erste vollständige Sprachversion",
  },
  {
    value: "de-CH",
    label: "Schweizerdeutsch · ungeprüft",
    note: "Dialektqualität nicht validiert. Antwort vorerst auf Hochdeutsch.",
  },
  {
    value: "it",
    label: "Italiano · vorbereitet",
    note: "Lokale Spracherkennung anschliessbar; passende Antwortstimme noch nicht angebunden.",
  },
  {
    value: "fr",
    label: "Français · vorbereitet",
    note: "Lokale Spracherkennung verfügbar; passende Antwortstimme noch nicht angebunden.",
  },
  {
    value: "auto",
    label: "Erkannte Sprache verwenden",
    note: "Antwortsprache folgt der Erkennung. Audioausgabe ist derzeit nur auf Hochdeutsch angebunden; Dialekt bleibt ungeprüft.",
  },
];

/** Allow only useful, non-executable links supplied by the backend. */
export function safeLink(value?: string): string | undefined {
  if (!value) return;
  try {
    const url = new URL(value);
    if (["https:", "http:", "tel:"].includes(url.protocol)) return url.href;
  } catch {
    /* Display the label without a link. */
  }
}
