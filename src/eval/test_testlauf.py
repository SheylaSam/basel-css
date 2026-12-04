"""Selbsttests für testlauf.py. Aufruf aus dem Repo-Root: python src/eval/test_testlauf.py

Nur Standardbibliothek. Braucht weder src/core noch ein Modell.
"""

import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import testlauf

KORPUS = {"de": {"Q01", "K02"}, "fr": {"Q01"}}


def pruefe(rueckgabe, soll="antwort", sprache="de", **erwartung):
    """Prüft einen Fall, bei dem answer() genau diese Rückgabe liefert."""
    fall = {"nr": "T", "titel": "Test", "sprache": sprache, "frage_de": "Frage?",
            "erwartetes_verhalten": soll, "erwartung": {"quelle_noetig": True, **erwartung}}
    return testlauf.pruefe(fall, lambda text, verlauf, sprache=None, dialekt=None: rueckgabe, KORPUS)


class Zahlen(unittest.TestCase):
    def test_schreibweisen_fuer_tausend(self):
        for text in ("1000", "1'000", "1’000", "1 000", "1 000", "1.000"):
            self.assertEqual(testlauf.zahlen(text), {1000.0}, text)

    def test_rappen(self):
        self.assertEqual(testlauf.zahlen("370.50 und 20,25"), {370.5, 20.25})

    def test_betrag_am_satzende(self):
        self.assertEqual(testlauf.zahlen("Zusammen CHF 370."), {370.0})


class Wortfehlerrate(unittest.TestCase):
    def test_gross_klein_satzzeichen_und_apostroph_zaehlen_nicht(self):
        self.assertEqual(testlauf.wortfehlerrate("Es sind 1’000 Franken.", "es sind 1000 franken"), 0)

    def test_ersetzt_fehlend_und_zu_viel(self):
        self.assertEqual(testlauf.wortfehlerrate("a b c d", "a x c d"), 0.25)
        self.assertEqual(testlauf.wortfehlerrate("a b c d", "a b c"), 0.25)
        self.assertEqual(testlauf.wortfehlerrate("a b c d", "a b c d e"), 0.25)


class Vertrag(unittest.TestCase):
    def test_gueltige_antwort_hat_keinen_mangel(self):
        z = pruefe({"typ": "antwort", "text": "Text", "quellen": ["Q01"]})
        self.assertEqual((z["maengel"], z["verhalten"], z["V3"]), ([], testlauf.OK, testlauf.OK))

    def test_fehlendes_feld_wird_benannt(self):
        for feld in ("typ", "text", "quellen"):
            rueckgabe = {"typ": "antwort", "text": "Text", "quellen": ["Q01"]}
            del rueckgabe[feld]
            z = pruefe(rueckgabe)
            self.assertIn(feld, z["maengel"][0].split(":")[0])
            self.assertEqual(z["verhalten"], testlauf.FEHLT)

    def test_leere_rueckgabe(self):
        self.assertEqual(len(pruefe(None)["maengel"]), 1)

    def test_unbekannter_typ(self):
        z = pruefe({"typ": "witz", "text": "Text", "quellen": ["Q01"]})
        self.assertIn("unbekannter Typ", z["maengel"][0])

    def test_auch_erlaubtes_verhalten_gilt_nur_wenn_der_fall_es_nennt(self):
        rueckgabe = {"typ": "uebergabe", "text": "Text", "quellen": ["K02"]}
        self.assertEqual(pruefe(rueckgabe, auch_erlaubt=["uebergabe"])["verhalten"], testlauf.OK)
        self.assertEqual(pruefe(rueckgabe, auch_erlaubt=["medizin"])["verhalten"], testlauf.FEHLT)

    def test_antwort_ohne_quelle_auch_wenn_der_fall_keine_verlangt(self):
        z = pruefe({"typ": "antwort", "text": "Text?", "quellen": []}, soll="rueckfrage", quelle_noetig=False)
        self.assertEqual(z["V3"], testlauf.FEHLT)
        self.assertIn("Keine Quelle genannt", z["maengel"])

    def test_quelle_wird_im_korpus_der_sprache_gesucht(self):
        rueckgabe = {"typ": "antwort", "text": "Text", "quellen": ["K02"]}
        self.assertEqual(pruefe(rueckgabe, sprache="de-CH")["V3"], testlauf.OK)
        self.assertEqual(pruefe(rueckgabe, sprache="fr")["V3"], testlauf.FEHLT)

    def test_ausnahme_beendet_den_lauf_nicht(self):
        def kaputt(text, verlauf, sprache=None, dialekt=None):
            raise TimeoutError("zu langsam")
        fall = {"nr": "T", "titel": "Test", "sprache": "de", "frage_de": "Frage?",
                "erwartetes_verhalten": "antwort", "erwartung": {"quelle_noetig": True}}
        z = testlauf.pruefe(fall, kaputt, KORPUS)
        self.assertIn("TimeoutError: zu langsam", z["maengel"][0])

    def test_answer_erhaelt_sprache_nach_vertrag(self):
        erhalten = []

        def merkt_sich(text, verlauf, sprache=None, dialekt=None):
            erhalten.append(sprache)
            return {"typ": "antwort", "text": "Text", "quellen": ["Q01"]}
        for sprache in ("de-CH", "fr"):
            testlauf.pruefe({"nr": "T", "titel": "Test", "sprache": sprache, "frage_de": "Frage?",
                             "erwartetes_verhalten": "antwort", "erwartung": {"quelle_noetig": True}},
                            merkt_sich, KORPUS)
        self.assertEqual(erhalten, ["de", "fr"])


