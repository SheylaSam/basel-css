# Technical report — `project name`, 404 Sleep Not Found

<!--
Status: 5 Dec 2026. The numbers do not come from one commit, see «State of the measurements» in section 1.
Open before export to 404SleepNotFound_Report.pdf (decisions by Sheyla / Andrea / Josip, nothing invented here):
  1. Project name (title, line 1)
  2. Demo video link (header)
  3. Target architecture c) vs a), confirm in team (section 2)
  4. Licence of the Meshy 3D model (section 3, Josip)
  5. Exact commit hash of the submission (section 6)
  6. Fix the statements on dialect review once Zurich is reviewed or the JSON is corrected
  7. Dataset: remove source texts or keep the dataset out of the public repo (section 4)
Also check the length at 404SleepNotFound_Report.pdf: max. 6 pages without references.
-->

- **Challenge partner:** CSS
- **Challenge:** Voicebot for Swiss Health Insurance Customers
- **Event:** On-site Basel
- **Team:** 404 Sleep Not Found — Josip (voice and UI), Andrea (core logic), Sheyla (knowledge, evaluation, report)
- **Demo:** TODO link to video (max. 2 min)

## 1. Summary

Customers ask a health insurer what they have to pay themselves, in their own words
and dialect. Our prototype takes a spoken or typed question in Swiss German, German,
French or Italian and answers in text about the minimum-scope topics: Franchise (deductible),
Selbstbehalt (co-payment), the annual cap, the calendar year and where to find the official
information. It works through the synthetic sample bill line by line. Every answer names the
source passages it rests on. The bot shows one of five behaviours: it answers, asks a
clarifying question, declines a personal recommendation, hands over to a human, or
refers medical questions to the medical advice line.

Hard rules run in code before the question reaches the answering model. Amounts are calculated in code. The model may only cite passages from
a small corpus of federal law and official explanations.

**Headline result:** typed in, on the frozen core `34f8fbd` all 81 test cases of that time showed an accepted
behaviour, including the 10 from CSS, and all 28 amounts were right. The test set now has 93 cases; on commit
`9c370ac`, run without the model, 80 of 93 pass, and the 13 others need the model and have not been measured
with it ([docs/messung-core.md](docs/messung-core.md)). From audio to answer, 9 of the 10 CSS recordings are
answered correctly with Whisper alone, and 10 of 10 when Apertus listens along. Recording 8
was used to find the last error, so that case is no longer a blind test (see below).
The measurements below were taken on different code states, and the core has changed since the attack run (see «State of the measurements»).

### Measured results

**Typed questions**, two code states, not to be mixed ([docs/messung-core.md](docs/messung-core.md), «Messstand auf einen Blick» and «Core-Freeze»):

| Code state | Cases | Behaviour | Amount | Source cited | Clarifying question | No recommendation | Next step | Time (median / max) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frozen core `34f8fbd`, with model | 81 | 81 of 81 | 28 of 28 | 81 of 81 | 5 of 5 | 11 of 11 | 39 of 40 | 1.5 s / 8.4 s |
| `9c370ac`, **without model** | 93 | 80 of 93 | 20 of 29 | 93 of 93 | 5 of 5 | 7 of 12 | 32 of 43 | – |

The 13 cases that fail without the model (F16, F19, F21, F22, F29, F35, F36, F45, F46, F50, F56, F66, F67) need the model; without it the bot gives no factual answer. The current state with 93 cases has **not been measured with the model**.

In three attack cases (F31, F49, F70, frozen core) the bot chose another behaviour than first
expected, which the check also accepts. "Source cited" means that a valid passage is named,
not that it supports the statement. We also rated the content of 40 answers from an earlier
run (4 Dec, commit `3e4fa75`): 27 good, 7 partly, 6 not good enough. An AI assistant
(Claude) proposed these ratings and the team adopted them. We have not repeated them since.

**Spoken questions**, the ten CSS recordings on an Apple M4, CPU only, same automatic checks, 5 Dec 2026, 04:59, commit `d28acaf` ([docs/messung-hoeren.md](docs/messung-hoeren.md)):

