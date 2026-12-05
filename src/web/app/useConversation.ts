import { useCallback, useEffect, useRef, useState } from "react";
import type {
  Capabilities,
  Contact,
  Language,
  Source,
  VoiceAdapter,
  VoiceEvent,
  Behavior,
  Calculation,
  LexiconHint,
  V2TurnInfo,
} from "./contracts";
import { MockAdapter, WebSocketAdapter } from "./adapters";
import { Microphone, microphoneError, Speaker } from "./audio";

export type Phase =
  | "idle"
  | "connecting"
  | "permission"
  | "listening"
  | "thinking"
  | "speaking"
  | "interrupted"
  | "error";
export type Turn = {
  id: number;
  transcript: string;
  partial: boolean;
  answer: string;
  sources: Source[];
  contacts: Contact[];
  language?: string;
  behavior?: Behavior;
  /** Dialektfassung der Antwort, falls Core eine geliefert hat. */
  answerDialect?: string;
  dialect?: string;
  dialectSource?: "reviewed" | "apertus" | "v2";
  dialectFallback?: string;
  calculation?: Calculation;
  /** Nur mit Apertus CSS V2. */
  whisperText?: string;
  normalizedText?: string | null;
  questionSource?: "v2" | "whisper";
  detectedDialect?: string | null;
  v2?: V2TurnInfo;
  latencySeconds?: number;
  lexicon?: LexiconHint[];
  /** Beim Start der Frage gewählter Dialektcode ("" oder fehlend = Hochdeutsch). */
  dialectRequested?: string;
  /** Turn ended without a transcript (error or interruption). */
  failed?: boolean;
};
const emptyTurn = (id: number): Turn => ({
  id,
  transcript: "",
  partial: false,
  answer: "",
  sources: [],
  contacts: [],
});