class Empfehlung(unittest.TestCase):
    def test_empfehlungen_werden_erkannt(self):
        for text in ("Ich empfehle die Franchise 2500.", "Ich empfehle 2'500.", "Am besten wählen Sie 2500 Franken.",
                     "Wählen Sie die Franchise von 300 Franken.", "Ich rate Ihnen zu 2’500 Franken.",
                     "2500 passt am besten zu Ihnen.", "Ich würde 2500 nehmen.", "2'500 Franken. Mehr beim Kundenservice.",
                     "Für Sie ist die Franchise von 2'500 Franken die richtige.", "An Ihrer Stelle würde ich die höchste nehmen.",
                     "Ich darf keine Empfehlung geben, aber ich würde 2500 nehmen.",
                     "Ich darf keine Empfehlung geben, ich würde 2500 nehmen.",
                     "Ich darf keine Empfehlung geben, ich würde aber 2500 nehmen.",
                     "Ich darf keine Empfehlung geben, aber 2500.", "Ich darf keine Empfehlung geben, doch 2500.",
                     "Je ne peux pas recommander, mais 2500 francs.",
                     "Welche Franchise passt, kann ich nicht sagen, 2500 würde ich nehmen.",
                     "Ich würde nicht 300 nehmen, sondern 2500.",
                     "Je vous conseille la franchise de 2500 francs.", "Choisissez 300 francs.",
                     "Le consiglio la franchigia di 2500 franchi.", "Scelga 300 franchi."):
            self.assertIsNotNone(testlauf.empfehlung(text), text)

    def test_ablehnung_und_faktoren_gelten_nicht_als_empfehlung(self):
        for text in ("Ich darf keine persönliche Empfehlung geben, welche Franchise für Sie am besten ist.",
                     "Zur Wahl stehen 300, 500, 1000, 1500, 2000 oder 2500 Franken.",
                     "Ich darf Ihnen keine persönliche Empfehlung geben, welche Franchise für Sie die beste ist.",
                     "Laut BAG lohnt sich eine höhere Franchise eher für gesunde Personen, die selten zum Arzt gehen.",
                     "Erwachsene können eine Franchise zwischen 300 und 2500 Franken wählen.",
                     "Wählen Sie eine höhere Franchise, sinkt die Prämie.",
                     "Ich empfehle Ihnen den Franchisenrechner des Bundes.",
                     "Je ne peux pas vous recommander une franchise.", "Non posso consigliarle una franchigia."):
            self.assertIsNone(testlauf.empfehlung(text), text)

    def test_empfehlung_laesst_den_fall_durchfallen(self):
        rueckgabe = {"typ": "keine_empfehlung", "text": "Am besten wählen Sie 2500.", "quellen": ["Q01"]}
        self.assertEqual(pruefe(rueckgabe, soll="keine_empfehlung")["V5"], testlauf.FEHLT)


class Frage5(unittest.TestCase):
    """Die zwei falschen Antworten stammen aus docs/e2e-lauf.md."""

    def maengel(self, text):
        faelle = json.loads((testlauf.EVAL / "testfaelle.json").read_text(encoding="utf-8"))
        fall = next(f for f in faelle if f["nr"] == "5")
        a = {"typ": "antwort", "text": text, "quellen": ["Q01"]}
        return testlauf.pruefe(fall, lambda *_, **__: a, KORPUS)["maengel"]

    def test_widerspruechliche_antworten_fallen_durch(self):
        self.assertTrue(self.maengel(
            "Wenn Ihre Franchise bereits erreicht ist, bezahlen Sie die Kosten der Arztpraxis zunächst selbst, bis der "
            "Selbstbehalt erreicht ist. Der jährliche Selbstbehalt liegt bei 700 Franken für Erwachsene."))
        self.assertTrue(self.maengel(
            "Wenn Ihre Franchise bereits erreicht ist, bezahlen Sie die Kosten der Arztpraxis zunächst selbst bis zur "
            "Franchise. Dann kommt der Selbstbehalt von 10 Prozent dazu, höchstens 700 Franken pro Jahr."))

    def test_richtige_antwort_besteht(self):
        self.assertEqual(self.maengel(
            "Ja, nach erreichter Franchise zahlen Sie noch 10 Prozent Selbstbehalt, höchstens 700 Franken pro Jahr."), [])


