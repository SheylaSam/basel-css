# 🇨🇭 ClearCover — Hack Apertus Basel, Challenge Partner: CSS

## Voicebot for Swiss health insurance customers

<a href="https://github.com/SheylaSam/basel-css/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/SheylaSam/basel-css/actions/workflows/tests.yml/badge.svg"></a> <a href="https://www.python.org/"><img alt="Python: 3.11–3.14" src="https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB?logo=python&logoColor=white"></a> <a href="https://huggingface.co/swiss-ai/Apertus-v1.5-70B"><img alt="Model: Apertus v1.5-70B" src="https://img.shields.io/badge/Model-Apertus%20v1.5--70B-E05D44"></a> <a href="https://huggingface.co/swiss-ai/Apertus-v1.5-8B"><img alt="Router: Apertus v1.5-8B" src="https://img.shields.io/badge/Router-Apertus%20v1.5--8B-E05D44"></a> <a href="https://huggingface.co/swiss-ai"><img alt="HuggingFace: swiss-ai/Apertus-v1.5" src="https://img.shields.io/badge/HuggingFace-swiss--ai%2FApertus--v1.5-DFB317?logo=huggingface&logoColor=white"></a> <a href="#tech-stack"><img alt="Speech: Whisper small · Piper" src="https://img.shields.io/badge/Speech-Whisper%20small%20%C2%B7%20Piper-8A2BE2"></a> <a href="#english"><img alt="Languages: DE · FR · IT · Baseldeutsch" src="https://img.shields.io/badge/Languages-DE%20%C2%B7%20FR%20%C2%B7%20IT%20%C2%B7%20Baseldeutsch-007EC6"></a> <a href="https://react.dev/"><img alt="Frontend: React 19 · three.js" src="https://img.shields.io/badge/Frontend-React%2019%20%C2%B7%20three.js-149ECA?logo=react&logoColor=white"></a> <a href="LICENSE"><img alt="License: Apache-2.0 (code) / CC BY-NC (Basel voice)" src="https://img.shields.io/badge/License-Apache--2.0%20%28code%29%20%2F%20CC%20BY--NC%20%28Basel%20voice%29-4C1"></a>

An **Apertus-powered, source-grounded voicebot** that explains Swiss basic health insurance
(Franchise, Selbstbehalt, annual cap, bills) in **Swiss German, German, French or Italian**, spoken or typed.
It calculates amounts **in code**, cites the **official sources** behind every answer, asks back when a
question is unclear, and never gives a personal recommendation or medical advice.

*Ein Sprachassistent mit Apertus, der Fragen zur Grundversicherung auf Schweizerdeutsch, Hochdeutsch,
Französisch und Italienisch beantwortet: Beträge im Code gerechnet, jede Antwort mit offiziellen Quellen.*

