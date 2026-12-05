import unittest

from voice.tts import fuers_sprechen


class FuersSprechenTest(unittest.TestCase):
    def test_chf_betraege(self):
        faelle = {
            "CHF 300": "300 Franken",
            "CHF 12.50": "12 Franken 50",
            "CHF 12,5 pro Monat": "12 Franken 50 pro Monat",
            "CHF 12.00": "12 Franken",
            "CHF 1'000.50": "1000 Franken 50",
            "CHF 1.234,50": "1234 Franken 50",
            "CHF 1.234": "1234 Franken",
            "CHF 300. Danach": "300 Franken. Danach",
            "Das kostet CHF 370, davon CHF 630.": "Das kostet 370 Franken, davon 630 Franken.",
        }
        for eingabe, erwartet in faelle.items():
            with self.subTest(eingabe=eingabe):
                self.assertEqual(fuers_sprechen(eingabe), erwartet)

    def test_prozent_und_tausender(self):
        self.assertEqual(fuers_sprechen("10 % von 1'000"), "10 Prozent von 1000")

    def test_telefon_ziffernweise(self):
        self.assertIn("null acht vier vier", fuers_sprechen("Tel. 0844 277 277"))


if __name__ == "__main__":
    unittest.main()


class WebadressenTest(unittest.TestCase):
    def test_domain_mit_punkt(self):
        from voice.tts import fuers_sprechen

        self.assertEqual(fuers_sprechen("Mehr auf fedlex.admin.ch und priminfo.admin.ch."),
                         "Mehr auf fedlex Punkt admin Punkt ch und priminfo Punkt admin Punkt ch.")
        self.assertEqual(fuers_sprechen("Die Franchise ist 2.500 Franken."), "Die Franchise ist 2.500 Franken.")


class ZahlwoerterTest(unittest.TestCase):
    """Die Basler Stimme liest Ziffern hochdeutsch; ausgeschrieben bleibt sie im Dialekt."""

    # Alle Wörter freigegeben: prüft das Zusammensetzen, unabhängig vom Stand der Freigabe in der Datei.
    ALLES = {
        "einer": ["null", "ai", "zwai", "drey", "vier", "fimf", "säggs", "sibe", "acht", "nien"],
        "zehn_bis_neunzehn": ["zäh", "elf", "zwelf", "drizäh", "vierzäh", "fufzäh", "sächzäh", "sibzäh", "achzäh", "nienzäh"],
        "zehner": [None, None, "zwanzig", "drissig", "vierzig", "fufzig", "sächzig", "sibzig", "achzig", "nienzig"],
        "einer_vor_zehner": [None, "aine", "zwaie", "dreye", "viere", "fimfe", "säggse", "sibene", "achte", "niene"],
        "hundert": "hundert",
        "tausend": "dausig",
        "geprueft": None,
    }

    def setUp(self):
        from voice.zahlwoerter import TABELLEN, ausschreiben

        self.ausschreiben = ausschreiben
        self.bs = TABELLEN["bs"]
        self.alles = dict(self.ALLES)
        woerter = [w for k in ("einer", "zehn_bis_neunzehn", "zehner", "einer_vor_zehner") for w in self.alles[k] if w]
        self.alles["geprueft"] = woerter + ["hundert", "dausig"]

    def test_musterrechnung_wie_in_der_gewaehlten_hoerprobe(self):
        faelle = {
            "Bi ere Rächnig vo 1000 Frangge und ere Franchise vo 300 Frangge:":
                "Bi ere Rächnig vo dausig Frangge und ere Franchise vo drey hundert Frangge:",
            "Vom Rescht, also 700 Frangge, zahle Si 10 Prozänt Selbstbehalt, das sin 70 Frangge.":
                "Vom Rescht, also sibe hundert Frangge, zahle Si zäh Prozänt Selbstbehalt, das sin sibzig Frangge.",
            "Zämme zahle Si 370 Frangge, d Versicherig ibernimmt 630 Frangge.":
                "Zämme zahle Si drey hundert sibzig Frangge, d Versicherig ibernimmt säggs hundert drissig Frangge.",
        }
        for eingabe, erwartet in faelle.items():
            with self.subTest(eingabe=eingabe):
                self.assertEqual(self.ausschreiben(eingabe, self.bs), erwartet)

    def test_zahl_mit_nicht_freigegebenem_wort_bleibt_ziffer(self):
        nur_hundert = {**self.alles, "geprueft": ["drey", "hundert"]}
        self.assertEqual(self.ausschreiben("300 Frangge und 450 Frangge", nur_hundert),
                         "drey hundert Frangge und 450 Frangge")

    def test_zusammensetzen(self):
        faelle = {"0": "null", "1": "ai", "12": "zwelf", "19": "nienzäh", "20": "zwanzig", "21": "aine zwanzig",
                  "99": "niene nienzig", "100": "hundert", "101": "hundert ai", "250": "zwai hundert fufzig",
                  "1000": "dausig", "2500": "zwai dausig fimf hundert", "1100": "dausig hundert",
                  "12345": "zwelf dausig drey hundert fimfe vierzig", "999999":
                  "nien hundert niene nienzig dausig nien hundert niene nienzig"}
        for eingabe, erwartet in faelle.items():
            with self.subTest(eingabe=eingabe):
                self.assertEqual(self.ausschreiben(eingabe, self.alles), erwartet)

    def test_was_keine_ganze_zahl_ist_bleibt(self):
        for text in ("1000.50 Frangge", "2.500 Frangge", "12,5 Prozänt", "1000000 Frangge", "007", "A4"):
            with self.subTest(text=text):
                self.assertEqual(self.ausschreiben(text, self.alles), text)

    def test_satzende_nach_zahl(self):
        self.assertEqual(self.ausschreiben("Das sin 70.", self.alles), "Das sin sibzig.")


