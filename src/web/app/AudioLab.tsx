import { useEffect, useRef, useState } from "react";

type Result = {
  file: string;
  status: string;
  text?: string;
  sprache?: string;
  seconds?: number;
};

export function AudioLab({ enabled }: { enabled: boolean }) {
  const [results, setResults] = useState<Result[]>([]);
  const [busy, setBusy] = useState(false);
  const controller = useRef<AbortController | undefined>(undefined);
  useEffect(() => () => controller.current?.abort(), []);

  async function run(files: FileList | null) {
    if (!files?.length) return;
    controller.current?.abort();
    const abort = new AbortController();
    controller.current = abort;
    const selected = Array.from(files).slice(0, 10);
    const rows: Result[] = selected.map((file) => ({
      file: file.name,
      status: "Wartet",
    }));
    setResults([...rows]);
    setBusy(true);
    for (let index = 0; index < selected.length; index++) {
      if (abort.signal.aborted) break;
      const file = selected[index];
      rows[index] = { file: file.name, status: "Erkennt Sprache …" };
      setResults([...rows]);
      const start = performance.now();
      try {
        if (file.size > 15_000_000) throw new Error("Datei grösser als 15 MB.");
        const response = await fetch("/voice/transcribe", {
          method: "POST",
          body: file,
          headers: { "Content-Type": file.type || "application/octet-stream" },
          signal: abort.signal,
        });
        if (!response.ok) {
          const error = (await response.json().catch(() => ({}))) as {
            error?: string;
          };
          throw new Error(
            error.error || `Sprachserver nicht bereit (${response.status}).`,
          );
        }
        const transcript = (await response.json()) as {
          text: string;
          sprache: string;
        };
        rows[index] = {
          file: file.name,
          status: "Fertig",
          ...transcript,
          seconds: Math.round((performance.now() - start) / 100) / 10,
        };
      } catch (error) {
        rows[index] = {
          file: file.name,
          status: abort.signal.aborted
            ? "Abgebrochen"
            : error instanceof Error
              ? error.message
              : "Fehler",
        };
      }
      setResults([...rows]);
    }
    if (abort.signal.aborted)
      setResults(
        rows.map((row) =>
          ["Wartet", "Erkennt Sprache …"].includes(row.status)
            ? { ...row, status: "Abgebrochen" }
            : row,
        ),
      );
    setBusy(false);
  }
  function download() {
    const url = URL.createObjectURL(
      new Blob(
        [
          JSON.stringify(
            { exportedAt: new Date().toISOString(), results },
            null,
            2,
          ),
        ],
        { type: "application/json" },
      ),
    );
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "asr-transkripte.json";
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return (
    <details className="audio-lab">
      <summary>
        Audio-Labor <span>Testdateien transkribieren</span>
      </summary>
      <div className="lab-content">
        <p>
          Bis zu zehn vorhandene Audiodateien auswählen. Die Erkennung läuft
          über den lokalen ASR-Adapter; Originaldateien bleiben unverändert.
          Ergebnisse liegen bis zum Export nur im Arbeitsspeicher.
        </p>
        {!enabled && (
          <p className="lab-note">
            Wählen Sie «Lokaler Sprachserver» und starten Sie den ASR-Adapter, um die
            Testaudios zu verarbeiten.
          </p>
        )}
        <label className="file-label">
          Audiodateien auswählen
          <input
            type="file"
            accept="audio/*,video/mp4,.wav,.mp3,.mp4,.ogg,.webm,.m4a"
            multiple
            disabled={!enabled || busy}
            onChange={(event) => {
              void run(event.target.files);
              event.target.value = "";
            }}
          />
        </label>
        <div className="lab-actions">
          {busy && (
            <button
              className="text-button"
              onClick={() => controller.current?.abort()}
            >
              Abbrechen
            </button>
          )}
          {results.length > 0 && (
            <button className="text-button" disabled={busy} onClick={download}>
              Transkripte als JSON exportieren ↓
            </button>
          )}
        </div>
        {results.length > 0 && (
          <ol className="lab-results" aria-live="polite">
            {results.map((result, index) => (
              <li key={index}>
                <strong>{result.file}</strong>
                <span>
                  {result.status}
                  {result.sprache
                    ? ` · ${result.sprache} · ${result.seconds} s`
                    : ""}
                </span>
                {result.text && <p>{result.text}</p>}
              </li>
            ))}
          </ol>
        )}
      </div>
    </details>
  );
}
