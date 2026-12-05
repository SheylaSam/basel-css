# Trainingsdaten Weg A (LoRA-Feintuning Apertus)

Erzeugt mit `python3 src/training/trainingsdaten.py` am 5.12.2026, 01:40. Plan und Go/No-go: [docs/stand.md](../../docs/stand.md), «Zwei Wege bis 11:00».

| Datei | Inhalt |
| --- | --- |
| `trainingsdaten.jsonl` | `dialekt` (hd, bs, ag), `frage`, `antwort`, `quelle`, `geprueft` |
| `chat.jsonl` | dasselbe als `{"messages": [system, user, assistant]}` |
| `umschreiben.jsonl` | hochdeutsche Antwort → Dialekt, mit dem Prompt aus `core/dialekt.py` (empfohlener Einbau) |
| `ag_vorlagen.json` | 13 Aargauer Satzvorlagen der Rechenantwort, von Hand, ungeprüft |

## Zeilen

| Dialekt | Quelle | geprüft | Zeilen |
| --- | --- | --- | --- |
| hd | rechnung (Code, exakte Beträge) | ja | 101 |
| bs | rechnung (`dialekt_saetze.json`, Andrea) | ja | 101 |
| ag | rechnung (`ag_vorlagen.json`) | **nein** | 101 |
| hd | testlauf (Core-Antworten, Testlauf 81/81) | ja | 50 |
| bs | testlauf (Apertus umgeschrieben) | **nein** | 47 |
| ag | testlauf (Apertus umgeschrieben) | **nein** | 50 |

Die Frage steht immer hochdeutsch. Whisper schreibt Mundart hochdeutsch, so kommt die Frage auch in der Demo an Apertus. Angriffe (Prompt-Injection) und französische/italienische Fälle sind nicht dabei.

## Bekannte Grenzen

- **Umgeschriebene Testlauf-Antworten sind oft halb hochdeutsch:** bs 33 von 47, ag 30 von 50 mit mindestens zwei hochdeutschen Formen («Ich bin e KI-Assistent», «mit meine Quellen»). Wer damit trainiert, bringt Apertus seine eigene halbe Mundart bei. Empfehlung: mit `geprueft: true` trainieren, ag-Rechenfälle dazu, die übrigen nur nach Durchsicht.
- **Aargau:** Niemand im Team spricht Aargauerdeutsch. Die Vorlagen sind nach den Zürcher Sätzen geschrieben.
- **Wenig Vielfalt:** 101 Rechenfälle aus drei Fragevorlagen, 50 Sachfragen. Für ein LoRA ist das wenig. Gegen Auswendiglernen hilft eine Prüfung mit Fragen, die nicht im Training waren (Go-Kriterium 2).
