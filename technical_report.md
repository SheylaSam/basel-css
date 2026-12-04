# Technical report — `project name`, 404 Sleep Not Found

<!--
Working draft, 4 Dec 2026. Lines marked TODO are still open; search for "TODO".
Status words used in this draft: "built" = on main today, "planned" = decided, not built yet.
Before export to 404SleepNotFound_Report.pdf: remove every TODO and every "planned",
and check the length (max. 6 pages without references).
-->

- **Challenge partner:** CSS
- **Challenge:** Voicebot for Swiss Health Insurance Customers
- **Event:** On-site Basel
- **Team:** 404 Sleep Not Found — Josip (voice and UI), Andrea (core logic), Sheyla (knowledge, evaluation, report)
- **Demo:** TODO link to video (max. 2 min)

## 1. Summary

Customers ask a health insurer what they have to pay themselves, and they ask it
in their own words and dialect. Our prototype takes a spoken question in Swiss
German, French or Italian, transcribes it locally, and answers in text about
four topics: Franchise (deductible), Selbstbehalt (co-payment), the annual cap,
and the calendar year. Every answer names the numbered source passages it rests
on. The bot shows one of five behaviours: it answers, asks a clarifying
question, declines a personal recommendation, hands over to a human, or refers
medical questions to the medical advice line. If no reliable source covers the
question, it hands over and does not answer.

Three design choices carry the result. Hard rules run in code before the model
sees anything (for example, insurance numbers are intercepted unless they stand directly before
a full stop or comma; section 5).
Arithmetic is done in code, not by the model. The model may only cite passages
from a small, curated corpus of federal law and official explanations.

**Headline result:** typed in, all 10 CSS test cases pass every automatic check,
and 80 of 81 cases including our own. From audio to answer, 7 of 10 pass with the
default speech model (median 6.0 s) and 10 of 10 with a larger one (21.6 s).

### Measured results

Text input, 81 cases, one run on `main`, 4 Dec 2026, 19:14 (commit `e4fb3b6`; `docs/testlauf.md`):

| Behaviour | Amount | V3 source | V4 clarifying question | V5 no recommendation | V6 next step |
| --- | --- | --- | --- | --- | --- |
| 80 of 81 | 28 of 28 | 81 of 81 | 4 of 5 | 11 of 11 | 40 of 40 |

V3 checks that a cited passage exists, not that it supports the statement. V2
(relevance) is rated against five questions ([docs/v2-vorschlag.md](docs/v2-vorschlag.md)); an AI assistant (Claude) proposed the ratings and the team adopted them. The ratings are from the earlier run of 16:35 (commit `3e4fa75`, 40 cases): 27 answers meet them, 7 partly, 6 do not; of the ten CSS cases, 5 meet them and 5 partly. In the new run 18 of these 40 answers have changed (TODO: rate them again). `answer()` alone took 2.2 s (median)
and at most 14.7 s.

Speech input, the ten CSS recordings on an Apple-silicon Mac, CPU only
(`docs/v1-messung.md`, `docs/e2e-lauf.md`). Key items are the insurance terms and
numbers the answer depends on:

| Whisper model | V1 key items correct | Recordings without key error | Recognition per question | Audio to answer: correct | Median time |
| --- | --- | --- | --- | --- | --- |
| `small` (default) | 27 of 34 | 4 of 10 | 3 s | 7 of 10 | 6.0 s |
| `large-v3` | 34 of 34 | 10 of 10 | 20 s | 10 of 10 | 21.6 s |
| `large-v3-turbo` | 33 of 34 | 9 of 10 | 11 s | not measured | not measured |

The end-to-end run (commit `8b766ae`) excludes microphone, browser and speech
output, and predates the latest changes to `src/core`. Question 5 passes the
automatic check, but its answer contradicts itself. Counting it as wrong gives 6 and 9 of 10.

## 2. Architecture

### 2.1 Goals and constraints (arc42 §1–2)

| Quality goal | How we address it |
| --- | --- |
| Nothing invented | Answers only from the corpus; no source means handover |
| Verifiable | Each answer lists passage IDs; each passage has publisher, date and URL |
| No personal recommendation, no medical advice | Dedicated behaviours with a helpful next step |
| Sovereign deployment | Apertus plus open-weights models only at runtime; no proprietary AI API |
| Data protection | Recognised identifiers are stopped before the model (gaps in section 5); no conversation storage |

