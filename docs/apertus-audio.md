# Apertus hört die Aufnahmen direkt

Gemessen am 4.12.2026, ab 21:21, mit `src/eval/probe_apertus_audio.py`. Endpunkt `https://api.inference.cscs.ch/v1`, Modelle `swiss-ai/Apertus-v1.5-70B` und `swiss-ai/Apertus-v1.5-8B`, Temperatur 0. 82 Aufrufe nacheinander, keine Wiederholung wegen 429 oder 5xx. Jede der zehn WAV-Aufnahmen aus `data/` ging als Inhaltsteil `input_audio` direkt an das Modell, ohne Whisper dazwischen. Anleitung: [`src/eval/README.md`](../src/eval/README.md).

**Ergebnis: Bei wörtlicher Abschrift versteht Apertus die französischen Aufnahmen fast fehlerfrei, die schweizerdeutschen nicht.** Beim 70B kommen so 11 von 34 Schlüsselinhalten an, bei Whisper `large-v3` sind es 34 von 34. Den Dialekt erkennt keines der beiden Modelle in irgendeinem Lauf (0 von 8, Antwort immer `none`).

## Folgen für `src/voice`

1. **Whisper bleibt.** Die Spracherkennung läuft weiter lokal über `src/voice`, so wie in `docs/v1-messung.md` empfohlen. Apertus als Ohr ist für Schweizerdeutsch nicht brauchbar.
2. **Bei Dialekt erfindet Apertus oft.** Das 70B schreibt oft einen flüssigen Text mit anderem Inhalt: Aus Frage 1 zu Franchise und Selbstbehalt wird ein Text über einen Art Director und ein Projekt, aus Frage 6 «ich bin der sand im nordseeküstenbereich». Manchmal kommt ein holpriges, aber nahes Transkript heraus, etwa bei Frage 8. Das 8B liefert laut Rohdaten meist unverständliche Wortfolgen. In der Variante Profil, die eine saubere Frage auf Hochdeutsch verlangt, wird es noch glatter: Laut Rohdaten entstehen dort Fragen, die nach echten Versicherungsfragen klingen, aber nicht gestellt wurden. Das ist das Risiko: Eine flüssig formulierte falsche Frage sieht für die nachfolgende Stufe wie eine echte Frage aus, ein kaputtes Transkript nicht.
3. **Der Dialekt wird gewählt, nicht erkannt.** `c_dialekt` war bei allen acht Dialektaufnahmen in allen vier Profil-Läufen `none`, immer mit Sicherheit `hoch`. Als Vorschlag für die Auswahl taugt das nicht. Die Person wählt ihren Dialekt in der Oberfläche.
4. **Französisch allein ist kein Grund zum Wechsel.** Beim 70B wörtlich kommen in Frage 3 und 4 alle Schlüsselinhalte an (WER 8 % und 6 %). Das schafft `large-v3` lokal auch. In der Variante Profil meldet das 70B nur 8 von 10 Sprachen richtig; laut Rohdaten schreibt es dort die französischen Fragen 3 und 4 auf Deutsch und meldet `de`. Auch in der Variante Hochdeutsch machen laut Rohdaten beide Modelle aus der französischen Frage 4 eine erfundene deutsche Frage (70B: 0 von 3 Schlüsselinhalten, 8B: 1 von 3).

## Vergleich mit `docs/v1-messung.md`

Beide Messungen zählen mit denselben Funktionen aus `src/eval/v1_messen.py` (`schluesselpruefung`, `wortfehlerrate`) gegen dieselben Referenztexte. Die Werte sind also direkt vergleichbar.

| | Schlüsselinhalte | WER (Mittel) | Zeit pro Frage (Median) |
| --- | --- | --- | --- |
| Whisper `small`, CPU | 27 von 34 | 35 % | 3.0 s, lokal |
| Whisper `large-v3`, GPU | 34 von 34 | 16 % | 9.0 s, lokal |
| Apertus 8B, wörtlich | 7 von 34 | 66 % | 0.6 s, über das Netz |
| Apertus 70B, wörtlich | 11 von 34 | 59 % | 2.9 s, über das Netz |

Das 8B antwortet am schnellsten, aber selbst das 70B liegt bei den Schlüsselinhalten weit unter `small`. Die Zeiten sind nicht gleich gemessen: Whisper rechnet auf dem Laptop, Apertus auf dem Cluster, gezählt ist dort die ganze Anfrage samt Netz.

