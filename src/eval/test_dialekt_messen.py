"""Selbsttests für dialekt_messen.py. Aufruf aus dem Repo-Root: python3.12 src/eval/test_dialekt_messen.py

Nur Standardbibliothek, ohne Netz: answer(), umschreiben() und die Blindprobe sind Attrappen.
"""

import contextlib
import io
import types
import unittest

import dialekt_messen as dm

CODES = ["bs", "zh", "ag", "be", "lu", "sg", "gr", "vs"]
AUSGANG = "Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken zahlen Sie 370 Franken."


def _fassung(code):
    return f"Bi ere Rächnig vo 1'000 Franke und ere Franchise vo 300 Franke zahled Sie 370 Franke {code}."


ROHDATEN_BEISPIEL = {
    "main": {
        "commit": "abc1234",
        "datum": "04.12.2026 10:00",
        "modell": "Apertus",
        "teil1": [
            {"nr": "2", "dialekt": "Basel", "code": "bs", "typ": "antwort", "text": AUSGANG,
             "text_dialekt": _fassung("bs"), "sekunden_mit": 6.0, "sekunden_ohne": 4.0,
             "sekunden_dialekt": 2.0, "grund_dialekt": "ok"},
            {"nr": "5", "dialekt": "Bern", "code": "be", "typ": "antwort", "text": "Sie zahlen 10 %.",
             "text_dialekt": None, "sekunden_mit": 20.1, "sekunden_ohne": 5.0,
             "sekunden_dialekt": 0.0, "grund_dialekt": "Zeitbudget"},
        ],
        "teil2": {"ausgang": AUSGANG,
                  "fassungen": {c: {"text": _fassung(c), "sekunden": 3.0, "grund": "ok"} for c in CODES}},
        "teil3": [{"fassung": c, "urteil": "Baseldeutsch", "sekunden": 1.0} for c in CODES]
                 + [{"fassung": "hochdeutsch", "urteil": "Hochdeutsch", "sekunden": 1.0}],
    }
}


class Pruefungen(unittest.TestCase):
    def test_code_je_dialekt(self):
        self.assertEqual(dm.DIALEKT_CODE, {"Basel": "bs", "Bern": "be", "Wallis": "vs", "Innerschweiz": "lu"})

    def test_zahlen_gleich(self):
        self.assertTrue(dm.zahlen_gleich("CHF 1'000, 10 %", "1’000 Frankä, 10 %"))
        self.assertFalse(dm.zahlen_gleich("300 Franken", "200 Frankä"))

    def test_begriffe_gleich(self):
        self.assertFalse(dm.begriffe_gleich("Die Franchise", "D Franchisä"))
        self.assertTrue(dm.begriffe_gleich("Die Franchise und der Selbstbehalt", "D Franchise und dr Selbstbehalt"))

    def test_abstand(self):
        self.assertEqual(dm.abstand("a b c", "a b c"), 0.0)
        self.assertEqual(dm.abstand("a b", "c d"), 1.0)


class Bericht(unittest.TestCase):
    def test_bericht_nennt_commit_und_etikett(self):
        self.assertIn("### main (`abc1234`)", dm.bericht(ROHDATEN_BEISPIEL))

    def test_fehlende_dialektfassung_wird_gezaehlt(self):
        self.assertIn("Dialektfassung vorhanden: 1 von 2", dm.bericht(ROHDATEN_BEISPIEL))

    def test_gleiche_fassungen_sind_ein_mangel(self):
        roh = {"main": {**ROHDATEN_BEISPIEL["main"], "teil2": {
            "ausgang": AUSGANG,
            "fassungen": {c: {"text": _fassung("x") if c in ("bs", "zh") else _fassung(c), "sekunden": 3.0,
                              "grund": "ok"} for c in CODES}}}}
        self.assertIn("Mangel: Abstand 0 zwischen bs und zh", dm.bericht(roh))
        self.assertNotIn("Mangel", dm.bericht(ROHDATEN_BEISPIEL))

    def test_blindprobe_nennt_grenze_und_trefferzahl(self):
        text = dm.bericht(ROHDATEN_BEISPIEL)
        self.assertIn("Ein Modell beurteilt hier die Ausgabe desselben Modells. "
                      "Das ersetzt kein Urteil von Muttersprachlern.", text)
        self.assertIn("Richtig erkannt: 1 von 8", text)

    def test_zum_gegenlesen_hat_leere_spalte(self):
        self.assertIn("Urteil Muttersprachler", dm.bericht(ROHDATEN_BEISPIEL))

    def test_fehlende_fassung_zaehlt_in_der_blindprobe_als_nicht_erkannt(self):
        e = ROHDATEN_BEISPIEL["main"]
        fassungen = {**e["teil2"]["fassungen"], "vs": {"text": None, "sekunden": 1.0, "grund": "verworfen"}}
        roh = {"main": {**e, "teil2": {**e["teil2"], "fassungen": fassungen},
                        "teil3": [z for z in e["teil3"] if z["fassung"] != "vs"]}}
        text = dm.bericht(roh)
        self.assertIn("Richtig erkannt: 1 von 8", text)
        self.assertIn("| Walliserdeutsch (`vs`) | keine Fassung, nicht erkannt | nein | – |", text)

    def test_abweichende_zahl_und_begriff_senken_die_zaehlung(self):
        e = ROHDATEN_BEISPIEL["main"]
        zeile = {**e["teil1"][0], "text": "Die Franchise ist 300 Franken.", "text_dialekt": "D Franchisä isch 200 Franke."}
        text = dm.bericht({"main": {**e, "teil1": [zeile, e["teil1"][1]]}})
        self.assertIn("Zahlen gleich: 0 von 1. Begriffe gleich: 0 von 1.", text)

    def test_drei_staende_nebeneinander(self):
        e = ROHDATEN_BEISPIEL["main"]
        roh = {"vor PR 55": e, "PR 55": {**e, "commit": "def5678"}, "Prompt-Korrektur": {**e, "commit": "0123abc"}}
        text = dm.bericht(roh)
        for etikett, commit in (("vor PR 55", "abc1234"), ("PR 55", "def5678"), ("Prompt-Korrektur", "0123abc")):
            self.assertIn(f"### {etikett} (`{commit}`)", text)
            self.assertIn(f"| {etikett} | `{commit}` |", text)
        self.assertIn("| Dialekt | vor PR 55 | PR 55 | Prompt-Korrektur |", text)
        self.assertIn("| Walliserdeutsch (`vs`) | 0.13 | 0.13 | 0.13 |", text)