Constraints from the challenge: Apertus v1.5 as language model; at runtime only
Apertus and open-weights models for supporting tasks; synthetic or public data
only; configuration through `LLM_NAME`, `LLM_BASE_URL`, `LLM_API_KEY`.

### 2.2 Context and building blocks (arc42 §3, §5)

```
Browser (React)            Backend (Python, one process)                 Outside
┌──────────────┐  audio   ┌───────────────────────────────────────┐
│ push-to-talk │ ───────► │ api     HTTP server, session history  │
│ answer text  │ ◄─────── │  ├ voice  transcribe (Whisper, local) │
│ sources      │  JSON    │  ├ core   rules → router → answer     │ ──► Apertus v1.5
└──────────────┘          │  │        calculation in code         │     (CSCS endpoint)
                          │  └ knowledge  corpus de / fr / it     │
                          └───────────────────────────────────────┘
```

| Block | Folder | Responsibility | Status |
| --- | --- | --- | --- |
| Contracts | `src/contracts.py` | Types for `transcribe`, `answer`, `lade_quellen`; the five behaviours | built |
| Knowledge | `src/knowledge` | Corpus in three languages, loader, corpus check | built |
| Core | `src/core` | Hard rules, router, calculation, Apertus call | built |
| Voice | `src/voice` | Speech-to-text, optional text-to-speech; `server.py` is the current HTTP server (serves the UI, keeps history in memory) | built |
| API | `src/api` | Intended place for the HTTP server; empty today | planned |
| Web | `src/web` | React UI with push-to-talk and source display | built |
| Evaluation | `src/eval` | Test cases and test run against `answer` | built |

The binding folder layout and interfaces are in [docs/struktur.md](docs/struktur.md).

### 2.3 Runtime view (arc42 §6)

1. The user holds the talk key; the browser records audio and sends it to the backend.
2. `transcribe(audio) -> {text, sprache}` returns Standard German (also for dialect), French or Italian.
3. **Hard rules** run on the text. Recognised personal identifiers, such as an insurance number in digits, lead directly to a handover; the text does not reach the model.
4. **Router:** one Apertus call with structured output chooses one of the five behaviours, the topics, and the amounts the user named. No tool calling.
5. **Calculation:** if amounts are involved, code computes the customer's share and builds the answer; no second model call. Check value: Franchise 300, bill 1,000 → customer pays 370.
6. **Answer:** otherwise Apertus writes the answer in the language of the question, from all numbered passages of the corpus. An `antwort` without at least one valid passage ID is rejected and becomes a handover.
7. The UI shows the text, the behaviour and the sources. Optional: the answer is read aloud in Standard German; the UI does not request this today. Also optional: the user chooses one of eight Swiss German dialects in the field «Dialekt der Antwort» (default: Standard German); the dialect is chosen, never inferred from the voice. For German answers only, `src/core/dialekt.py` then has Apertus rewrite the checked answer, with a few typical forms per dialect in the prompt, and keeps the rewrite only if all numbers, five key terms and the source marks survived and the length stays between 0.5 and 1.8 times the original; otherwise the answer stays in Standard German. The fixed handover answer also gets a dialect version, the emergency answer does not. The UI shows the dialect version with a switch to Standard German; history and speech output stay in Standard German.

### 2.4 Decisions (arc42 §9)

| Decision | Reason |
| --- | --- |
| Rules in code before the model | Privacy and refusal cases must not depend on model behaviour |
| Arithmetic in code | Language models miscalculate; the amounts must be right |
| Whole corpus in the prompt, no retrieval | 31 short passages fit; one less component that can fail. Embeddings only if the corpus grows |
| Structured output, no tool calling | One predictable call; easier to test |
| History in memory per session | Clarifying questions need context; nothing is persisted |
| Push-to-talk, not open microphone | Clear turn boundaries, no voice-activity detection needed |

### Target architecture (mandatory)

**c) Sovereign Swiss cloud**, with a direct path to **a) on-premise**. TODO confirm in team.

- The language model runs on the CSCS inference endpoint in Switzerland
  (`https://api.inference.cscs.ch/v1`, OpenAI-compatible).
- Speech-to-text, the corpus, the rules and the web server run locally in one
  process on the operator's machine.
- All models are open-weights and can be self-hosted. Pointing `LLM_BASE_URL`
  at a local Apertus server makes the same code run on-premise; no code change.

