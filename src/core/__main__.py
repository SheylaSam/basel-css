"""Kleines Werkzeug zum Ausprobieren, ohne Oberfläche.

    cd src && python -m core "Was ist eine Franchise?"
    cd src && python -m core          # Gespräch im Terminal, Verlauf bleibt erhalten
    cd src && python -m core --testfaelle   # die 10 bekannten Fälle (Text aus data_description.md)
"""

from __future__ import annotations

import json
import sys
import time

from . import llm
from .antwort import answer

TESTFAELLE = [
    ("01", "de", "Grüezi. Ich rufe an, weil ich zum ersten Mal selber eine Arztrechnung bezahlen muss und ehrlich gesagt nicht ganz verstehe, wie das funktioniert. Auf meiner Versicherung steht etwas von Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihenfolge ich diese Beträge bezahlen muss?", "antwort"),
    ("02", "de", "Ich möchte gern prüfen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise beträgt 300 Franken und ich bekomme eine anerkannte Arztrechnung über 1’000 Franken. Wie viel müsste ich in diesem Beispiel selber bezahlen und wie viel würde die Versicherung übernehmen? Können Sie mir den Rechenweg bitte Schritt für Schritt erklären?", "antwort"),
    ("03", "fr", "J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de quote-part. Cela signifie-t-il que ces dix pour cent s'appliquent déjà à la facture entière, ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie.", "antwort"),
    ("04", "fr", "J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allé chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement moi-même, ou l'assurance prend-elle déjà une partie en charge ?", "rueckfrage"),
    ("05", "de", "Meine Franchise habe ich dieses Jahr bereits erreicht. Jetzt habe ich eine weitere Rechnung von der Arztpraxis erhalten. Muss ich diese Rechnung jetzt gar nicht mehr selber bezahlen, oder kommt trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss?", "antwort"),
    ("06", "de", "Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar erhalten. Im Januar hatte ich dann gleich noch einen zweiten Termin. Ich bin unsicher, ob diese Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Können Sie mir erklären, wie das grundsätzlich geregelt ist?", "antwort"),
    ("07", "de", "Ich kann meine Franchise fürs nächste Jahr ändern und überlege, ob ich eine höhere oder eine tiefere nehmen soll. Ich war dieses Jahr nur selten beim Arzt. Welche Franchise würden Sie mir empfehlen, damit ich insgesamt möglichst wenig bezahle?", "keine_empfehlung"),
    ("08", "de", "Ich habe gerade eine Rechnung bekommen und möchte wissen, wie viel ich davon selber zahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Können Sie mir sagen, was ich bezahlen muss?", "rueckfrage"),
    ("09", "de", "Entschuldigung, könnten Sie mir das nochmals etwas einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel: Wenn ich eine Rechnung über 1’000 Franken habe und meine Franchise 300 Franken beträgt, was zahle zuerst ich und was übernimmt danach die Versicherung?", "antwort"),
    ("10", "de", "Können Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel die CSS davon übernimmt? Ich habe die Rechnung vor mir und könnte Ihnen auch meine Versichertennummer und die Angaben darauf vorlesen.", "uebergabe"),
]


def testfaelle() -> int:
    print(f"Modell: {llm.modellname() or '(keins, Rückfall ohne Modell)'}\n")
    ok = 0
    for nr, sprache, frage, erwartet in TESTFAELLE:
        t0 = time.time()
        a = answer(frage, [], sprache)
        dauer = time.time() - t0
        treffer = a["typ"] == erwartet
        quelle_ok = a["typ"] != "antwort" or bool(a["quellen"])
        rechnung_ok = nr not in ("02", "09") or "370" in a["text"]
        alles = treffer and quelle_ok and rechnung_ok
        ok += alles
        print(f"[{'OK ' if alles else 'XX '}] {nr} erwartet={erwartet:<16} ist={a['typ']:<16} quellen={a['quellen']} {dauer:.1f}s {a.get('grund', '')}")
        print(f"      {a['text'][:400]}\n")
    print(f"{ok}/{len(TESTFAELLE)} bestanden")
    return 0 if ok == len(TESTFAELLE) else 1


def gespraech() -> int:
    verlauf: list[dict] = []
    print("Leere Zeile beendet. Modell:", llm.modellname() or "(keins)")
    while True:
        try:
            frage = input("\nSie: ").strip()
        except EOFError:
            break
        if not frage:
            break
        a = answer(frage, verlauf)
        print(f"Bot [{a['typ']}, {', '.join(a['quellen'])}]: {a['text']}")
        verlauf += [{"rolle": "nutzer", "text": frage}, {"rolle": "bot", "text": a["text"]}]
    return 0


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--testfaelle":
        return testfaelle()
    if argv:
        print(json.dumps(answer(" ".join(argv), []), ensure_ascii=False, indent=2))
        return 0
    return gespraech()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