class Messen(unittest.TestCase):
    FAELLE = [
        {"nr": "2", "sprache": "de-CH", "dialekt": "Basel", "frage_de": "Franchise 300, Rechnung 1000?"},
        {"nr": "3", "sprache": "fr", "dialekt": None, "frage_de": "Franchise?"},
        {"nr": "5", "sprache": "de-CH", "dialekt": "Bern", "frage_de": "Franchise erreicht?"},
    ]

    def test_messen_mit_attrappen(self):
        aufrufe = []

        def answer(text, verlauf, sprache=None, dialekt=None):
            aufrufe.append((text, sprache, dialekt))
            a = {"typ": "antwort", "text": AUSGANG}
            if dialekt == "bs":
                a |= {"text_dialekt": _fassung("bs"), "dialekt": "bs"}
            return a

        def umschreiben(text, code):
            return None if code == "vs" else _fassung(code)

        def urteil(text):
            return {"urteil": "Hochdeutsch"}

        with contextlib.redirect_stdout(io.StringIO()):
            roh = dm.messen(self.FAELLE, answer, umschreiben, CODES, urteil)
        # nur die deutschen Fälle, je mit und ohne Dialekt
        self.assertEqual(aufrufe, [
            ("Franchise 300, Rechnung 1000?", "de", None), ("Franchise 300, Rechnung 1000?", "de", "bs"),
            ("Franchise erreicht?", "de", None), ("Franchise erreicht?", "de", "be")])
        self.assertEqual([z["text_dialekt"] is not None for z in roh["teil1"]], [True, False])
        self.assertEqual(roh["teil2"]["ausgang"], AUSGANG)
        self.assertIsNone(roh["teil2"]["fassungen"]["vs"]["text"])
        # sieben Fassungen und die hochdeutsche Kontrolle
        self.assertEqual([z["fassung"] for z in roh["teil3"]], [c for c in CODES if c != "vs"] + ["hochdeutsch"])

    def test_messen_uebernimmt_grund_und_zeit_aus_schritte(self):
        schritte = []

        def umschreiben(text, code):
            schritte.append({"sekunden": 1.5, "grund": "ok" if code == "bs" else "verworfen"})
            return _fassung(code) if code == "bs" else None

        def answer(text, verlauf, sprache=None, dialekt=None):
            a = {"typ": "antwort", "text": AUSGANG}
            if dialekt and umschreiben(a["text"], dialekt):
                a["text_dialekt"] = _fassung(dialekt)
            return a

        with contextlib.redirect_stdout(io.StringIO()):
            roh = dm.messen(self.FAELLE, answer, umschreiben, ["bs", "vs"], lambda t: {"urteil": None}, schritte)
        self.assertEqual([(z["grund_dialekt"], z["sekunden_dialekt"]) for z in roh["teil1"]],
                         [("ok", 1.5), ("verworfen", 1.5)])
        self.assertEqual({c: f["grund"] for c, f in roh["teil2"]["fassungen"].items()},
                         {"bs": "ok", "vs": "verworfen"})


class Beobachter(unittest.TestCase):
    def _llm(self, chat):
        class LLMFehler(RuntimeError):
            pass
        modul = types.SimpleNamespace(LLMFehler=LLMFehler)
        modul.chat = lambda *a, **k: chat(modul)
        return modul

    def test_gruende(self):
        def zeitbudget(modul):
            raise modul.LLMFehler("Zeitbudget aufgebraucht")

        faelle = [("ok", lambda m: "Fassung", lambda m, t, c: m.chat()),
                  ("verworfen", lambda m: "Fassung", lambda m, t, c: m.chat() and None),
                  ("Zeitbudget", zeitbudget, None)]
        for grund, chat, original in faelle:
            schritte = []
            llm = self._llm(chat)

            def umschreiben(text, code, llm=llm, original=original):
                if original:
                    return original(llm, text, code)
                try:
                    return llm.chat()
                except llm.LLMFehler:
                    return None
            dm.beobachter(umschreiben, llm, schritte)("Text", "bs")
            self.assertEqual(schritte[0]["grund"], grund)

    def test_andere_ausnahme_wird_festgehalten(self):
        schritte = []

        def kaputt(text, code):
            raise ValueError("kaputt")
        with self.assertRaises(ValueError):
            dm.beobachter(kaputt, self._llm(lambda m: ""), schritte)("Text", "bs")
        self.assertEqual(schritte[0]["grund"], "Ausnahme")


if __name__ == "__main__":
    unittest.main()