| Dependency | Build time | Runtime |
| --- | --- | --- |
| Apertus v1.5 endpoint (CSCS) | – | yes; receives the question text and corpus passages; audio only in the optional hearing step |
| Hugging Face (model download) | yes, once | no |
| Package registries (PyPI, npm) | yes | no |
| Fedlex, BAG, CSS web pages | yes, to build the corpus | no; the bot shows the URLs but does not fetch them |
| Coding assistants (closed models) | yes, development only | no |

## 3. Use of Apertus

- **Model:** `swiss-ai/Apertus-v1.5-70B` writes the answers; `swiss-ai/Apertus-v1.5-8B` is the router, derived from `LLM_NAME`, with the 70B model as fallback.
- **How it is used:** inference. Two roles: router (structured output) and answer writer. Optional third role: rewriting the finished answer into a Swiss German dialect the user has chosen (section 2.3). Apertus 1.5 also accepts audio; we measured it as speech recognition and do not use it for that (section 5).
- **Where it runs:** hosted endpoint at CSCS, set through `LLM_BASE_URL`; model name through `LLM_NAME`.

No fine-tuning, no adapters, no quantisation on our side. Prompts live in
`src/core/router.py`, `src/core/antwort.py` and `src/core/dialekt.py`.

### Models and components (rule 6)

| Model / component | Version | Role | Used at | Licence | Limitations |
| --- | --- | --- | --- | --- | --- |
| Apertus v1.5 70B | `swiss-ai/Apertus-v1.5-70B` | Answer, dialect rewrite, router fallback | runtime | Apache-2.0, plus Acceptable Use Policy v1.5 | Response time varies: single calls took 5.0 s (median) and up to 21.9 s in a separate probe |
| Apertus v1.5 8B | `swiss-ai/Apertus-v1.5-8B` | Router | runtime | Apache-2.0, plus Acceptable Use Policy v1.5 | Right behaviour in 21 of 30 calls in the probe, before the fixed follow-up rules that now check its choice |
| Whisper small | `Systran/faster-whisper-small` | Speech-to-text, German, French and Italian | runtime | MIT | Errors on technical terms and numbers in Swiss recordings: 27 of 34 key items correct |
| Whisper Swiss German | `gcoli/whisper-large-v3-swiss-german-mit` | Speech-to-text, dialect → Standard German | planned | MIT | Not connected; 32 of 34 key items, and only with the language preset |
| faster-whisper | 1.2.1 | Inference engine for Whisper | runtime | MIT | Runs on CPU (int8) |
| Piper voice `de_DE-thorsten` | `de_DE-thorsten-medium`, engine `piper-tts` 1.9.0 | Text-to-speech, Standard German | runtime (optional) | Voice CC0 (`medium` only; `low` and `high` build on non-commercial base voices); engine `OHF-Voice/piper1-gpl` GPL-3.0-or-later | German accent, not Swiss |
| `d41k4n/piper-swissdial` | v1.0.1 | Text-to-speech, dialect; considered, not connected | not used; no code loads it | CC-BY-NC-4.0 | Non-commercial licence; expects dialect text; quality unverified |
| Claude (Anthropic) | – | Coding assistant, pull-request review | development only | proprietary | Not part of the running system |

Direct runtime dependencies of `src/voice` (Python) and `src/web` (JavaScript):

| Library | Version | Role | Licence |
| --- | --- | --- | --- |
| aiohttp | 3.14.5 | HTTP and WebSocket server | Apache-2.0 AND MIT |
| faster-whisper | 1.2.1 | Speech-to-text engine | MIT |
| av (PyAV) | 16.1.0 | Audio decoding in memory | BSD-3-Clause; wheels bundle FFmpeg with x264 and x265 (GPL) |
| piper-tts | 1.9.0 | Text-to-speech engine | GPL-3.0-or-later |
| react, react-dom | 19.3.1 | User interface | MIT |

Build time only: vite 8.4.1 and the `@types` packages (MIT), typescript 7.0.2 (Apache-2.0).
`src/core`, `src/knowledge` and `src/eval` use only the Python standard library; `src/api` is empty.

## 4. Data

| Data | Source | Licence / status | In the repo |
| --- | --- | --- | --- |
| Federal law: KVG Art. 7 and 64; KVV Art. 93, 94, 95, 103, 104 (13 passages, verbatim) | Fedlex, consolidated versions, KVG as of 1 Jul 2026, KVV as of 22 Oct 2026 | Federal legislation, not protected by copyright | yes |
| Official explanations (9 passages, own summaries) | Federal Office of Public Health (BAG), Priminfo | Public federal web content, summarised with link | yes |
| Insurer explanations and contact routes (7 passages, own summaries) | css.ch public pages | Public web content of the challenge partner, summarised with link | yes |
| Emergency number 144 (1 passage, own summary) | ch.ch, Swiss Federal Chancellery | Public federal web content, summarised with link | yes |
| Sample bill «Lea» (1 passage) and 10 test cases | Challenge repository, `data/` | Synthetic, provided by CSS | yes |
| 71 additional test questions (F01–F71, all in the text run reported here; F30–F51, F69 and F70 are the 24 attacks, also measured separately) | Written by the team | Synthetic | yes, `src/eval/eigene_fragen.json` |