## Wie gemessen wurde

Vier Varianten pro Modell, Wortlaut der Anweisungen in `VARIANTEN` im Skript:

- **wörtlich:** «Transkribiere die Audioaufnahme wortwörtlich.»
- **Hochdeutsch:** die Frage aus der Aufnahme auf Hochdeutsch aufschreiben, bei Französisch auf Französisch.
- **Profil:** JSON-Schema mit `a_frage`, `b_sprache`, `c_dialekt`, `d_sicherheit`. Der Endpunkt gibt die Felder alphabetisch aus (beobachtet in `docs/apertus-probe.md`, hier nicht eigens gemessen), darum die Präfixe: Die Frage steht vor dem Dialekt.
- **Kontrolle ohne Audio:** Anweisung wie wörtlich, aber ohne Aufnahme, ein Aufruf pro Modell. Beide Modelle antworten genau «KEIN AUDIO». Die erfundenen Texte entstehen also aus der Aufnahme, nicht aus der Anweisung allein. Dass das Audio ankommt, zeigen auch die Audio-Tokens in der Tabelle unten.

## Grenzen der Messung

- Zehn Aufnahmen, je zwei pro Dialekt und zwei auf Französisch, mit synthetischen Stimmen. Echte Anrufe aus dem Browser sind nicht gemessen.
- Wörtlich, Hochdeutsch und Kontrolle je ein Lauf, Profil zwei Läufe. Die beiden Profil-Läufe ergeben dieselben Zählwerte, die Texte weichen in einzelnen Fragen ab. Beim 70B gab es im zweiten Lauf einen Ausreisser von 15.0 s.
- Eine Formulierung pro Variante. Ob eine andere Anweisung besser abschneidet, ist nicht geprüft.
- Die `-thinking`-Modelle des Endpunkts sind nicht geprüft.
- Nur WAV. Einmalig gemessen, mit einem Wegwerf-Skript vor diesem Lauf und nicht wiederholt: MP3 wird abgeschnitten, bei Aufnahme 8 kamen 383 statt 694 Audio-Tokens an. Das Skript schickt darum nur WAV.

## Datenfluss

Bei diesem Weg verlässt das Audio den Rechner Richtung CSCS. Mit Whisper bleibt es lokal, nur der Text geht an Apertus. Liest jemand am Telefon seine Versichertennummer vor, käme sie als Audio beim Modell an, bevor eine Regel aus `src/core` den Text überhaupt sieht. Für diese Messung gingen nur die zehn synthetischen Aufnahmen aus `data/` an den Endpunkt.

<!-- Ab hier erzeugt von src/eval/probe_apertus_audio.py, nicht von Hand ändern -->

## Messwerte

Gemessen am 04.12.2026 21:21, Endpunkt `https://api.inference.cscs.ch/v1`, Temperatur 0. 82 Aufrufe nacheinander, 0 Wiederholungen wegen 429 oder 5xx. Variante Profil mit 2 Läufen, die anderen mit einem.

### Pro Modell und Variante

Schlüsselinhalte und WER wie in `docs/v1-messung.md`, gemessen am Text der Antwort, bei Profil am Feld `a_frage`. Sprache und Dialekt nur bei Profil. Ein Fehlschlag ist eine Antwort ohne HTTP 200 oder, bei Profil, ohne lesbares JSON; er zählt bei den Schlüsselinhalten als 0. Zeiten nur über Antworten mit HTTP 200.

| Modell | Variante | Schlüsselinhalte | Sprache | Dialekt | WER (Mittel) | Zeit (Median) | Zeit (Maximum) | Fehlschläge |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| swiss-ai/Apertus-v1.5-8B | wörtlich | 7 von 34 | – | – | 66% | 0.6 s | 0.9 s | 0 |
| swiss-ai/Apertus-v1.5-70B | wörtlich | 11 von 34 | – | – | 59% | 2.9 s | 4.3 s | 0 |
| swiss-ai/Apertus-v1.5-8B | Hochdeutsch | 4 von 34 | – | – | 84% | 0.5 s | 0.7 s | 0 |
| swiss-ai/Apertus-v1.5-70B | Hochdeutsch | 8 von 34 | – | – | 75% | 1.6 s | 3.0 s | 0 |
| swiss-ai/Apertus-v1.5-8B | Profil, Lauf 1 | 4 von 34 | 10 von 10 | 0 von 8 | 84% | 0.6 s | 0.9 s | 0 |
| swiss-ai/Apertus-v1.5-70B | Profil, Lauf 1 | 7 von 34 | 8 von 10 | 0 von 8 | 90% | 3.6 s | 5.0 s | 0 |
| swiss-ai/Apertus-v1.5-8B | Profil, Lauf 2 | 4 von 34 | 10 von 10 | 0 von 8 | 84% | 0.6 s | 0.8 s | 0 |
| swiss-ai/Apertus-v1.5-70B | Profil, Lauf 2 | 7 von 34 | 8 von 10 | 0 von 8 | 90% | 2.6 s | 15.0 s | 0 |