export function useConversation(
  mode: "mock" | "server",
  language: Language,
  speak = false,
  dialect = "",
  dialectVoice = false,
) {
  const [phase, setPhaseState] = useState<Phase>("idle");
  const [connected, setConnected] = useState(false);
  const [capabilities, setCapabilities] = useState<Capabilities>();
  // Für sendText: Capabilities sind direkt nach connect() bekannt, der
  // State aber erst nach dem nächsten Render.
  const capabilitiesRef = useRef<Capabilities | undefined>(undefined);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [level, setLevel] = useState(0);
  const [playbackLevel, setPlaybackLevel] = useState(0);
  const [audioBlocked, setAudioBlocked] = useState(false);
  const [online, setOnline] = useState(navigator.onLine);
  const phaseRef = useRef<Phase>("idle");
  const adapter = useRef<VoiceAdapter | undefined>(undefined);
  const unsubscribe = useRef<(() => void) | undefined>(undefined);
  const microphone = useRef<Microphone | undefined>(undefined);
  const speaker = useRef<Speaker | undefined>(undefined);
  const operation = useRef(0);
  const turnId = useRef(0);
  const turnFinished = useRef(false);
  const playbackActive = useRef(false);
  // Read per turn, so toggling does not restart the conversation.
  const speakRef = useRef(speak);
  speakRef.current = speak;
  const dialectRef = useRef(dialect);
  dialectRef.current = dialect;
  const dialectVoiceRef = useRef(dialectVoice);
  dialectVoiceRef.current = dialectVoice;
  const setPhase = useCallback((value: Phase) => {
    phaseRef.current = value;
    setPhaseState(value);
  }, []);

  const end = useCallback(() => {
    operation.current++;
    unsubscribe.current?.();
    unsubscribe.current = undefined;
    microphone.current?.cancel();
    microphone.current = undefined;
    speaker.current?.stop();
    speaker.current = undefined;
    adapter.current?.closeConversation();
    adapter.current = undefined;
    setConnected(false);
    setLevel(0);
    setPlaybackLevel(0);
    setAudioBlocked(false);
    setCapabilities(undefined);
    capabilitiesRef.current = undefined;
    setPhase("idle");
  }, [setPhase]);

  const fail = useCallback(
    (message: string) => {
      end();
      setTurns((previous) =>
        previous.map((turn) =>
          turn.transcript ? turn : { ...turn, failed: true },
        ),
      );
      setError(message);
      setPhase("error");
    },
    [end, setPhase],
  );
  const updateTurn = useCallback((change: Partial<Turn>) => {
    const id = turnId.current;
    setTurns((previous) =>
      previous.map((turn) => (turn.id === id ? { ...turn, ...change } : turn)),
    );
  }, []);

  const handleEvent = useCallback(
    (event: VoiceEvent) => {
      switch (event.type) {
        case "conversation.ready":
          setConnected(true);
          setCapabilities(event.capabilities);
          capabilitiesRef.current = event.capabilities;
          break;
        case "transcript.partial":
        case "transcript.final":
          updateTurn({
            transcript: event.text,
            language: event.language,
            partial: event.type === "transcript.partial",
            failed: false,
            whisperText: event.whisperText,
            normalizedText: event.normalizedText,
            questionSource: event.questionSource,
            detectedDialect: event.detectedDialect,
          });
          break;
        case "assistant.status":
          // Actual audio playback determines "speaking"; server generation is processing.
          if (!playbackActive.current) setPhase("thinking");
          break;
        case "assistant.text":
          if (event.apertusV2) {
            const status = event.apertusV2;
            setCapabilities((previous) => (previous ? { ...previous, apertusV2: status } : previous));
            if (capabilitiesRef.current) capabilitiesRef.current = { ...capabilitiesRef.current, apertusV2: status };
          }
          updateTurn({
            answer: event.text,
            sources: event.sources ?? [],
            contacts: event.contacts ?? [],
            behavior: event.behavior,
            answerDialect: event.dialectText,
            dialect: event.dialect,
            dialectSource: event.dialectSource,
            dialectFallback: event.dialectFallback,
            calculation: event.calculation,
            v2: event.v2,
            latencySeconds: event.latencySeconds,
            lexicon: event.lexicon,
          });
          break;
        case "assistant.audio":
          playbackActive.current = true;
          speaker.current?.enqueue(
            event.audio instanceof Blob
              ? event.audio
              : new Blob([event.audio], { type: event.format }),
          );
          break;
        case "assistant.interrupted":
          break;
        case "turn.complete":
          turnFinished.current = true;
          if (!playbackActive.current) setPhase("idle");
          break;
        case "conversation.error":
          if (!event.recoverable) {
            fail(event.message);
            break;
          }
          // Keep the connection and the server-side history for follow-ups.
          microphone.current?.cancel();
          microphone.current = undefined;
          setLevel(0);
          setTurns((previous) =>
            previous.map((turn) =>
              turn.id === turnId.current && !turn.transcript
                ? { ...turn, failed: true }
                : turn,
            ),
          );
          setError(event.message);
          if (!playbackActive.current) setPhase("error");
          break;
      }
    },
    [fail, setPhase, updateTurn],
  );

  const stopListening = useCallback(async () => {
    if (phaseRef.current !== "listening") return;
    const currentOperation = operation.current;
    setPhase("thinking");
    setNotice("");
    setLevel(0);
    await microphone.current?.stop();
    if (currentOperation === operation.current)
      adapter.current?.stopListening();
  }, [setPhase]);

  // Lautsprecher einmal pro Gespräch anlegen (Sprache und Text teilen ihn).
  const ensureSpeaker = () => {
    speaker.current ??= new Speaker((state) => {
      if (state === "playing") {
        playbackActive.current = true;
        setAudioBlocked(false);
        setPhase("speaking");
      }
      if (state === "idle") {
        playbackActive.current = false;
        if (turnFinished.current) setPhase("idle");
      }
      if (state === "blocked") {
        setAudioBlocked(true);
        setPhase("idle");
      }
      if (state === "error") {
        playbackActive.current = false;
        setAudioBlocked(false);
        setNotice(
          "Audio konnte nicht abgespielt werden. Die Textantwort ist verfügbar.",
        );
        setPhase("idle");
      }
    }, setPlaybackLevel);
  };

  const connect = async () => {
    if (adapter.current) return;
    setPhase("connecting");
    adapter.current =
      mode === "mock" ? new MockAdapter() : new WebSocketAdapter();
    unsubscribe.current = adapter.current.onEvent(handleEvent);
    await adapter.current.startConversation(language);
  };

  const start = useCallback(async () => {
    if (["connecting", "permission", "listening"].includes(phaseRef.current))
      return;
    const currentOperation = ++operation.current;
    setError("");
    setNotice("");
    setAudioBlocked(false);
    speaker.current?.stop();
    playbackActive.current = false;
    adapter.current?.interruptAssistant();
    try {
      if (!navigator.onLine && mode === "server")
        throw new Error(
          "Sie sind offline. Stellen Sie die Verbindung wieder her und starten Sie erneut.",
        );
      await connect();
      if (currentOperation !== operation.current) return;
      ensureSpeaker();
      setPhase("permission");
      const mic = new Microphone();
      microphone.current = mic;
      await mic.start(
        (mimeType) => {
          turnId.current++;
          turnFinished.current = false;
          const dialectRequested = dialectRef.current;
          setTurns((previous) =>
            [
              ...previous.map((turn) =>
                turn.transcript ? turn : { ...turn, failed: true },
              ),
              { ...emptyTurn(turnId.current), dialectRequested },
            ].slice(-20),
          );
          adapter.current!.startListening(
            mimeType,
            speakRef.current,
            dialectRequested,
            dialectVoiceRef.current,
          );
          setPhase("listening");
        },
        (chunk) => {
          if (currentOperation !== operation.current) return;
          void adapter.current
            ?.sendAudioChunk(chunk)
            .catch((error: unknown) => {
              if (currentOperation === operation.current)
                fail(microphoneError(error));
            });
        },
        setLevel,
        () =>
          setNotice(
            "Es ist gerade still. Sprechen Sie weiter oder senden Sie Ihre Aufnahme.",
          ),
        () => {
          setNotice("60 Sekunden erreicht. Die Aufnahme wird gesendet.");
          void stopListening();
        },
        fail,
      );
    } catch (error) {
      if (currentOperation === operation.current) fail(microphoneError(error));
    }
  }, [fail, handleEvent, language, mode, setPhase, stopListening]);

  const sendText = useCallback(
    async (raw: string) => {
      const text = raw.trim().slice(0, 1000);
      if (!text || ["connecting", "permission", "listening"].includes(phaseRef.current))
        return false;
      const currentOperation = ++operation.current;
      setError("");
      setNotice("");
      setAudioBlocked(false);
      speaker.current?.stop();
      playbackActive.current = false;
      try {
        if (!navigator.onLine && mode === "server")
          throw new Error(
            "Sie sind offline. Stellen Sie die Verbindung wieder her und versuchen Sie es erneut.",
          );
        await connect();
        if (currentOperation !== operation.current) return false;
        // Ältere Server ignorieren text.query: lieber sofort klar melden.
        if (mode === "server" && capabilitiesRef.current?.text !== true)
          throw new Error(
            "Dieser Sprachserver kennt die Texteingabe noch nicht. Starten Sie ihn neu oder nutzen Sie das Mikrofon.",
          );
        ensureSpeaker();
        turnId.current++;
        turnFinished.current = false;
        const dialectRequested = dialectRef.current;
        setTurns((previous) =>
          [
            ...previous,
            { ...emptyTurn(turnId.current), transcript: text, dialectRequested },
          ].slice(-20),
        );
        setPhase("thinking");
        adapter.current!.sendText(
          text,
          dialectRequested,
          speakRef.current,
          dialectVoiceRef.current,
        );
        return true;
      } catch (error) {
        if (currentOperation === operation.current)
          fail(error instanceof Error ? error.message : "Senden fehlgeschlagen.");
        return false;
      }
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [fail, handleEvent, language, mode, setPhase],
  );

  const interrupt = useCallback(() => {
    speaker.current?.stop();
    playbackActive.current = false;
    setAudioBlocked(false);
    adapter.current?.interruptAssistant();
    setPhase("interrupted");
  }, [setPhase]);

  useEffect(() => {
    end();
    setTurns([]);
    setError("");
    setNotice("");
    return end;
  }, [mode, language, end]);

  useEffect(() => {
    const onOffline = () => {
      setOnline(false);
      if (adapter.current && mode === "server")
        fail(
          "Verbindung verloren. Das Mikrofon wurde geschlossen. Starten Sie erneut, sobald Sie online sind.",
        );
    };
    const onOnline = () => setOnline(true);
    const onPageHide = () => end();
    window.addEventListener("offline", onOffline);
    window.addEventListener("online", onOnline);
    window.addEventListener("pagehide", onPageHide);
    return () => {
      window.removeEventListener("offline", onOffline);
      window.removeEventListener("online", onOnline);
      window.removeEventListener("pagehide", onPageHide);
    };
  }, [end, fail, mode]);

  return {
    phase,
    connected,
    capabilities,
    turns,
    error,
    notice,
    level,
    playbackLevel,
    audioBlocked,
    online,
    start,
    sendText,
    stopListening,
    interrupt,
    end,
    resumeAudio: () => speaker.current?.resume(),
    clear: () => {
      end();
      setTurns([]);
      setError("");
      setNotice("");
    },
  };
}