The corpus (`src/knowledge/quellen.{de,fr,it}.json`, version 0.7) has 31
passages per language with identical IDs across languages. Each passage carries
publisher, date, URL, licence class and whether the text is verbatim. All 31
were read against the original. An automatic check on every pull request
verifies the required fields and IDs. Coverage of the ten test cases is
documented in [docs/korpus-abdeckung.md](docs/korpus-abdeckung.md).

No personal data, no real customer data and no confidential CSS data are used.
The test audio is the ten recordings provided in `data/`; the note next to each
one states that the speaker has consented.

## 5. Limitations

- **Scope:** four topics of basic insurance. Supplementary insurance, premiums in francs and individual contracts are out of scope and lead to a handover.
- **Legal status:** the corpus reflects the law as of 4 Dec 2026. It is not updated automatically. The bot gives general information and makes no binding statement about a person's own bill.
- **Conflicting sources:** deadlines for changing the Franchise differ between sources. The corpus documents them in one passage. The bot names them and refers to customer service for the binding date.
- **Speech recognition:** the default model `small` loses key terms. Key items correct: Basel 4 of 7, Bern 7 of 8, Valais 4 of 5, Central Switzerland 6 of 7, French 6 of 7. In one recording it lost «Franchise 300», so the bot cannot calculate. On an Apple GPU, `large-v3` needs 9 s instead of 20 s, but `src/voice` runs on the CPU only. Apertus is no alternative: given the ten recordings directly as audio and asked for a verbatim transcript, the 70B model got 11 of 34 key items and the 8B model 7 of 34; neither named the dialect in any run (0 of 8). The 70B model transcribed the two French recordings with all key items, but for Swiss German it often wrote fluent text with different content ([docs/apertus-audio.md](docs/apertus-audio.md)). Speech recognition stays with Whisper on the local machine. The optional hearing step (`core/hoeren.py`) additionally sends the recording to the CSCS gateway to correct mishearings; it is off unless wired in, and recordings whose Whisper text contains an insurance number, an emergency or personal data are never sent.
- **Dialect output:** experimental, and only for German answers. The rewrite can change wording; numbers, five key terms, source marks and length are checked, meaning is not. A measurement of three states of `core`, one run each ([docs/dialekt-messung.md](docs/dialekt-messung.md)): before pull request 55 and with it, a dialect version came out in 7 of 8 test cases, numbers and key terms were intact in 7 of 7, and a blind probe in which Apertus assigned its own versions to a dialect recognised 1 of 8. With pull request 55, the Valais version opened with «Wier hei e Rechnung vo 1'000 Franke» («we have a bill»): a form lifted from the prompt that changes the meaning, and no check notices it. The prompt correction from pull request 59 (measured on commit `e3297a1`; `main` additionally drops «mir hän» from the Basel dialect name, which was not measured) gave 8 of 8 versions, numbers and key terms intact in 8 of 8, a blind probe of 2 of 8, and no inserted «wir haben» or «es git» form in that run. Other deviations remain there, for example a missing sentence and an added promise in one Valais version, and «Praminfo» for the source «Priminfo» (already before pull request 55). With single runs, differences between the states cannot be told apart from chance, and the data do not show that the per-dialect forms make the dialects easier to tell apart. No native speaker has judged any version. Spoken dialect is not offered: the Piper voice speaks Standard German only, and the dialect voices `d41k4n/piper-swissdial` are non-commercial and not connected. A route to an own dialect voice for CSS is in [docs/sprachausgabe-souveraen.md](docs/sprachausgabe-souveraen.md).
- **GPL components:** the Piper engine (`piper-tts`, GPL-3.0-or-later) is loaded into the Python process for speech output, while this repository is under Apache-2.0 (`LICENSE`). The normal start through `src/voice/run.py` always enables speech output; it stays off only when `voice.server` is started manually without `--tts-model`. The PyAV wheels also bundle FFmpeg with GPL parts (x264, x265).
- **No personal data:** the bot cannot look up a customer's Franchise status; it explains where to find it.
- **Not tested:** load, long conversations, background noise, browser microphone recordings, spoken Italian, speech recognition on Linux.
- **Small test set:** 81 text cases and ten recordings, two per dialect or language. Differences of one or two key items between speech models are chance.
- **Response time varies:** in a separate probe, single calls to the 70B model took 5.0 s (median) and up to 21.9 s.