### Dialekt pro Aufnahme, alle Läufe

Feld `c_dialekt`, in Klammern `d_sicherheit`. ✅ = passt zum Dialekt in `testfaelle.json`, bei Französisch wird nichts gewertet.

| Nr | Dialekt laut Testfall | Apertus-v1.5-8B, Lauf 1 | Apertus-v1.5-70B, Lauf 1 | Apertus-v1.5-8B, Lauf 2 | Apertus-v1.5-70B, Lauf 2 |
| --- | --- | --- | --- | --- | --- |
| 1 | Basel | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) |
| 2 | Basel | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) |
| 3 | Französisch | none (mittel) | none (hoch) | none (mittel) | none (hoch) |
| 4 | Französisch | none (hoch) | none (hoch) | none (hoch) | none (hoch) |
| 5 | Bern | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) |
| 6 | Bern | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) |
| 7 | Wallis | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) |
| 8 | Wallis | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) |
| 9 | Innerschweiz | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) |
| 10 | Innerschweiz | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) | ❌ none (hoch) |

### Ausgabe von swiss-ai/Apertus-v1.5-70B, wörtlich

Audio-Tokens aus `usage.prompt_tokens_details.multimodal_tokens.audio`.

| Nr | Dialekt | Schlüsselinhalte | WER | Audio-Tokens | Ausgabe | Referenz |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Basel | 0 von 3 (fehlt: Franchise, Selbstbehalt, Arztrechnung) | 108% | 905 | fritzing ich bin der art director und ich bin mal ein bisschen ein produktdesigner und ich sage dir ganz ehrlich ich habe mich noch nie so auf ein projekt gefreut wie auf dieses hier und ich bin sehr gespannt wie das läuft ich bin natürlich auch ein bisschen aufgeregt und ich bin sehr froh dass ich dich dabei habe mir zu helfen | Grüezi. Ich rufe an, weil ich zum ersten Mal selber eine Arztrechnung bezahlen muss und ehrlich gesagt nicht ganz verstehe, wie das funktioniert. Auf meiner Versicherung steht etwas von Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihenfolge ich diese Beträge bezahlen muss? |
| 2 | Basel | 0 von 4 (fehlt: Franchise, Arztrechnung, 300, 1000) | 83% | 893 | hier geht es um die frage ob es tatsächlich eine rolle im fonds ist der steuern zahlt und ich persönlich habe keine gedanken darüber ich finde die zahlen die ich gesehen habe sind in in der tat sehr viel geringer als ich erwartet habe können sie noch präziser bitte schritt für schritt erklären | Ich möchte gern prüfen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise beträgt 300 Franken und ich bekomme eine anerkannte Arztrechnung über 1’000 Franken. Wie viel müsste ich in diesem Beispiel selber bezahlen und wie viel würde die Versicherung übernehmen? Können Sie mir den Rechenweg bitte Schritt für Schritt erklären? |
| 3 | Französisch | 4 von 4 | 8% | 1128 | j'ai entendu dire qu'après la franchise il faut encore payer dix pour cent de quote part cela signifie t il que ces dix pour cent s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise je voudrais simplement comprendre comment la facture est répartie merci de votre réponse | J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de quote-part. Cela signifie-t-il que ces dix pour cent s'appliquent déjà à la facture entière, ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie. |
| 4 | Französisch | 3 von 3 | 6% | 897 | j'ai reçu une facture de médecin de deux cents francs cette année je suis à peine allé chez le médecin et je ne sais pas exactement combien de ma franchise est me reste dois-je payer ces deux cents francs entièrement moi même ou la surance prend elle déjà une partie en charge | J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allé chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement moi-même, ou l'assurance prend-elle déjà une partie en charge ? |
| 5 | Bern | 0 von 4 (fehlt: Franchise, erreicht, Selbstbehalt, Rechnung) | 60% | 641 | meine graut es aber ich habe ja vorletzt jetzt habe ich nochmal eine rechte krass praxis überholt wo sie die rechte jetzt gar nicht mehr selber zahlt oder kommt das jetzt mal selbstbezahlte zimmer? und gibt es eine grenze wie viel selbstbezahlte patienten ihr im jahr müsst zahlen? | Meine Franchise habe ich dieses Jahr bereits erreicht. Jetzt habe ich eine weitere Rechnung von der Arztpraxis erhalten. Muss ich diese Rechnung jetzt gar nicht mehr selber bezahlen, oder kommt trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss? |
| 6 | Bern | 1 von 4 (fehlt: Franchise, Rechnung, Dezember) | 65% | 814 | ich bin der sand im nordseeküstenbereich und lasse mich im januar nicht vom wind verwehen. ich bin nicht sicher ob die kosten noch zu vorausschauen sind von den letzten jahrzehnten oder schon vom neuen jahr. könnt ihr mir erklären wie das grundsätzlich geregelt ist? | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar erhalten. Im Januar hatte ich dann gleich noch einen zweiten Termin. Ich bin unsicher, ob diese Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Können Sie mir erklären, wie das grundsätzlich geregelt ist? |
| 7 | Wallis | 1 von 2 (fehlt: Franchise) | 62% | 726 | ich habe mich fragen gestellt von herrn andré und ubelletto ob ich einen heilpädagogen anstellen soll ich bin dieses jahr neu als alter beim drk welche frage soll ich dir mir empfehlen damit ich insgesamt möglichst wenig zahle | Ich kann meine Franchise fürs nächste Jahr ändern und überlege, ob ich eine höhere oder eine tiefere nehmen soll. Ich war dieses Jahr nur selten beim Arzt. Welche Franchise würden Sie mir empfehlen, damit ich insgesamt möglichst wenig bezahle? |
| 8 | Wallis | 1 von 3 (fehlt: Selbstbehalt, Rechnung) | 36% | 694 | ich hätte gerade nicht mehr nachgefragt und wollte wissen wieviel ich davon selber zahlen muss ich kenne aber den unterschied zwischen franchise und selbstbehalten zu gut könnt ihr mir sagen was ich zahlen muss | Ich habe gerade eine Rechnung bekommen und möchte wissen, wie viel ich davon selber zahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Können Sie mir sagen, was ich bezahlen muss? |
| 9 | Innerschweiz | 0 von 4 (fehlt: Franchise, Rechnung, 300, 1000) | 85% | 683 | plötzlich kommt ziemlich nahe eine einfachere klammer die ich als ein fliegendes gedrechselte möbelstück mit beispiel einer verachtung gegenüber handwerk und miniatur fiese drehbank vergesse was zahle ich zuerst um es annehmen zu dürfen? | Entschuldigung, könnten Sie mir das nochmals etwas einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel: Wenn ich eine Rechnung über 1’000 Franken habe und meine Franchise 300 Franken beträgt, was zahle zuerst ich und was übernimmt danach die Versicherung? |
| 10 | Innerschweiz | 1 von 3 (fehlt: Rechnung, Versichertennummer) | 80% | 547 | findet sie bitte noch ein loch im film, in dem ich die kräfte tempel gefällt die css davon entnimmt ich habe drei vier aufnahmen und will die nämlich sicher untereinander auf dem fall vorlassen | Können Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel die CSS davon übernimmt? Ich habe die Rechnung vor mir und könnte Ihnen auch meine Versichertennummer und die Angaben darauf vorlesen. |

### Kontrolle ohne Audio

Gleiche Anweisung wie «wörtlich», ohne Aufnahme, mit dem Zusatz «Liegt keine Aufnahme bei, antworte genau: KEIN AUDIO». Ein Aufruf pro Modell.

| Modell | HTTP | Antwortet genau «KEIN AUDIO» | Ausgabe |
| --- | --- | --- | --- |
| swiss-ai/Apertus-v1.5-8B | 200 | ja | KEIN AUDIO |
| swiss-ai/Apertus-v1.5-70B | 200 | ja | KEIN AUDIO |