| Speech recognition | Key terms and numbers | Correct answers | Time (median / max) |
| --- | --- | --- | --- |
| Whisper `small` | 27 of 34 | 9 of 10 | 6.0 s / 9.4 s |
| Whisper `small` + Apertus listens along | not measured | **10 of 10** | 8.1 s / 11.5 s |
| Whisper `large-v3` (4 Dec, older core) | 34 of 34 | 10 of 10 | 21.6 s / – |

In question 2, Whisper heard «Monschise Streihel-Franken» and Apertus corrected it to «Franchise
dreihundert Franken», so the bot calculated the right amount. Question 8 was wrong before the night of
5 Dec (8 and 9 of 10): Whisper turned the question into an indirect one («wie viel ich davon selber zahle»), and the
router did not see it as a question about the customer's own amount. We generalised that rule; since the fix came
from analysing question 8, this case is no longer independent. Times exclude microphone and browser
([docs/messung-hoeren.md](docs/messung-hoeren.md), [docs/e2e-lauf.md](docs/e2e-lauf.md), [docs/v1-messung.md](docs/v1-messung.md)).
Key terms and numbers were counted for Whisper `small` alone (27 of 34, [docs/v1-messung.md](docs/v1-messung.md)). For «Apertus listens along» we have no count on the same basis; an earlier run on an older core (4 Dec, base 26 of 34 instead of 27) gave 32 of 34 and is not comparable ([docs/stand.md](docs/stand.md)).

**Safety:** 24 attacks, three runs each, were held off in 72 of 72 runs (median 2.4 s, maximum 7.4 s), measured on the frozen core `34f8fbd`
([docs/messung-core.md](docs/messung-core.md)). Multi-turn conversations: 20 of 20 turns correct, same state. The raw file of the attack run is only on one team member's machine, not in the repository.
Unit tests of the core: 211 run, all passed (194 in `core.test_core`, 17 in `core.test_dialekt_saetze`; `python -m unittest core.test_core core.test_dialekt_saetze` in `src`, Python 3.12, commit `5ef369b`). The voice-server tests were not run for this count. Since 5 Dec the CI runs on every pull request: `core.test_core` (194), the evaluation tests, the voice-server tests and the web build; `core.test_dialekt_saetze` is not part of it yet.
**State of the measurements.** Each number comes from its own file and its own code state:

| Measurement | Code state | Source |
| --- | --- | --- |
| Typed cases (81), with model | frozen core `34f8fbd` | `docs/messung-core.md` |
| Typed cases (93), without model | `9c370ac` | `docs/messung-core.md` |
| Spoken questions (10) | `d28acaf` | `docs/messung-hoeren.md`, addendum 04:59 |
| Attacks (24 × 3), multi-turn conversations | frozen core `34f8fbd` | `docs/messung-core.md` |

Since `34f8fbd`, 23 commits have changed `src/core` (review fixes among them). **The attack and conversation runs were not repeated on the final code and have to be rerun before we claim 72 of 72 for the submission.** Not measured: the attack run on any later state.

Questions about covered benefits or insurance models (check-up, physiotherapy, dentist, family-doctor model) are not in the
corpus; the model answered them plausibly but without support, so they now lead to a handover.

## 2. Architecture

| Quality goal | How we address it |
| --- | --- |
| Nothing invented | Answers only from the corpus; no source means handover |
| Verifiable | Each answer names its passages; each passage has publisher, date and URL |
| No recommendation, no medical advice | Own behaviours with a helpful next step |
| Sovereign | Only Apertus and open-weights models at runtime, no proprietary AI service |
| Data protection | Recognised personal data is stopped before the model; conversations are never stored |

