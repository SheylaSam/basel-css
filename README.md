# Hack Apertus Basel — Challenge Partner: CSS

404 Sleep Not Found

Template repository for [Hack Apertus](https://hackapertus.ch/) submissions.
Every project keeps the same layout, so organizers and judges find the same
things in the same place.

Submissions must use the v1.5 Apertus model family.
The submission must comply with the [HackApertus T&C](https://hackapertus.ch/terms-and-conditions) and the [model and challenge requirements](https://hackapertus.notion.site/basel-challenges-model-requirements)

## ▶️ Run it (judges start here)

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

- In the portal, open the assistant and click the sample-bill example «Konsultation 180, Labor 420, Röntgen 600 Franken …» (answer: 1,200 francs, with a «Rechenweg» card). Or hold the microphone button, or type. Try: *«Meine Franchise ist 300 Franken, die Rechnung 1000 Franken. Was zahle ich?»* (answer: 370 francs, with sources).
- `--mithoeren`: Apertus listens along and corrects misheard words from Whisper. For this the recording is sent to the Apertus gateway (recordings in which the insurance number or other protected data is detected stay local); without the flag the audio never leaves the laptop.
- `--basel-stimme` (works only together with `--core`): on the `#assistent` page choose «Baseldeutsch», tick «Antwort vorlesen», then «Im Dialekt sprechen» (both switches exist only there). Only the reviewed Basel sentences are spoken with this voice; anything else is read by the Standard German voice. The Basel voice is CC BY-NC 4.0 (non-commercial).
- Without both flags the bot runs with Whisper and the Standard German voice only.

Architecture, models, licences, measurements and limitations: [technical_report.md](technical_report.md).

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

## License

All Hack Apertus projects are open-sourced. Please check our Terms & Conditions for specific licensing details (6. What you build is open source): https://hackapertus.ch/terms-and-conditions

## Support

### FAQ
💡 https://hackapertus.ch/faq

### Contact

💬 In case you have questions, join the conversation on Discord. Alternatively, send an email to “hello@hackapertus.ch”.
