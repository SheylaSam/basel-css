import { useCallback, useEffect, useRef, useState } from "react";
import type {
  Capabilities,
  Contact,
  Language,
  Source,
  VoiceAdapter,
  VoiceEvent,
  Behavior,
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
  speak: boolean,
) {
  const [phase, setPhaseState] = useState<Phase>("idle");
  const [connected, setConnected] = useState(false);
  const [capabilities, setCapabilities] = useState<Capabilities>();
  const [turns, setTurns] = useState<Turn[]>([]);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [level, setLevel] = useState(0);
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
    setAudioBlocked(false);
    setCapabilities(undefined);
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
          break;
        case "transcript.partial":
        case "transcript.final":
          updateTurn({
            transcript: event.text,
            language: event.language,
            partial: event.type === "transcript.partial",
            failed: false,
          });
          break;
        case "assistant.status":
          // Actual audio playback determines "speaking"; server generation is processing.
          if (!playbackActive.current) setPhase("thinking");
          break;
        case "assistant.text":
          updateTurn({
            answer: event.text,
            sources: event.sources ?? [],
            contacts: event.contacts ?? [],
            behavior: event.behavior,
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
          "Du bist offline. Stelle die Verbindung wieder her und starte erneut.",
        );
      if (!adapter.current) {
        setPhase("connecting");
        adapter.current =
          mode === "mock" ? new MockAdapter() : new WebSocketAdapter();
        unsubscribe.current = adapter.current.onEvent(handleEvent);
        await adapter.current.startConversation(language);
      }
      if (currentOperation !== operation.current) return;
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
      });
      setPhase("permission");
      const mic = new Microphone();
      microphone.current = mic;
      await mic.start(
        (mimeType) => {
          turnId.current++;
          turnFinished.current = false;
          setTurns((previous) =>
            [
              ...previous.map((turn) =>
                turn.transcript ? turn : { ...turn, failed: true },
              ),
              emptyTurn(turnId.current),
            ].slice(-20),
          );
          adapter.current!.startListening(mimeType, speakRef.current);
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
            "Es ist gerade still. Sprich weiter oder sende deine Aufnahme.",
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
          "Verbindung verloren. Das Mikrofon wurde geschlossen. Starte erneut, sobald du online bist.",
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
    audioBlocked,
    online,
    start,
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