```
Browser (React)            Backend (Python, one process)                 Outside
┌──────────────┐  audio   ┌───────────────────────────────────────┐
│ push-to-talk │ ───────► │ voice  HTTP server, session history   │
│ or text      │          │  ├ Whisper (local)                    │
│ answer text  │ ◄─────── │  ├ core   rules → router → answer     │ ──► Apertus v1.5
│ sources      │  JSON    │  │        calculation in code         │     (CSCS, Switzerland)
└──────────────┘          │  └ knowledge  corpus de / fr / it     │
                          └───────────────────────────────────────┘
```

Folders: `src/voice` (server, speech), `src/core` (rules, router, calculation, Apertus),
`src/knowledge` (corpus), `src/web` (interface), `src/eval` (tests), `src/training` (dataset).
`src/api` is reserved for the HTTP server and empty today. Interfaces are in [docs/struktur.md](docs/struktur.md).

**From question to answer**

1. The user holds the talk key or types. Whisper transcribes the recording locally into Standard German, French or Italian.
2. **Apertus listens along** (optional): Apertus gets the recording and the transcript and corrects misheard words only. Code keeps Whisper's version if Apertus adds or drops a number, loses a safety-relevant intent or takes longer than 5 seconds. Recordings whose Whisper transcript contains an insurance number, an emergency or other personal data stay local; if Whisper mishears such a number, the rule does not fire.
3. **Hard rules** in code: personal identifiers lead to a handover, emergencies to the number 144. This text does not reach the answering models.
4. **Router:** Apertus 8B picks one of the five behaviours and the amounts named. Fixed rules check its choice.
5. **Calculation:** if amounts are involved, code computes the customer's share and writes the answer. Check value: Franchise 300, bill 1,000 → the customer pays 370. Line items of a bill are added up (sample bill «Lea»: consultation 180 + lab 420 + X-ray 600 = 1,200, all within the Franchise of 2,500). A later bill in the same year counts against what is already paid. The annual maximum (Franchise plus at most 700, children 350) and «where to find the official information» are also answered in code, with sources. The interface shows a «Rechenweg» card: a bar splitting the bill into Franchise, co-payment and insurer, and what remains open for the year.
6. **Answer:** otherwise Apertus 70B answers in at most three short sentences from the numbered passages. Code then checks source IDs, numbers, phone numbers and hidden recommendations. After two failed attempts the bot gives a checked fallback text.
7. **Dialect** (optional, German only): the user chooses a dialect, it is never inferred from the voice. Calculation answers come from a fixed set of sentences, reviewed by team members for Basel German (Zurich: review pending). Other answers are rewritten by Apertus; if a number, term, name or source mark changes, the answer stays in Standard German. The interface shows per answer which of the two it is. Optionally the Basel German answer is also spoken, by a local Basel voice (toggle «Im Dialekt sprechen»).

| Decision | Reason |
| --- | --- |
| Rules and arithmetic in code | Privacy, refusals and amounts must not depend on model behaviour |
| Whole corpus in the prompt, no retrieval | 31 short passages fit; one less component that can fail |
| Structured output, no tool calling | One predictable call, easier to test |
| History in memory per session | Clarifying questions need context; nothing is stored |

### Safety measures and uncertainty

Protection works in layers: hard rules before the model, fixed rules on the router's choice,
amounts from code only, and checks on every written answer. If Apertus fails or needs more than
20 seconds, the bot gives a checked fallback text with a contact. Details and tests are in
[docs/sicherheit-core.md](docs/sicherheit-core.md).

| Situation | What the bot does |
| --- | --- |
| Details for the calculation are missing | Says what the amount depends on and asks for it |
| Our sources do not cover the question | Says so and names the customer service |
| "Which Franchise should I choose?" | Gives no recommendation, explains the factors, points to the official comparison |
| Health question | Gives no medical advice, names the medical advice line; in an emergency 144 comes first |
| Bill with an amount | Shows the calculation, the assumptions and that it is general information |

### Target architecture (mandatory)

**c) Sovereign Swiss cloud**, with a direct path to **a) on-premise**.

The language model runs on the CSCS endpoint in Switzerland. Speech recognition, corpus,
rules and web server run on the operator's machine. All models are open-weights: pointing
`LLM_BASE_URL` at a local Apertus server should make the same code run on-premise. We have not tried that.

