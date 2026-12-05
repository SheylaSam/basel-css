/** Additive transport proposal. src/contracts.py remains authoritative for core. */
export type Language = "de" | "de-CH" | "it" | "fr" | "auto";
export type Behavior =
  "antwort" | "rueckfrage" | "keine_empfehlung" | "uebergabe" | "medizin";
export type Source = { label: string; url?: string };
/** Rechenweg aus dem Core (CHF), nur bei Rechenantworten. */
export type Calculation = {
  bill: number;
  deductible: number;
  deductibleBefore: number;
  fromDeductible: number;
  coPay: number;
  youPay: number;
  insurerPays: number;
  deductibleLeft: number;
  coPayLeft: number;
  coPayCap: number;
  capReached: boolean;
};
export type Contact = { label: string; url?: string; detail?: string };
/** Modellstatus von Apertus CSS V2 (Clariden), nur wenn der Server mit --apertus-v2 läuft. */
export type ApertusV2Status = {
  configured: boolean;
  /** null: noch nicht geprüft. */
  reachable: boolean | null;
  model: string | null;
  error: string | null;
  /** false: V2 nur für die Dialektfassung, keine Erkennung (--apertus-v2-ohne-hoeren). */
  hearing?: boolean;
  /** Schutzschalter nach Ausfall: V2 wird übersprungen, bis /health wieder antwortet. */
  paused?: boolean;
};
/** V2-Schritte eines Zugs: Status, Grund (z.B. warum Whisper gilt) und Latenzen in Sekunden. */
export type V2TurnInfo = {
  status: "ok" | "skipped" | "unavailable" | "timeout" | "error";
  reason?: string | null;
  latency: Record<string, number>;
};
/** Historischer, ungeprüfter Lexikonbeleg; nur Technikansicht, nie Teil der Antwort. */
export type LexiconHint = {
  lemma: string;
  variant: string;
  region: string;
  place?: string | null;
  source?: string | null;
  status: string;
  license: string;
};
export type Capabilities = {
  mock: boolean;
  asr: boolean;
  tts: boolean;
  streaming: boolean;
  /** Server nimmt getippte Fragen an (text.query). Fehlt bei älteren Servern. */
  text?: boolean;
  /** Dialekte mit lokaler Dialektstimme («Im Dialekt sprechen»). Fehlt bei älteren Servern. */
  dialectVoices?: string[];
  /** Nur mit Apertus CSS V2. */
  apertusV2?: ApertusV2Status;
  /** Von V2 trainierte Dialekte (Codes wie dialects). */
  v2Dialects?: string[];
};
export type VoiceEvent =
  | { type: "conversation.ready"; capabilities: Capabilities }
  | {
      type: "transcript.partial" | "transcript.final";
      text: string;
      language?: string;
      /** Nur mit V2: Rohtranskript von Whisper, Hörfassung von V2 und welche als Frage gilt. */
      whisperText?: string;
      normalizedText?: string | null;
      questionSource?: "v2" | "whisper";
      /** Von V2 erkannter Dialektcode, "de" für Hochdeutsch, null wenn nicht erkannt. */
      detectedDialect?: string | null;
    }
  | { type: "assistant.status"; status: "thinking" | "speaking" }
  | {
      type: "assistant.text";
      text: string;
      sources?: Source[];
      behavior?: Behavior;
      contacts?: Contact[];
      /** Dialektfassung von Core, nur wenn ein Dialekt gewählt war. */
      dialectText?: string;
      dialect?: string;
      /** reviewed: feste, geprüfte Sätze; apertus: von Apertus (70B) umgeschrieben; v2: Apertus CSS V2, Zahlen geprüft. */
      dialectSource?: "reviewed" | "apertus" | "v2";
      /** Warum keine Dialektfassung kam (z.B. Zahlen geändert); Hochdeutsch bleibt. */
      dialectFallback?: string;
      dialectRequested?: string;
      calculation?: Calculation;
      v2?: V2TurnInfo;
      /** Aktueller Modellstatus, bei jeder Antwort mitgesendet (Ausfall mitten im Gespräch). */
      apertusV2?: ApertusV2Status;
      /** Gesamtzeit des Zugs im Sprachserver, in Sekunden. */
      latencySeconds?: number;
      lexicon?: LexiconHint[];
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
  startListening(mimeType: string, speak: boolean, dialect?: string, dialectVoice?: boolean): void;
  sendAudioChunk(chunk: Blob): Promise<void>;
  stopListening(): void;
  /**
   * Getippte Frage: gleicher Weg wie Sprache, nur ohne Spracherkennung.
   * speak/dialectVoice wie bei startListening (der Server wertet sie bei
   * text.query noch nicht aus, siehe src/voice/server.py).
   */
  sendText(text: string, dialect?: string, speak?: boolean, dialectVoice?: boolean): void;
  interruptAssistant(): void;
  closeConversation(): void;
  onEvent(listener: (event: VoiceEvent) => void): () => void;
}

/**
 * Unterstützte Interaktionssprachen, zentral und in verbindlicher Reihenfolge:
 * Hochdeutsch, Schweizerdeutsch, Italienisch, Französisch.
 * Dieselben Codes (`de`, `de-CH`, `it`, `fr`) gelten für den Flutter-Client.
 */
export const languages: { value: Language; label: string; note: string }[] = [
  {
    value: "de",
    label: "Hochdeutsch",
    note: "Erste vollständige Sprachversion",
  },
  {
    value: "de-CH",
    label: "Schweizerdeutsch",
    note: "Dialekt wird nicht automatisch erkannt. Die Antwort erfolgt auf Hochdeutsch; die Dialektqualität ist ungeprüft.",
  },
  {
    value: "it",
    label: "Italiano",
    note: "Vorbereitet: Erkennung anschliessbar, passende Antwortstimme noch nicht angebunden.",
  },
  {
    value: "fr",
    label: "Français",
    note: "Vorbereitet: Erkennung verfügbar, passende Antwortstimme noch nicht angebunden.",
  },
];

/** Erkennungsmodus, getrennt von den vier Interaktionssprachen oben. */
export const AUTO_LANGUAGE: { value: Language; label: string; note: string } = {
  value: "auto",
  label: "Automatisch (Backend-Erkennung)",
  note: "Die Antwortsprache folgt nur dann der Erkennung, wenn das Backend eine Sprache meldet. Schweizerdeutsch wird nicht automatisch erkannt.",
};

/** Dialekt der Antwort; Codes wie DIALEKTE in src/core/dialekt.py, "" = Hochdeutsch. */
export const dialects: { value: string; label: string }[] = [
  { value: "", label: "Hochdeutsch" },
  { value: "vs", label: "Walliserdeutsch" },
  { value: "bs", label: "Baseldeutsch" },
  { value: "be", label: "Berndeutsch" },
  { value: "zh", label: "Zürichdeutsch" },
  { value: "ag", label: "Aargauerdeutsch" },
  { value: "lu", label: "Luzerner-/Innerschweizerdeutsch" },
  { value: "sg", label: "St. Gallerdeutsch" },
  { value: "gr", label: "Bündnerdeutsch" },
];

/** Dialektwahl «automatisch»: der von V2 erkannte Dialekt, falls trainiert; sonst Hochdeutsch. */
export const AUTO_DIALECT = "auto";

export function dialectLabel(code?: string | null): string | undefined {
  if (code === "de") return "Hochdeutsch";
  return dialects.find((dialect) => dialect.value === code)?.label ?? code ?? undefined;
}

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
