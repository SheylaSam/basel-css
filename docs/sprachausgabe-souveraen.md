# Sprachausgabe im Dialekt: Empfehlung für CSS

Team 404 Sleep Not Found · Stand 4.12.2026, abends

Dieses Dokument beschreibt, was der Bot heute vorliest, warum ElevenLabs zur Laufzeit nicht in Frage kommt und wie CSS zu einer eigenen Stimme im Dialekt käme. Es ist eine Empfehlung, kein gebauter Teil des Bots. Es stützt sich auf zwei Messungen: [`apertus-audio.md`](apertus-audio.md) und [`dialekt-messung.md`](dialekt-messung.md).

## Stand heute

- **Sprachausgabe:** Piper mit der Stimme `de_DE-thorsten-medium`, nur Hochdeutsch, mit deutschem Akzent. [`src/voice/run.py`](../src/voice/run.py) lädt die Stimme beim Start, die Oberfläche verlangt aber keine Sprachausgabe: `speak` steht in [`src/web/app/App.tsx`](../src/web/app/App.tsx) fest auf `false`. Standardmässig liest der Bot also nichts vor.
- **Dialekt nur als Text:** Im Feld «Dialekt der Antwort» wählt die Person einen von acht Dialekten, Standard ist Hochdeutsch. Bei deutschen Antworten schreibt Apertus dann die geprüfte hochdeutsche Antwort um, mit wenigen typischen Formen pro Dialekt im Prompt ([`src/core/dialekt.py`](../src/core/dialekt.py)). Der Code behält die Fassung nur, wenn alle Zahlen, fünf Fachbegriffe und die Quellenmarken erhalten sind und die Länge passt, sonst bleibt Hochdeutsch. Die Oberfläche zeigt die Dialektfassung und lässt auf Hochdeutsch umschalten. Gesprächsverlauf und Sprachausgabe bleiben Hochdeutsch; vorgelesen wird ohnehin nur Hochdeutsch, weil die Piper-Stimme keinen Dialekt spricht.
- **Wie gut die Dialektfassung ist:** [`dialekt-messung.md`](dialekt-messung.md) misst drei Stände von `core`, je einen Lauf. Vor PR 55 und mit PR 55 entsteht in 7 von 8 Testfällen eine Dialektfassung, Zahlen und Fachbegriffe sind in 7 von 7 erhalten, und eine Blindprobe, in der Apertus die eigenen Fassungen einem Dialekt zuordnet, erkennt 1 von 8. Mit PR 55 begann die Walliser Fassung mit «Wier hei e Rechnung vo 1'000 Franke»: Die Form stammt aus dem Prompt, der Sinn ändert sich, und keine Prüfung merkt es. Mit der Prompt-Korrektur aus PR 59 (gemessen auf `e3297a1`; `main` nimmt zusätzlich «mir hän» aus dem Basler Namen, das ist nicht gemessen) entstehen 8 von 8 Fassungen, Zahlen und Fachbegriffe sind in 8 von 8 erhalten, die Blindprobe erkennt 2 von 8, und in diesem Lauf steht keine eingefügte «wir haben»- oder «es git»-Form. Andere Abweichungen bleiben: In einer Walliser Fassung fehlt ein Satz und ein Versprechen kommt dazu, und «Praminfo» steht für die Quelle «Priminfo» (schon vor PR 55). Bei je einem Lauf lassen sich die Unterschiede zwischen den Ständen nicht vom Zufall unterscheiden. Dass die Formen je Dialekt die Fassungen unterscheidbarer machen, zeigen die Daten nicht. Die Prüfungen decken Zahlen, fünf Fachbegriffe, Länge und Quellenmarken ab, nicht den Sinn. Von Muttersprachlern beurteilt ist keine Fassung.
- **Apertus selbst spricht nicht.** Die Modellkarte von Apertus v1.5 sagt: «The model does not generate audio or images.» Audio nimmt das Modell an, als Spracherkennung taugt es für Schweizerdeutsch aber nicht: Das 70B trifft bei wörtlicher Abschrift 11 von 34 Schlüsselinhalten, Whisper `large-v3` 34 von 34. Den Dialekt nennt weder das 8B noch das 70B in irgendeinem Lauf (0 von 8, [`apertus-audio.md`](apertus-audio.md)).
- **Dialekt-Stimmen von `d41k4n/piper-swissdial`:** acht Stimmen, je eine pro Region aus dem SwissDial-Korpus, nachtrainiert auf `de_DE-thorsten-medium`. Lizenz CC-BY-NC-4.0, also nicht kommerziell. Die Stimmen erwarten Text im Dialekt. Die Modellseite nennt keine Qualitätsmessung. Kein Code im Repo lädt sie, sie sind nicht angeschlossen.