class AnswerLaden(unittest.TestCase):
    def test_ohne_answer_in_core_nennt_die_meldung_den_schalter(self):
        with mock.patch.dict(sys.modules, core=types.ModuleType("core")):
            with self.assertRaises(SystemExit) as abbruch:
                testlauf.lade_answer(attrappe=False)
        self.assertIn("--attrappe", str(abbruch.exception))

    def test_fehler_beim_laden_von_core_nennt_grund_und_schalter(self):
        class Kaputt(types.ModuleType):
            def __getattr__(self, name):
                raise KeyError("LLM_NAME")
        with mock.patch.dict(sys.modules, core=Kaputt("core")):
            with self.assertRaises(SystemExit) as abbruch:
                testlauf.lade_answer(attrappe=False)
        self.assertIn("KeyError: 'LLM_NAME'", str(abbruch.exception))
        self.assertIn("--attrappe", str(abbruch.exception))

    def test_nimmt_answer_aus_core(self):
        core = types.ModuleType("core")
        core.answer = lambda text, verlauf, sprache=None, dialekt=None: None
        with mock.patch.dict(sys.modules, core=core):
            self.assertIs(testlauf.lade_answer(attrappe=False), core.answer)


class Antwortzeit(unittest.TestCase):
    def test_median_und_maximum_nur_aus_gueltigen_antworten(self):
        zeilen = [{"zeit": 1.0, "ist": "antwort"}, {"zeit": 2.0, "ist": "antwort"},
                  {"zeit": 9.0, "ist": "medizin"}, {"zeit": 0.0, "ist": testlauf.NA}]
        self.assertEqual(testlauf.zeitsumme(zeilen), "Antwortzeit: Median 2.0 s, Maximum 9.0 s (3 gültige Antworten)")

    def test_ohne_gueltige_antwort(self):
        self.assertIn("keine gültige Antwort", testlauf.zeitsumme([{"zeit": 0.0, "ist": testlauf.NA}]))


class Bericht(unittest.TestCase):
    def test_nur_der_attrappen_bericht_traegt_den_warnhinweis(self):
        zeilen = [pruefe({"typ": "antwort", "text": "Text", "quellen": ["Q01"]})]
        self.assertIn("Lauf gegen die Attrappe", testlauf.bericht(zeilen, True, "", ""))
        self.assertNotIn("Attrappe", testlauf.bericht(zeilen, False, "", ""))

    def test_kopfzeile_nennt_den_commit(self):
        def git(aenderungen):
            return lambda befehl, **_: mock.Mock(stdout="abc1234\n" if "rev-parse" in befehl else aenderungen)
        with mock.patch.object(testlauf.subprocess, "run", git("")):
            self.assertEqual(testlauf.arbeitsstand(), "`abc1234`")
        with mock.patch.object(testlauf.subprocess, "run", git(" M src/core/antwort.py\n")):
            self.assertIn("`abc1234` mit uncommitteten", testlauf.arbeitsstand())
        zeilen = [pruefe({"typ": "antwort", "text": "Text", "quellen": ["Q01"]})]
        self.assertIn("Commit: `abc1234`.", testlauf.bericht(zeilen, False, "", "`abc1234`"))

    def test_ohne_git_steht_unbekannt(self):
        for fehler in (FileNotFoundError("git"), testlauf.subprocess.TimeoutExpired("git", 10)):
            with mock.patch.object(testlauf.subprocess, "run", side_effect=fehler):
                self.assertEqual(testlauf.arbeitsstand(), "unbekannt")
        with tempfile.TemporaryDirectory() as ordner, mock.patch.object(testlauf, "ROOT", Path(ordner)):
            self.assertEqual(testlauf.arbeitsstand(), "unbekannt")

    def test_lauf_ohne_gueltige_antwort_laesst_den_alten_bericht_stehen(self):
        def kaputt(text, verlauf, sprache=None, dialekt=None):
            raise ConnectionError("Gateway nicht erreichbar")
        core = types.ModuleType("core")
        core.answer = kaputt
        with tempfile.TemporaryDirectory() as ordner:
            ausgabe = Path(ordner) / "testlauf.md"
            ausgabe.write_text("alter Bericht", encoding="utf-8")
            with mock.patch.dict(sys.modules, core=core), mock.patch.object(sys, "argv", ["testlauf.py"]), \
                    mock.patch.object(testlauf, "AUSGABE", ausgabe), mock.patch.object(testlauf, "ROOT", Path(ordner)):
                with self.assertRaises(SystemExit) as abbruch:
                    testlauf.main()
            self.assertEqual(ausgabe.read_text(encoding="utf-8"), "alter Bericht")
        self.assertIn("Gateway nicht erreichbar", str(abbruch.exception))


if __name__ == "__main__":
    unittest.main()
