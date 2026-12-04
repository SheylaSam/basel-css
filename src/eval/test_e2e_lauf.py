"""Selbsttests für e2e_lauf.py. Aufruf aus dem Repo-Root: python src/eval/test_e2e_lauf.py

Nur Standardbibliothek. Braucht weder Netz noch Whisper: transcribe() und answer() sind Attrappen.
"""

import unittest

import e2e_lauf

KORPUS = {"de": {"Q01", "K02"}, "fr": {"Q01"}}
FALL = {"nr": "2", "titel": "Rechnen", "audio": "data/x.wav", "sprache": "de-CH", "dialekt": "Basel",
        "frage_de": "Franchise 300, Rechnung 1000?", "erwartetes_verhalten": "antwort",
        "erwartung": {"quelle_noetig": True, "betraege": [370]}}


def hoert(text, sprache="de"):
    return lambda pfad: {"text": text, "sprache": sprache}


def rechnet(text, verlauf, sprache=None, dialekt=None):
    """Attrappe: rechnet nur, wenn die Franchise im Text steht, sonst Übergabe."""
    if "300" in text:
        return {"typ": "antwort", "text": "Sie zahlen 370 Franken.", "quellen": ["Q01"],
                "rechnung": {"anteil_person": 370.0}}
    return {"typ": "uebergabe", "text": "Bitte anrufen.", "quellen": ["K02"]}


class Aufnahme(unittest.TestCase):
    def test_richtig_erkannt_wird_richtig_beantwortet(self):
        z = e2e_lauf.pruefe_aufnahme(FALL, hoert("Franchise 300"), rechnet, KORPUS)
        self.assertEqual((z["richtig"], z["typ"], z["quellen"], z["betrag"], z["erkannt"], z["sprache"]),
                         (True, "antwort", ["Q01"], 370.0, "Franchise 300", "de"))

    def test_answer_erhaelt_erkannten_text_und_erkannte_sprache(self):
        erhalten = []

        def merkt_sich(text, verlauf, sprache=None, dialekt=None):
            erhalten.append((text, verlauf, sprache))
            return rechnet(text, verlauf)
        e2e_lauf.pruefe_aufnahme(FALL, hoert("Bonjour", "fr"), merkt_sich, KORPUS)
        self.assertEqual(erhalten, [("Bonjour", [], "fr")])

    def test_falsch_erkannte_sprache_ist_ein_mangel(self):
        z = e2e_lauf.pruefe_aufnahme(FALL, hoert("Franchise 300", "fr"), rechnet, KORPUS)
        self.assertFalse(z["richtig"])
        self.assertIn("Sprache: erwartet de, erkannt fr", z["maengel"])

    def test_gescheiterte_erkennung_ruft_answer_nicht_auf(self):
        def kaputt(pfad):
            raise ValueError("Keine Sprache erkannt.")

        def verboten(*a, **k):
            raise AssertionError("answer() darf nicht laufen")
        z = e2e_lauf.pruefe_aufnahme(FALL, kaputt, verboten, KORPUS)
        self.assertFalse(z["richtig"])
        self.assertIsNone(z["zeit_antwort"])
        self.assertIn("ValueError: Keine Sprache erkannt.", z["maengel"][0])

    def test_ausfall_von_apertus_wird_benannt(self):
        def gestoert(text, verlauf, sprache=None, dialekt=None):
            return {**rechnet(text, verlauf), "grund": "router:stichwort:rechnung"}
        z = e2e_lauf.pruefe_aufnahme(FALL, hoert("Franchise 300"), gestoert, KORPUS)
        self.assertTrue(z["ohne_apertus"])


class Ursache(unittest.TestCase):
    def test_nur_gesprochen_falsch_liegt_an_der_erkennung(self):
        getippt = e2e_lauf.pruefe_getippt(FALL, rechnet, KORPUS)
        gesprochen = e2e_lauf.pruefe_aufnahme(FALL, hoert("Frau Monschise"), rechnet, KORPUS)
        self.assertTrue(getippt["richtig"])
        self.assertTrue(e2e_lauf.liegt_an_erkennung(gesprochen, getippt))

    def test_auch_getippt_falsch_liegt_nicht_an_der_erkennung(self):
        fall = {**FALL, "frage_de": "Wie viel?"}
        getippt = e2e_lauf.pruefe_getippt(fall, rechnet, KORPUS)
        gesprochen = e2e_lauf.pruefe_aufnahme(fall, hoert("Wie viel"), rechnet, KORPUS)
        self.assertFalse(e2e_lauf.liegt_an_erkennung(gesprochen, getippt))


class Bericht(unittest.TestCase):
    def test_summe_zeiten_und_erkennungsfehler(self):
        getippt = [e2e_lauf.pruefe_getippt(FALL, rechnet, KORPUS)] * 2
        gut = e2e_lauf.pruefe_aufnahme(FALL, hoert("Franchise 300"), rechnet, KORPUS)
        schlecht = e2e_lauf.pruefe_aufnahme(FALL, hoert("Frau | Monschise"), rechnet, KORPUS)
        gut.update(zeit_erkennung=1.0, zeit_antwort=2.0)
        schlecht.update(zeit_erkennung=3.0, zeit_antwort=4.0)
        text = e2e_lauf.bericht({"small": [gut, schlecht]}, getippt, ["Kopfzeile"])
        self.assertIn("Kopfzeile", text)
        self.assertIn("**1 von 2 richtig**", text)
        self.assertIn("| Erkennung | 2.0 s | 3.0 s |", text)
        self.assertIn("| Antwort | 3.0 s | 4.0 s |", text)
        self.assertIn("| Zusammen | 5.0 s | 7.0 s |", text)
        self.assertIn("Frau \\| Monschise", text)
        self.assertIn("| `small` | **1 von 2** | 2 | 2.0 s | 3.0 s | 5.0 s |", text)

    def test_notizen_von_hand_bleiben_beim_naechsten_lauf_stehen(self):
        alt = "alte Tabelle\n" + e2e_lauf.MARKE + "\n\nNotiz\n"
        self.assertEqual(e2e_lauf.mit_notizen("neue Tabelle\n", alt),
                         "neue Tabelle\n\n" + e2e_lauf.MARKE + "\n\nNotiz\n")
        self.assertEqual(e2e_lauf.mit_notizen("neue Tabelle\n", ""), "neue Tabelle\n")


if __name__ == "__main__":
    unittest.main()