class SprechtextTest(unittest.TestCase):
    def setUp(self):
        from voice.tts import sprechtext
        from voice.zahlwoerter import TABELLEN

        self.sprechtext, self.bs = sprechtext, TABELLEN["bs"]

    def test_tausender_mit_apostroph(self):
        self.assertEqual(self.sprechtext("Bi ere Rächnig vo 1'000 Frangge", self.bs), "Bi ere Rächnig vo dausig Frangge")

    def test_telefonnummer_bleibt_ziffernweise(self):
        gesprochen = self.sprechtext("Si erreiche d CSS under 0844 277 277.", self.bs)
        self.assertIn("null acht vier vier, zwei sieben sieben", gesprochen)
        self.assertNotIn("hundert", gesprochen)

    def test_ohne_tabelle_wie_bisher(self):
        text = "Bei einer Rechnung von 1'000 Franken zahlen Sie 10 %."
        self.assertEqual(self.sprechtext(text, None), fuers_sprechen(text))


class DialektstimmeBekommtZahlwoerterTest(unittest.TestCase):
    def test_basel_mit_tabelle_zuerich_ohne(self):
        from unittest import mock

        from voice import server
        from voice.zahlwoerter import TABELLEN

        with mock.patch.object(server, "PiperTTS") as stimme:
            server.dialect_voices(["bs=basel.onnx", "zh=zuerich.onnx"])
        self.assertEqual(stimme.call_args_list,
                         [mock.call("basel.onnx", zahlwoerter=TABELLEN["bs"]), mock.call("zuerich.onnx", zahlwoerter=None)])


class ZahlwoerterLadenTest(unittest.TestCase):
    """Fehlt zahlwoerter.json oder ist sie kaputt, startet der Voice-Server trotzdem; Ziffern bleiben."""

    def _laden(self, inhalt: str | None) -> dict:
        import tempfile
        from pathlib import Path

        from voice.zahlwoerter import lade_tabellen

        with tempfile.TemporaryDirectory() as ordner:
            pfad = Path(ordner) / "zahlwoerter.json"
            if inhalt is not None:
                pfad.write_text(inhalt, encoding="utf-8")
            with self.assertLogs("voice.zahlwoerter", level="WARNING"):
                return lade_tabellen(pfad)

    def test_fehlende_datei_gibt_leere_tabelle(self):
        self.assertEqual(self._laden(None), {})

    def test_kaputte_datei_gibt_leere_tabelle(self):
        self.assertEqual(self._laden('{"bs": {'), {})

    def test_kein_objekt_gibt_leere_tabelle(self):
        self.assertEqual(self._laden("[1, 2]"), {})

    def test_ohne_tabelle_bleiben_ziffern(self):
        from voice.tts import sprechtext

        self.assertEqual(sprechtext("vo 300 Frangge", {}.get("bs")), "vo 300 Frangge")