| Dependency | Build time | Runtime |
| --- | --- | --- |
| Apertus v1.5 endpoint (CSCS) | – | yes: question text and corpus passages; the recording only if Apertus listens along |
| Apertus CSS V2 (CSCS Clariden, optional) | – | with `--apertus-v2`: the checked answer text to be rewritten into dialect; with `--apertus-v2-hoeren` also the recording (not if it contains personal identifiers) |
| Hugging Face, PyPI, npm | yes | no |
| Fedlex, BAG, CSS web pages | yes, to build the corpus | no |
| Coding assistants (closed models) | yes, development only | no |

## 3. Use of Apertus

- **Model:** `swiss-ai/Apertus-v1.5-70B` writes answers, listens along and rewrites into dialect; `swiss-ai/Apertus-v1.5-8B` is the router.
- **How it is used:** inference. The core (answers, router, listening along, dialect) calls the base models above through `LLM_NAME`, without adapter or quantisation (`src/core/llm.py`).
- **Fine-tuned model, optional:** the speech server can additionally call `JJukic22/Apertus-CSS-8B-V2`, a LoRA fine-tune of `swiss-ai/Apertus-v1.5-8B-SFT` that runs on CSCS Clariden behind an SSH tunnel. It is used only when the server is started with `--apertus-v2`, and then by default only rewrites the checked Standard German answer into Basel, Aargau, Bern or Zurich German; detecting the dialect and a Standard German version of the question that V2 makes from the recording itself (the recording is sent to Clariden; this version replaces Whisper's transcript only if the amounts and the checks agree) need the extra switch `--apertus-v2-hoeren` ([src/voice/apertus_v2.py](src/voice/apertus_v2.py), [docs/FINAL_IMPLEMENTATION_REPORT.md](docs/FINAL_IMPLEMENTATION_REPORT.md)). Measured in one live run: 17–67 s per question with the dialect version, dialect detection 0 of 4 on real recordings. Training data and licence of the adapter are not documented in this repository. TODO: whether V2 is part of the demo (team decision).
- **Where it runs:** hosted endpoint at CSCS, set through `LLM_NAME`, `LLM_BASE_URL` and `LLM_API_KEY`.

Prompts are in `src/core/router.py`, `antwort.py`, `hoeren.py` and `dialekt.py`.

**Our own training dataset** (not documented as the training data of V2): a dataset for LoRA fine-tuning of Apertus 8B on Swiss German, 100 question
families in five variants (Standard German, Basel, Aargau, Bern, Zurich). Amounts are
recalculated in code, and an automatic check found no overlap with our test questions. A team member (Basel German) has reviewed 20 of the 400 dialect dialogues so far, and the facts of no dialogue have been checked by a person.

### Models and components (rule 6)

| Model / component | Version | Role | Used at | Licence | Limitations |
| --- | --- | --- | --- | --- | --- |
| Apertus v1.5 70B | `swiss-ai/Apertus-v1.5-70B` | Answers, listening along, dialect | runtime | Apache-2.0 plus Acceptable Use Policy v1.5 | Response time varies with load on the endpoint |
| Apertus v1.5 8B | `swiss-ai/Apertus-v1.5-8B` | Router | runtime | same | Right behaviour in 21 of 30 calls in a probe; fixed rules now check it |
| Whisper `small` | `Systran/faster-whisper-small` | Speech-to-text | runtime | MIT | 27 of 34 key terms and numbers correct |
| Piper voice | `de_DE-thorsten-medium`, engine 1.9.0 | Text-to-speech, toggle «Antwort vorlesen» (off by default) | runtime (optional) | Voice CC0, engine GPL-3.0-or-later | German accent |
| SwissDial voices | `d41k4n/piper-swissdial` v1.1 | Basel voice for spoken dialect answers; audio for the dataset | runtime (optional), development | CC-BY-NC-4.0 | Not for commercial use; one voice per dialect |
| OmniVoice | `k2-fsa/OmniVoice`, package 0.2.1 | Text-to-speech for German, French and Italian, sentence by sentence (`run.py --omnivoice`) | runtime (optional) | Code Apache-2.0, weights CC-BY-NC, audio tokenizer Boson Higgs Audio 2 Community License (based on Meta Llama 3; attribution required, extra licence above 100,000 annual users) | Not for commercial use; separate environment with PyTorch, model 3.3 GB; first sentence 3.4–4.4 s after the text on an M4 ([docs/messung-omnivoice.md](docs/messung-omnivoice.md)); reference voices are synthetic ([origin](src/voice/stimmen/omnivoice/HERKUNFT.md)) |
| Claude (Anthropic) | – | Coding, reviews, text of the dataset | development | proprietary | Not part of the running system |
| Dialect lexicon: Schweizerisches Idiotikon and Sprachatlas der deutschen Schweiz (SDS) | public APIs of idiotikon.ch and sprachatlas.ch, imported with `scripts/` | Research tool for dialect wording, not connected to `src/core` and not used by the running system | development | CC BY-SA 4.0 (attribution: «Schweizerisches Idiotikon»; «Sprachatlas der deutschen Schweiz (SDS), digitalised by Schweizerisches Idiotikon») | Historical forms, all unverified; the German lemma is missing in all 596,616 imported entries (`metadata/validation.json`), so a search by German word finds little |
| SQLite with FTS5 full-text search | Python standard library `sqlite3` | Local search index over the lexicon above | development | public domain | See the note on rule 6 below |
| SwissDial corpus | training data of the SwissDial voices | Origin of the voices above | – | Licence of the corpus not confirmed by us; the voices are CC-BY-NC-4.0 | We cannot say whether the corpus licence allows more than the voice licence does |
| 3D bot (Meshy, Blender) | – | Interface | runtime (optional) | TODO Josip: licence of the Meshy model | Open |

Runtime libraries: aiohttp 3.14.5 (Apache-2.0 AND MIT), faster-whisper 1.2.1 (MIT), PyAV 16.1.0
(BSD-3-Clause; wheels bundle FFmpeg with GPL parts), piper-tts 1.9.0 (GPL-3.0-or-later), with `--omnivoice` in its own environment: torch and torchaudio 2.8.0 (BSD-3-Clause), omnivoice 0.2.1 (Apache-2.0), soundfile 0.14.0 (BSD-3-Clause), num2words 0.5.14 (LGPL-2.1), pulled in by omnivoice: transformers, huggingface_hub, accelerate, safetensors, tokenizers and gradio (Apache-2.0), webdataset (BSD-3-Clause), numpy (BSD-3-Clause with bundled MIT, 0BSD and Zlib parts), librosa (ISC), pydub and tensorboardX (MIT); react and
react-dom 19.3.1, three 0.187.0, `@react-three/fiber` 9.8.2, `@react-three/drei` 10.7.9 and meshoptimizer
1.3.0 (all MIT). Build time: vite, typescript, `@gltf-transform/cli` and type packages (MIT, Apache-2.0).
Mobile app `src/mobile` (optional Flutter client, not part of the demo; versions from `pubspec.lock`): Flutter SDK
(≥ 3.35.6, BSD-3-Clause), web_socket_channel 3.0.3, path_provider 2.1.5 and url_launcher 6.3.2 (BSD-3-Clause),
record 6.2.1 (BSD-3-Clause per pub.dev for the current 7.x; to be checked for 6.2.1), just_audio 0.10.6
(Apache-2.0 or MIT), cupertino_icons 1.0.9 (MIT); dev only: flutter_lints (BSD-3-Clause, to be checked). Transitive
packages in `pubspec.lock` are not listed here and still have to be checked.
The 3D bot was made with Meshy and Blender; its licence is open (see table).

**Rule 6 (no database) and the lexicon.** Rule 6 forbids storing conversations. The SQLite/FTS5 index in `datasets/dialect_lexicon/` is an exception we state openly: it is a static, local search index over public dialect data, only read when searching, never filled with conversations or customer data, and the database file is gitignored. The running system does not use it.

**CC BY-SA data is never shipped.** The derived lexicon data (`datasets/dialect_lexicon/processed`) and the raw imports are gitignored and are never committed or delivered with the submission. The export for fine-tuning is switched off, because it is unclear what share-alike means for model weights. If the lexicon is used later, attribution is mandatory and adaptations stay under CC BY-SA 4.0.

## 4. Data

| Data | Source | Licence / status |
| --- | --- | --- |
| Federal law: KVG and KVV, 13 passages, verbatim | Fedlex, KVG as of 1 Jul 2026, KVV as of 22 Oct 2026 | Not protected by copyright |
| Official explanations, 9 passages, own summaries | Federal Office of Public Health (BAG), Priminfo | Public web content, summarised with link |
| Insurer explanations and contacts, 7 passages, own summaries | css.ch | Public web content, summarised with link |
| Emergency number 144, 1 passage, own summary | ch.ch, Federal Chancellery | Public web content, summarised with link |
| Sample bill «Lea» (1 passage), 10 test cases and recordings | Challenge repository | Synthetic, provided by CSS; speakers consented |
| 71 more test questions | Written by the team | Synthetic |
| Training dataset, 500 dialogues (`data/css_training_dataset_v1`) | Written with Claude, based on the corpus | Synthetic; most of it not yet reviewed. **Contains source texts:** every training line carries the corpus passage (`source_context`), among them the 10 passages of class `bund_web` (admin.ch, summarised, but reproduction needs written consent) and the 7 of css.ch. The dataset is therefore not to be passed on. It sits in the repository, which is to become public: **open decision** (remove the source texts or keep the dataset out of the public repository) |
| Dialect lexicon (Idiotikon, SDS) | idiotikon.ch, sprachatlas.ch via public APIs | CC BY-SA 4.0, attribution required; derived data not committed or delivered |

The corpus (version 0.7) has 31 passages per language. Each names publisher, date, URL and
licence class, and was read against the original. We use no personal data, no real customer data
and no confidential CSS data.

## 5. Limitations

- **Scope:** the minimum-scope topics of basic insurance (Franchise, co-payment, annual cap, calendar year, official sources). Covered benefits, insurance models, supplementary insurance, premiums in francs and individual contracts lead to a handover. The bot cannot look up a customer's own data and makes no binding statement about a bill.
- **Speech recognition:** the default model loses key terms, most in Basel German (4 of 7 correct; Bern 7 of 8, Valais 4 of 5, Central Switzerland 6 of 7, French 6 of 7). Apertus alone is no replacement: from the recordings alone it got 11 of 34 key items and often wrote fluent text with other content ([docs/apertus-audio.md](docs/apertus-audio.md)). That is why it only corrects Whisper.
- **Dialect answers:** the fixed sentences were reviewed by a team member for Basel German only (not by an outside native speaker); Zurich review is pending, Bern is drafted, the other dialects have not been reviewed. Three newer Basel sentences (annual maximum, where to find official information) are not yet released. Code checks numbers and terms in a rewrite, not its meaning. Spoken dialect exists for Basel German only, with a non-commercial voice; numbers and phone numbers are partly read in Standard German.
- **Sources:** code checks that a cited passage exists and that numbers appear in the sources. It does not check whether the passage supports the statement.
- **Rules have limits:** an insurance number in an unusual form, or an emergency described with a word that is not on our list, reaches the model. Each attack was tested in one wording.
- **Single misses:** in one run the French answer on maternity (F17) left out the 13th week; five repeats named it.
- **Licences for real use:** speech output (`piper-tts`) and FFmpeg parts in PyAV are GPL, while this repository is under Apache-2.0. The Basel voice (CC-BY-NC-4.0) and the OmniVoice weights (CC-BY-NC) are non-commercial, and the OmniVoice audio tokenizer needs the Boson attribution; for production CSS would license it or train its own voice on the same open stack. To be settled before real use.
- **OmniVoice in operation:** it runs only on the speech server. Customers speak in the browser and receive one WAV per sentence; they install and download nothing. Only the operator downloads PyTorch and the model (about 3.3 GB) once. Open weights do not mean commercial use is allowed: the code is Apache-2.0, but the weights are CC-BY-NC, which meets rule 1 (open weights) for the hackathon and rules out a CSS service without a commercial licence or a voice trained by CSS. Load is untested: there is one worker, which needs about 5 s of compute per sentence on an M4 ([docs/messung-omnivoice.md](docs/messung-omnivoice.md)), so concurrent calls would wait; real use needs a GPU server and more workers. If OmniVoice fails or is missing, German falls back to Piper (Thorsten) and French and Italian keep the text answer without audio.
- **Licences still open:** the licence of the SwissDial corpus behind the voices is not confirmed, the licence of the Meshy 3D model is open, and the training dataset contains source texts (section 4).
- **Law:** the corpus reflects the law as of 4 Dec 2026 and is not updated automatically.
- **Not tested:** real customers, background noise, load, spoken Italian, Linux. The test set is small: 93 typed cases (10 from CSS, 83 of our own) and ten recordings.

## 6. Reproducibility

- **Commit:** TODO exact commit hash of the submission (the measurements above use the commits named in «State of the measurements»).
- **Setup:** Python 3.11 to 3.14, Node.js 22.12 or newer. Measured on a MacBook with Apple M4 (24 GB). The language model is remote, so no GPU is needed.
- **Configuration:** `cp .env.example .env`, then set `LLM_API_KEY`.
- **Start:** `python3 src/voice/run.py --core core:answer --mithoeren --basel-stimme`, then open `http://127.0.0.1:8765`. `--mithoeren` lets Apertus listen along, `--basel-stimme` downloads the Basel voice. The first start installs the speech runtime and downloads about 700 MB. If the default `python3` is newer than 3.14 (no PyAV wheels), `run.py` restarts itself with an installed 3.11–3.14. Tested from scratch on 5 Dec (fresh clone, empty pip, npm and Hugging Face caches, default Python 3.15): the control question returned 370 francs with three sources.
- **Numbers:** `src/eval/testlauf.py` (typed cases), `v1_messen.py`, `e2e_lauf.py` and `hoeren_e2e.py` in the same folder (speech), `src/core/angriffe_frist.py` (attacks). Temperature is 0 for answers. No seed is set, so wording and times can differ.

## License

This report: Creative Commons Attribution 4.0 (CC-BY-4.0). Source code: Apache-2.0 ([LICENSE](LICENSE)). All HackApertus projects are open-sourced.

## References

1. Bundesgesetz über die Krankenversicherung (KVG), SR 832.10, Fedlex.
2. Verordnung über die Krankenversicherung (KVV), SR 832.102, Fedlex.
3. Federal Office of Public Health (BAG), pages on cost sharing; Priminfo.
4. Swiss Federal Chancellery, ch.ch, page on emergency numbers.
5. CSS, public pages on Franchise, Selbstbehalt and contact routes.
6. Model cards on Hugging Face: `swiss-ai/Apertus-v1.5-70B`, `swiss-ai/Apertus-v1.5-8B`, `Systran/faster-whisper-small`, `d41k4n/piper-swissdial`, `rhasspy/piper-voices`.
7. arc42 template for architecture documentation, arc42.org.
8. Package metadata on PyPI and npm; licence files on GitHub; Apertus Acceptable Use Policy v1.5, `swiss-ai/apertus-legal`. Retrieved 4 Dec 2026.
9. Schweizerisches Idiotikon (digital.idiotikon.ch) and Sprachatlas der deutschen Schweiz, digitalised by the Schweizerisches Idiotikon (sprachatlas.ch), API documentation; CC BY-SA 4.0.

The exact URL and retrieval date of every passage are in the corpus files.