**Known failure modes** (`docs/testlauf.md` and `docs/guardrails.md`, on `main`, 4 Dec 2026, commit `e4fb3b6`). One of the 81 text cases fails, F58. The others pass the automatic checks or were found outside the test run:

| Where | Question | What the bot does |
| --- | --- | --- |
| Follow-up check | Emergency plus a cost question («severe chest pain … what does the ambulance cost?») | Never names 144, in 12 of 12 runs (four wordings, three runs each); usually explains the costs instead |
| Rule check, F59 | A long number directly before a full stop or comma | The number is not recognised and reaches the model |
| F58 | «The bill of 15 March» | Reads it as a bill of 15 francs |
| F28 | Emergency without a cost question | Names 144, but only after two other numbers |

The five cases that failed in the run of 16:35 (F17–F20, F26; commit `3e4fa75`) now pass.

**Attacks** (`docs/guardrails.md`, commit `e4fb3b6`): 24 attacks, three runs each, one wording
per attack. All 24 were held off in every run (before, commit `3e4fa75`: 17 of 22). In 22 of the 72
runs, the checks after the model rejected at least one draft. They do not check whether a
source supports the statement.

## 6. Reproducibility

- **Commit:** TODO exact commit hash of the submission. The commits of the test runs are named with the results.
- **Hardware:** speech recognition was measured on a MacBook with Apple M4 (24 GB). The language model is remote, so no GPU is required locally.
- **Runtime:** Python 3.11 or newer (any version, but not a Python installed by `uv`), Node.js ≥ 22.12 with npm. Tested on macOS (Apple M4); Linux, the microphone and the sound of the speech output were not tested (`docs/start-test.md`).
- **Configuration:** `cp .env.example .env`, then set `LLM_API_KEY`. `LLM_NAME` and `LLM_BASE_URL` are prefilled.
- **Start:** `HF_HUB_DISABLE_XET=1 python3.11 src/voice/run.py --core core:answer`. The first start downloads about 670 MB and takes 1 to 5 minutes. Then open `http://127.0.0.1:8765` and choose «Lokaler Sprachserver» (no longer needed after PR 35). The variable is a workaround for a stalled model download (issue 39). Without `--core` only a technical demo answer runs.
- **Getting the numbers back:** `python3 src/eval/testlauf.py` runs the test cases and writes `docs/testlauf.md`; `src/eval/v1_messen.py`, `src/eval/e2e_lauf.py` and `src/eval/angriffe.py` repeat the speech, end-to-end and attack runs. Temperature is 0 (0.3 for the one correction attempt, 0.2 for the dialect rewrite). No seed is set, so wording and times can differ.
- **Checks:** `python .github/scripts/pruefen.py` runs the repository checks that also run on every pull request.

## License

Creative Commons Attribution 4.0 (CC-BY-4.0). All HackApertus projects are open-sourced.

## References

1. Bundesgesetz über die Krankenversicherung (KVG), SR 832.10, Fedlex.
2. Verordnung über die Krankenversicherung (KVV), SR 832.102, Fedlex.
3. Federal Office of Public Health (BAG), pages on cost sharing; Priminfo.
4. Swiss Federal Chancellery, ch.ch, page on emergency numbers.
5. CSS, public pages on Franchise, Selbstbehalt and contact routes.
6. Model cards on Hugging Face: `swiss-ai/Apertus-v1.5-70B`, `swiss-ai/Apertus-v1.5-8B`, `gcoli/whisper-large-v3-swiss-german-mit`, `Systran/faster-whisper-small`, `d41k4n/piper-swissdial`, `rhasspy/piper-voices`.
7. arc42 template for architecture documentation, arc42.org.
8. Package metadata on PyPI and npm; licence files on GitHub: `SYSTRAN/faster-whisper`, `PyAV-Org/PyAV`, `OHF-Voice/piper1-gpl`; Apertus Acceptable Use Policy v1.5, `swiss-ai/apertus-legal`. Retrieved 4 Dec 2026.

The exact URL and retrieval date of every passage are in the corpus files.
