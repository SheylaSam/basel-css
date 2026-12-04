# src/eval

Testfälle und Testlauf V1–V6. Nur Standardbibliothek, Aufruf aus dem Repo-Root:

| Zweck | Befehl | Bericht |
| --- | --- | --- |
| Echter Lauf gegen `answer()` aus `src/core` | `python3.12 src/eval/testlauf.py` | `docs/testlauf.md` |
| Lauf gegen feste Antworten | `python3.12 src/eval/testlauf.py --attrappe` | `src/eval/testlauf_attrappe.md`, nicht im Repo |
| Guardrails gegen Angriffe, je dreimal echt | `python3.12 src/eval/angriffe.py` | Rohdaten zum Gegenlesen, nicht im Repo; Befund in `docs/guardrails.md` |
| Selbsttests | `python3.12 src/eval/test_testlauf.py` | – |

Verantwortlich: Sheyla. Regeln und Schnittstellen: [docs/struktur.md](../../docs/struktur.md).
