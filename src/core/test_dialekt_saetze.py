"""Tests für die festen Dialektsätze, ohne Modell und ohne Netz.

    cd src && python -m unittest core.test_dialekt_saetze -v
"""

import re
import unittest
from unittest import mock

from core import antwort, dialekt, llm
from core import dialekt_saetze as db
from core.rechnung import berechne
from core.router import Route

SATZ = {
    "total": {
        "de": "Zusammen zahlen Sie {p} Franken, die Versicherung übernimmt {v} Franken.",
        "bs": "Zämme zahle Si {p} Franke, d Versicherig iibernimmt {v} Franke.",
        "zh": "Zäme zahled Si {p} Franke, d Versicherig übernimmt {v} Franke.",
        "geprueft": ["bs"],
    },
    "hinweis": {"de": "Das ist ein Hinweis.", "bs": "Das isch e Hiiwiis.", "geprueft": ["bs"]},
}


class Nachschlagen(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(db, "SAETZE", SATZ)
        p.start()
        self.addCleanup(p.stop)

    def test_betraege_kommen_aus_der_antwort(self):
        self.assertEqual(
            db.nachschlagen("Zusammen zahlen Sie 1'650 Franken, die Versicherung übernimmt 12.50 Franken.", "bs"),
            "Zämme zahle Si 1'650 Franke, d Versicherig iibernimmt 12.50 Franke.")

    def test_mehrere_saetze_in_der_reihenfolge_der_antwort(self):
        self.assertEqual(
            db.nachschlagen("Das ist ein Hinweis. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken.", "bs"),
            "Das isch e Hiiwiis. Zämme zahle Si 370 Franke, d Versicherig iibernimmt 630 Franke.")

    def test_ein_unbekannter_satz_gibt_none(self):
        self.assertIsNone(db.nachschlagen("Das ist ein Hinweis. Das steht nirgends.", "bs"))

    def test_ungeprueft_gibt_none(self):
        self.assertIsNone(db.nachschlagen(
            "Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken.", "zh"))

    def test_fehlender_dialekt_gibt_none(self):
        self.assertIsNone(db.nachschlagen("Das ist ein Hinweis.", "vs"))

    def test_leerer_text_gibt_none(self):
        self.assertIsNone(db.nachschlagen("", "bs"))


class Datei(unittest.TestCase):
    def test_jede_rechenantwort_steht_vollstaendig_in_der_datenbank(self):
        """Ändert jemand einen Satz in rechnung.py, fällt es hier auf."""
        faelle = {
            "normal": berechne(1000, 300),
            "ganz in der Franchise": berechne(200, 300),
            "Franchise teilweise": berechne(1000, 500, franchise_bereits=200),
            "Franchise ausgeschöpft": berechne(400, 300, franchise_bereits=300),
            "Obergrenze": berechne(20000, 300),
            "Obergrenze, Franchise ausgeschöpft": berechne(20000, 300, franchise_bereits=300),
            "Franchise unbekannt, aber ausgeschöpft": berechne(400, 0),
            "Kind": berechne(1000, 0, kind=True),
            "Kind, Obergrenze": berechne(10000, 0, kind=True),
        }
        for name, e in faelle.items():
            with self.subTest(name):
                r = Route(typ="antwort", absicht="rechnung", sprache="de", zahlen={}, franchise_ausgeschoepft=None,
                          fehlt=[], frage_kurz="", kind=False, themen=[], quelle="test")
                text = antwort._rechnung_antwort(r, e)["text"]
                self.assertIsNotNone(db.zerlegen(text), text)

    def test_jede_fassung_hat_dieselben_luecken_wie_hochdeutsch(self):
        for name, satz in db.SAETZE.items():
            for code in set(satz) - db.KEINE_FASSUNG:
                with self.subTest(satz=name, dialekt=code):
                    self.assertEqual(db.luecken(satz[code]), db.luecken(satz["de"]))


    def test_echte_saetze_behalten_alle_betraege(self):
        r = Route(typ="antwort", absicht="rechnung", sprache="de", zahlen={}, franchise_ausgeschoepft=None,
                  fehlt=[], frage_kurz="", kind=False, themen=[], quelle="test")
        text = antwort._rechnung_antwort(r, berechne(1000, 300))["text"]
        freigegeben = {name: {**satz, "geprueft": ["bs", "zh", "be"]} for name, satz in db.SAETZE.items()}
        with mock.patch.object(db, "SAETZE", freigegeben):
            for code in ("bs", "zh", "be"):
                with self.subTest(code):
                    zahlen = dialekt._zahlen(db.nachschlagen(text, code))
                    self.assertLessEqual({"370", "630"}, set(zahlen))
                    self.assertLessEqual(set(dialekt._zahlen(text)), set(zahlen))


class NeueFesteAntworten(unittest.TestCase):
    """Höchstbetrag und Fundort (Nachtschicht 5.12.) stehen in der Datei; Basler Entwurf wirkt erst nach Prüfung."""

    def _jahresmax(self, franchise):
        r = Route(typ="antwort", absicht="jahresmaximum", sprache="de", zahlen={"franchise": franchise})
        return antwort._jahresmaximum_antwort(r)["text"]

    def test_ganz_zerlegbar(self):
        for text in (self._jahresmax(2500.0), self._jahresmax(300.0), antwort.FUNDORT["de"]):
            self.assertIsNotNone(db.zerlegen(text), text)

    def test_entwurf_ungeprueft_bleibt_bei_apertus(self):
        self.assertIsNone(db.nachschlagen(self._jahresmax(2500.0), "bs"))
        self.assertIsNone(db.nachschlagen(antwort.FUNDORT["de"], "bs"))

    def test_doppelte_luecke_braucht_denselben_betrag(self):
        satz = {"x": {"de": "Franchise {f}, nochmals Franchise {f}.", "bs": "F {f}, F {f}.", "geprueft": ["bs"]}}
        with mock.patch.object(db, "SAETZE", satz):
            self.assertEqual(db.nachschlagen("Franchise 300, nochmals Franchise 300.", "bs"), "F 300, F 300.")
            self.assertIsNone(db.nachschlagen("Franchise 300, nochmals Franchise 500.", "bs"))


class ImBot(unittest.TestCase):
    def test_datenbank_kommt_vor_dem_modell(self):
        with mock.patch.object(db, "SAETZE", SATZ), mock.patch.object(llm, "konfiguriert", return_value=True), \
                mock.patch.object(llm, "chat") as chat:
            a = antwort._mit_dialekt({"text": "Das ist ein Hinweis."}, "bs", "de")
        self.assertEqual((a["text_dialekt"], a["dialekt"]), ("Das isch e Hiiwiis.", "bs"))
        chat.assert_not_called()

    def test_unbekannte_antwort_schreibt_weiterhin_apertus_um(self):
        with mock.patch.object(db, "SAETZE", SATZ), mock.patch.object(llm, "konfiguriert", return_value=True), \
                mock.patch.object(llm, "chat", return_value="Das stoht niene."):
            a = antwort._mit_dialekt({"text": "Das steht nirgends."}, "bs", "de")
        self.assertEqual(a["text_dialekt"], "Das stoht niene.")

    def test_fehler_beim_nachschlagen_schaltet_apertus_nicht_ab(self):
        with mock.patch.object(db, "nachschlagen", side_effect=KeyError("p")), \
                mock.patch.object(dialekt, "umschreiben", return_value="Vo Apertus."):
            a = antwort._mit_dialekt({"text": "Das ist ein Hinweis."}, "bs", "de")
        self.assertEqual(a["text_dialekt"], "Vo Apertus.")

    def test_ohne_dialektfassung_bleibt_hochdeutsch(self):
        with mock.patch.object(dialekt, "umschreiben", return_value=None):
            a = antwort._mit_dialekt({"text": "Das steht nirgends."}, "bs", "de")
        self.assertEqual(a, {"text": "Das steht nirgends."})


class Freigabe(unittest.TestCase):
    def test_nur_geprueftes_ist_freigegeben(self):
        # Bern erst eintragen, wenn Josip es gegengelesen hat (docs/stand.md).
        for name, satz in db.SAETZE.items():
            if "vorschlag" in satz:  # Entwurf: höchstens teilweise freigegeben, nie mehr als bs/zh
                self.assertLessEqual(set(satz['geprueft']), {'bs', 'zh'}, name)
            else:
                self.assertEqual(satz['geprueft'], ['bs', 'zh'], name)


if __name__ == "__main__":
    unittest.main()

class MundartEntwuerfe(unittest.TestCase):
    """Entwürfe (ag, be) für die Prüfung durch Muttersprachler: gleiche Zahlen, Begriffe und Sätze wie Hochdeutsch."""

    ZAHL = re.compile(r"\d+")
    BEGRIFFE = ("Franchise", "Selbstbehalt", "myCSS", "CSS", "fedlex.admin.ch", "bag.admin.ch", "priminfo.admin.ch")

    def fassungen(self):
        for name, satz in db.SAETZE.items():
            for code in set(satz) - db.KEINE_FASSUNG:
                yield name, code, satz

    def test_entwurf_ohne_freigabe_wird_nie_verwendet(self):
        r = Route(typ="antwort", absicht="rechnung", sprache="de", zahlen={}, franchise_ausgeschoepft=None,
                  fehlt=[], frage_kurz="", kind=False, themen=[], quelle="test")
        text = antwort._rechnung_antwort(r, berechne(1000, 300))["text"]
        for code in ("ag", "be"):
            with self.subTest(code):
                self.assertNotIn(code, {c for s in db.SAETZE.values() for c in s["geprueft"]})
                self.assertIsNone(db.nachschlagen(text, code))

    def test_zahlen_wie_im_original(self):
        for name, code, satz in self.fassungen():
            with self.subTest(satz=name, dialekt=code):
                erwartet = set(self.ZAHL.findall(satz["de"])) | ({"10"} if "zehn Prozent" in satz["de"] else set())
                self.assertEqual(set(self.ZAHL.findall(satz[code])), erwartet)

    def test_fachbegriffe_wie_im_original(self):
        for name, code, satz in self.fassungen():
            for begriff in self.BEGRIFFE:
                if begriff in satz["de"]:
                    with self.subTest(satz=name, dialekt=code, begriff=begriff):
                        self.assertIn(begriff, satz[code])

    def test_gleich_viele_saetze(self):
        ende = re.compile(r"[.!?:](?:\s|$)")
        for name, code, satz in self.fassungen():
            with self.subTest(satz=name, dialekt=code):
                self.assertEqual(len(ende.findall(satz[code])), len(ende.findall(satz["de"])))