**Team 404 Sleep Not Found** · [English](#english) · [Deutsch](#deutsch) · [Tech stack](#tech-stack) · [Technical report](technical_report.md)

Template repository for [Hack Apertus](https://hackapertus.ch/) submissions.
Every project keeps the same layout, so organizers and judges find the same
things in the same place.

Submissions must use the v1.5 Apertus model family.
The submission must comply with the [HackApertus T&C](https://hackapertus.ch/terms-and-conditions) and the [model and challenge requirements](https://hackapertus.notion.site/basel-challenges-model-requirements)

<a id="tech-stack"></a>

## 🧩 Tech stack · Technik

| Layer · Ebene | Component · Komponente | Role · Rolle | Licence · Lizenz |
| --- | --- | --- | --- |
| Language model | Apertus v1.5 70B (`swiss-ai/Apertus-v1.5-70B`) on the CSCS endpoint | Answers from the source corpus, listening along (`--mithoeren`), rewriting into dialect · Antworten aus dem Quellenkorpus, Mithören, Dialekt-Umschrift | Apache-2.0 + Acceptable Use Policy |
| Router | Apertus v1.5 8B (`swiss-ai/Apertus-v1.5-8B`) | Picks the behaviour: answer, clarify, no recommendation, hand-over, medical · Wählt das Verhalten | Apache-2.0 + AUP |
| Rules & calculation | Python code in `src/core` | Hard rules before the model, amounts calculated in code · Harte Regeln vor dem Modell, Beträge im Code | Apache-2.0 |
| Speech-to-text | Whisper `small` via faster-whisper, local | Swiss German, German, French, Italian · lokal auf dem Laptop | MIT |
| Text-to-speech | Piper `de_DE-thorsten-medium`; SwissDial Basel voice (`--basel-stimme`) | Reads answers aloud (opt-in) · liest Antworten vor (zuschaltbar) | CC0 / GPL-3.0 engine; Basel voice CC BY-NC 4.0 |
| Speech server | aiohttp WebSocket `/voice/ws` (`src/voice`) | Audio in, events out, one start command · ein Startbefehl | Apache-2.0, MIT |
| Interface | React 19, TypeScript, Vite, three.js / React Three Fiber (`src/web`) | myCSS portal demo with assistant and 3D bot · Portal-Nachbau mit Assistent und 3D-Bot | MIT |
| Knowledge | `src/knowledge/quellen.de.json` | Federal law (KVG/KVV) and official explanations, cited per answer · Quellen pro Antwort | public sources |
| Quality | `unittest`, `src/eval`, GitHub Actions | 93 typed test cases, 10 CSS recordings, Windows start test · Testfälle und Starttest | – |
| Optional | OmniVoice (`--omnivoice`), Apertus CSS V2 LoRA (`--apertus-v2`) | Multilingual TTS; fine-tuned dialect rewrite · nicht Teil der Standard-Demo | CC BY-NC weights; adapter see report |

Full list with versions, licences and limitations: [technical_report.md](technical_report.md), section «Models and components».

<a id="english"></a>

## 🇬🇧 English

### What ClearCover does

ClearCover is a voicebot for CSS customers. It answers general questions about Swiss basic health
insurance (deductible/Franchise, co-payment/Selbstbehalt, annual cap, bills) in Swiss German, German,
French and Italian, spoken or typed. It works through a bill step by step and names the official
sources behind every answer. It asks back when a question is unclear. It gives no personal
recommendation and no medical advice, and it does not look up personal policies or bills;
for that it refers to customer service. Ask «Was kannst du?» and it introduces itself as CSS Voice.
Amounts are calculated in code, Apertus v1.5 writes the answer. Details: [technical_report.md](technical_report.md).

### ▶️ Run it (judges start here)

Requirements: macOS, Linux or Windows 10/11, Python 3.11 to 3.14 (with an older or newer default `python3`, `run.py` restarts itself with an installed 3.11–3.14), Node.js 22.12 or newer, about 1 GB free disk.

```bash
cp .env.example .env          # then set LLM_API_KEY (LLM_NAME and LLM_BASE_URL are prefilled)
python3 src/voice/run.py --core core:answer --mithoeren --basel-stimme
```

On Windows (PowerShell or Command Prompt) the same two steps are:

```bat
copy .env.example .env
python src\voice\run.py --core core:answer --mithoeren --basel-stimme
```

If `python` is not found, use `py` instead.

Open http://127.0.0.1:8765 once the terminal shows `Running on`. The first start installs the
speech runtime and downloads Whisper `small` and the voices (about 700 MB, a few minutes).
The page opens on a «Login myCSS» screen: this is a demo login, just click «Login», no data needed.
If port 8765 is already in use (for example the bot still runs in another terminal), stop it with Ctrl+C
or add `--port 8766` to the command and open http://127.0.0.1:8766 instead.

- In the portal, open the assistant (bottom right) and click the sample-bill example «Konsultation 180, Labor 420, Röntgen 600 Franken …» (answer: 1,200 francs, with a «Rechenweg» card). Or hold the microphone button, or type. Try: *«Meine Franchise ist 300 Franken, die Rechnung 1000 Franken. Was zahle ich?»* (answer: 370 francs, with sources).
- Language: the portal assistant detects German, French or Italian by itself. The answer dialect (for example «Baseldeutsch») applies to German questions only. English is not supported and is politely declined.
- Speech output is off by default: tick «Antwort vorlesen» in the assistant. Spoken questions are read aloud; typed questions are answered as text.
- `--mithoeren`: Apertus listens along and corrects misheard words from Whisper. For this the recording is sent to the Apertus gateway (recordings in which the insurance number or other protected data is detected stay local); without the flag the audio never leaves the laptop.
- `--basel-stimme` (works only together with `--core`): choose «Baseldeutsch», tick «Antwort vorlesen», then «Im Dialekt sprechen». Only the reviewed Basel sentences are spoken with this voice; anything else is read by the Standard German voice. The Basel voice is CC BY-NC 4.0 (non-commercial).
- Without both flags the bot runs with Whisper and the Standard German voice only.
- The full-screen page http://127.0.0.1:8765/#assistent has the same assistant with its own language choice (Deutsch, Français, Italiano, «Automatisch erkennen»).

Architecture, models, licences, measurements and limitations: [technical_report.md](technical_report.md).

<a id="deutsch"></a>

## 🇨🇭 Deutsch

### Was ClearCover macht

ClearCover ist ein Sprachassistent für Kundinnen und Kunden der CSS. Er beantwortet allgemeine Fragen
zur Grundversicherung (Franchise, Selbstbehalt, Jahresobergrenze, Rechnungen) auf Schweizerdeutsch,
Hochdeutsch, Französisch und Italienisch, gesprochen oder getippt. Er rechnet eine Rechnung Schritt
für Schritt durch und nennt zu jeder Antwort die offiziellen Quellen. Ist eine Frage unklar, fragt
er nach. Er empfiehlt keine Franchise und keine Versicherung, gibt keinen medizinischen Rat und schaut
keine persönliche Police oder Abrechnung nach; dafür verweist er an den Kundenservice. Auf «Was kannst
du?» stellt er sich als CSS Voice vor. Beträge rechnet der Code, Apertus v1.5 formuliert die Antwort.
Details (auf Englisch): [technical_report.md](technical_report.md).

### ▶️ Starten (für die Jury)

Voraussetzungen: macOS, Linux oder Windows 10/11, Python 3.11 bis 3.14 (ist das Standard-`python3` älter
oder neuer, startet sich `run.py` selbst mit einem installierten 3.11–3.14 neu), Node.js 22.12 oder neuer,
etwa 1 GB freier Speicher.

```bash
cp .env.example .env          # danach LLM_API_KEY eintragen (LLM_NAME und LLM_BASE_URL sind vorausgefüllt)
python3 src/voice/run.py --core core:answer --mithoeren --basel-stimme
```

Unter Windows (PowerShell oder Eingabeaufforderung):

```bat
copy .env.example .env
python src\voice\run.py --core core:answer --mithoeren --basel-stimme
```

Wird `python` nicht gefunden, `py` verwenden.

Sobald im Terminal `Running on` steht, http://127.0.0.1:8765 öffnen. Der erste Start installiert die
Sprachlaufzeit und lädt Whisper `small` und die Stimmen (etwa 700 MB, einige Minuten).
Die Seite öffnet mit «Login myCSS»: ein Demo-Login, einfach auf «Login» klicken, keine Daten nötig.
Ist Port 8765 belegt (etwa weil der Bot noch in einem anderen Terminal läuft), diesen mit Ctrl+C beenden
oder `--port 8766` anhängen und http://127.0.0.1:8766 öffnen.

- Im Portal den Assistenten unten rechts öffnen und das Beispiel «Konsultation 180, Labor 420, Röntgen 600 Franken …» anklicken (Antwort: 1'200 Franken, mit Karte «Rechenweg»). Oder die Mikrofontaste halten oder tippen. Zum Beispiel: *«Meine Franchise ist 300 Franken, die Rechnung 1000 Franken. Was zahle ich?»* (Antwort: 370 Franken, mit Quellen).
- Sprache: Der Assistent im Portal erkennt Deutsch, Französisch und Italienisch selbst. Der Dialekt der Antwort (etwa «Baseldeutsch») gilt nur für deutsche Fragen. Englisch wird nicht unterstützt und freundlich abgelehnt.
- Sprachausgabe ist zuerst aus: im Assistenten «Antwort vorlesen» ankreuzen. Gesprochene Fragen werden vorgelesen, getippte als Text beantwortet.
- `--mithoeren`: Apertus hört mit und korrigiert falsch verstandene Wörter von Whisper. Dafür geht die Aufnahme an das Apertus-Gateway (Aufnahmen, in denen die Versichertennummer oder andere geschützte Daten erkannt werden, bleiben lokal); ohne die Option verlässt der Ton den Laptop nie.
- `--basel-stimme` (nur zusammen mit `--core`): «Baseldeutsch» wählen, «Antwort vorlesen» und dann «Im Dialekt sprechen» ankreuzen. Nur die geprüften Basler Sätze spricht diese Stimme, alles andere die hochdeutsche Stimme. Die Basler Stimme steht unter CC BY-NC 4.0 (nicht kommerziell).
- Ohne beide Optionen läuft der Bot nur mit Whisper und der hochdeutschen Stimme.
- Die Vollbildseite http://127.0.0.1:8765/#assistent hat denselben Assistenten mit eigener Sprachwahl (Deutsch, Français, Italiano, «Automatisch erkennen»).

Architektur, Modelle, Lizenzen, Messungen und Grenzen: [technical_report.md](technical_report.md) (Englisch).

## 🎯 The Challenge

Voicebot for Swiss Health Insurance Customers

The voicebot that helps customers understand the Swiss health insurance system, with sources and clarifying questions.

## 🔧 Resources & Tools

Check our resources & tools page for detailed information:
[Resources & Tools](https://hackapertus.notion.site/basel-resources-tools)

| Models           | URL                                      |
|------------------|------------------------------------------|
| Apertus v1.5 8B  | [huggingface.co/swiss-ai/Apertus-v1.5-8B](https://huggingface.co/swiss-ai/Apertus-v1.5-8B)  |
| Apertus v1.5 70B | [huggingface.co/swiss-ai/Apertus-v1.5-70B](https://huggingface.co/swiss-ai/Apertus-v1.5-70B) |

## The structure

Keep the files and directories as shown below — don't rename or move them.

| Path | What it is |
| --- | --- |
| `README.md` | The submission requirements |
| `technical_report.md` | The deeper write-up: architecture, evaluation, limitations |
| `challenge_description.md` | Complete Challenge description incl. deliverables 
| `LICENSE` | Apache-2.0 |
| `src/` | Your code |
| `docs/` | Team documents: measurements, structure, deck drafts |
| `data/` | Challenge data from CSS. The training dataset `css_training_dataset_v1` is not in the repository (it carries source texts); build it locally with `python3 src/training/css_dataset.py`, see [src/training/DATENSATZ.md](src/training/DATENSATZ.md) |
| `datasets/`, `scripts/` | Dialect lexicon (Idiotikon, SDS; CC BY-SA 4.0) and its import scripts; local research tool, derived data is never committed or delivered |

## Environment

- Include instructions for running the project in your technical report.
- Use the following environment variables:
```
LLM_NAME — name and version of the model
LLM_BASE_URL — endpoint base URL
LLM_API_KEY — your API key
```

## 📦 Submission Requirements & Deliverables

The submission must:
1. follow the template repo and include all prerequisite files and definitions
2. run end-to-end when judges try to run it

### Git repo (URL)
- Create your repo from this template (**Use this template**).
- Keep the layout as it is: don't rename or move its files.
- Set the repo to PUBLIC (Settings --> Collaborators --> Manage Visibility)
- Submit the URL of YOUR Git repo.

### Technical Report (pdf)
- Update [technical_report.md](technical_report.md) in this repository with all the details for your submission.
- Upload a pdf of your technical report to the root of the repo, named as `TeamName_Report.pdf`.
- Format: pdf, max. 6 pages w/o references
- Submit the pdf of the technical report.

### Demo video (URL)
- Max. 2 min demo video of your prototype
- Add the link to the **Demo** field at the top of [technical_report.md](technical_report.md)
- Submit the URL of the video.

### Pitch deck (pdf)
- Max. 10 slides

## Getting started

1. Click **Use this template** to create your own repository.

## AI tools and template

- Template: this repository was created from [HackApertus/basel-css](https://github.com/HackApertus/basel-css).
- Development: Claude Code (Anthropic) for code, reviews, documentation and the synthetic training texts (see [technical_report.md](technical_report.md), [src/training/DATENSATZ.md](src/training/DATENSATZ.md)); Claude in Chrome and Computer Use to record the demo video ([docs/demo-drehbuch.md](docs/demo-drehbuch.md)); Meshy for the 3D bot model.
- Runtime: only Apertus v1.5 and open-weights models (Whisper, Piper, OmniVoice); no proprietary AI service. ElevenLabs was not used.

## License

All Hack Apertus projects are open-sourced. Please check our Terms & Conditions for specific licensing details (6. What you build is open source): https://hackapertus.ch/terms-and-conditions

## Support

### FAQ
💡 https://hackapertus.ch/faq

### Contact

💬 In case you have questions, join the conversation on Discord. Alternatively, send an email to “hello@hackapertus.ch”.