Der Dialekt wird von der Person gewählt, nie aus der Stimme erkannt. Aus dem Dialekt schliesst der Bot nichts über die Person.

## Warum ElevenLabs zur Laufzeit ausscheidet

**Regel des Hackathons.** Die Regelseite nennt sechs «Model and infrastructure rules» (im Browser gelesen am 4.12.2026). Für die Sprachausgabe zählen diese: Nach Regel 1, «Apertus at the core», erledigt Apertus v1.5 (8B oder 70B) die eigentliche KI-Aufgabe der Challenge; angepasste Versionen zählen als Apertus. Nach Regel 2, «Development», sind beim Entwickeln alle Werkzeuge und Modelle erlaubt, auch geschlossene Modelle und Coding-Assistenten. Nach Regel 3, «Final solution», laufen zur Laufzeit nur Apertus und, für Hilfsaufgaben wie Spracherkennung, Einbettungen, OCR oder Reranking, andere Modelle mit offenen Gewichten, also mit Gewichten, die öffentlich herunterladbar und selbst betreibbar sind. Geschlossene Modelle und proprietäre KI-Schnittstellen sind zur Laufzeit nicht erlaubt. Regel 5, «Infrastructure», verlangt, dass die Lösung on-premise, air-gapped oder in einer souveränen Schweizer Cloud betrieben werden kann. Regel 6, «Disclosure», verlangt, dass der Report jedes Modell aus Entwicklung und Laufzeit mit Version und Rolle nennt. Wer Regel 1, 3, 5 oder 6 nicht erfüllt, kann keinen Preis gewinnen. Dieselbe Grenze steht in der [Auslegeordnung](auslegeordnung.md), Abschnitt 4, nach dem Hinweis der Organisatoren auf Discord.

ElevenLabs ist ein geschlossenes Modell hinter einer proprietären Schnittstelle. Beim Entwickeln ist es nach Regel 2 erlaubt. Zur Laufzeit verstösst es gegen Regel 3, und die Abgabe wäre damit von den Preisen ausgeschlossen. `.github/scripts/pruefen.py` lässt in `src/` keinen Import von `elevenlabs` zu.

Offen ist eine andere Frage: ob Whisper und Piper zur Laufzeit erlaubt sind. Die Challenge-Beschreibung lässt offene Werkzeuge für Spracherkennung und Sprachausgabe zu, eine spätere mündliche Klarstellung soll nur Apertus zulassen. Regel 3 der Regelseite nennt Spracherkennung ausdrücklich als erlaubte Hilfsaufgabe für Modelle mit offenen Gewichten; Sprachausgabe steht nicht unter ihren Beispielen. Die schriftliche Rückfrage beim Challenge-Anbieter ist offen ([stand.md](stand.md), Entscheid 3). Für ElevenLabs ändert das nichts, für den Weg unten schon.

**Datenabfluss.** Für die Sprachausgabe müsste jede Antwort als Text an den Anbieter gehen, also an einen Dienst ausserhalb der Zielarchitektur aus CSCS-Endpunkt und lokalem Rechner. Die Antwort kann Beträge enthalten, die die Person selbst genannt hat. Ohne Netzverbindung liesse sich die Sprachausgabe so nicht betreiben.

ElevenLabs ist darum kein Teil des laufenden Systems und wird es nicht.

## Weg für CSS in drei Schritten

1. **Eingewilligter Dialekt-Sprachkorpus.** CSS nimmt pro angebotenem Dialekt Sprecherinnen und Sprecher auf, die schriftlich in Aufnahme, Training und kommerzielle Nutzung ihrer Stimme einwilligen. SwissDial zeigt den Aufbau: parallele Sätze in acht Dialekten (AG, BE, BS, GR, LU, SG, VS, ZH) mit hochdeutscher Vorlage. SwissDial selbst ist keine Grundlage für den Einsatz bei CSS, solange die Lizenz nicht geklärt ist: Die ETH-Seite stellt die Daten der Forschung frei zur Verfügung und nennt keine Lizenz.
2. **Eigenes Training einer lizenzierten Stimme auf eigener Infrastruktur.** So wie `piper-swissdial` entstanden ist, aber mit dem eigenen Korpus: eine Piper-Stimme pro Dialekt, nachtrainiert auf einer Basis mit freier Lizenz (die Stimme `de_DE-thorsten` ist in der Variante `medium` CC0), trainiert und betrieben on-premise oder in der Schweizer Cloud. Offen bleibt, ob die Lizenz der Piper-Engine (GPL-3.0-or-later) zum Einsatz bei CSS passt, siehe Limitationen im [Technical Report](../technical_report.md). Weil die Stimme Dialekttext erwartet, muss zuerst die Dialektfassung des Textes taugen. Das ist nach der Messung oben nicht belegt.
3. **Prüfung durch Muttersprachler vor dem Einsatz.** Pro Dialekt beurteilen Muttersprachlerinnen und Muttersprachler Text und Stimme: Klingt es nach dem Dialekt, ist es verständlich, stimmt der Sinn über Zahlen und Fachbegriffe hinaus? Ein Dialekt, der diese Prüfung nicht besteht, wird nicht angeboten.

## Was davon nicht geprüft ist

- Wir haben keine Stimme trainiert und keine Kosten, Aufnahmezeiten oder Rechenzeiten für die drei Schritte geschätzt.
- Ob eine Piper-Stimme mit eigenem Korpus verständlichen Dialekt spricht, ist nicht gemessen. Auch die Stimmen von `piper-swissdial` sind von uns nicht gemessen.
- Die Lizenz des SwissDial-Korpus ist nicht bestätigt.
- Ob eine eigene Piper-Stimme zur Laufzeit erlaubt ist, hängt an der offenen Rückfrage zu Whisper und Piper ([stand.md](stand.md), Entscheid 3).
- Ob die GPL-Lizenz der Piper-Engine zum Einsatz bei CSS passt, ist nicht entschieden ([stand.md](stand.md), offene Entscheide).
- Die Dialektfassungen hat niemand aus dem Team als Muttersprachler beurteilt. Die Zahlen oben sind automatische Messungen.

## Quellen

Abgerufen am 4.12.2026.

| Was | Quelle | Was dort steht |
| --- | --- | --- |
| Apertus v1.5, Modalitäten und Lizenz | <https://huggingface.co/swiss-ai/Apertus-v1.5-70B> | Nimmt Bild, Audio und Text an, erzeugt Text. «The model does not generate audio or images.» Lizenz Apache-2.0 |
| `d41k4n/piper-swissdial` | <https://huggingface.co/d41k4n/piper-swissdial> | Lizenz CC-BY-NC-4.0; acht Stimmen (AG, BE, BS, GR, LU, SG, VS, ZH); nachtrainiert auf `de_DE-thorsten-medium` mit Sprechern aus SwissDial v1.1; erwartet Dialekttext; keine Qualitätsmessung genannt |
| Piper-Engine `piper-tts` 1.9.0 | <https://pypi.org/project/piper-tts/1.9.0/>, maschinenlesbar <https://pypi.org/pypi/piper-tts/1.9.0/json> | Lizenzfeld GPL-3.0-or-later. Das Repo <https://github.com/OHF-Voice/piper1-gpl> zeigt «GPL-3.0» ohne Zusatz |
| SwissDial-Korpus | <https://mtc.ethz.ch/publications/open-source/swiss-dial.html> | Acht Dialekte (AG, BE, BS, GR, LU, SG, VS, ZH); Daten «freely available to the research community», Download über ein Formular; keine Lizenz genannt. Lizenz: nicht bestätigt |
| SwissDial, Artikel | <https://arxiv.org/abs/2103.11401> | Dogan-Schönberger, Mäder, Hofmann: acht Dialekte und eine hochdeutsche Referenz; keine Lizenz für den Korpus genannt |
| Stimme `de_DE-thorsten`, Variante `medium` | <https://huggingface.co/rhasspy/piper-voices/blob/main/de/de_DE/thorsten/medium/MODEL_CARD> | Abschnitt Datensatz: Thorsten-Voice, «License: CC0». Das Repo `rhasspy/piper-voices` selbst trägt die Lizenz MIT |
| Modellregeln des Hackathons | <https://hackapertus.notion.site/basel-challenges-model-requirements> | Im Browser gelesen am 4.12.2026 (die Seite braucht JavaScript). Sechs Regeln: 1 «Apertus at the core», 2 «Development», 3 «Final solution», 4 «Evaluation», 5 «Infrastructure», 6 «Disclosure»; Regeln 1, 2, 3, 5 und 6 oben sinngemäss wiedergegeben. Wer 1, 3, 5 oder 6 nicht erfüllt, kann keinen Preis gewinnen |
