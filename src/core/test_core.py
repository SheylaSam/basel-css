"""Tests für src/core, ohne Modell und ohne Netz.

    cd src && python -m unittest core.test_core -v
"""

import os
import unittest
from unittest import mock

from core import regeln
from core.rechnung import berechne, chf, rechenweg


class Rechnung(unittest.TestCase):
    def test_kontrollwert_370(self):
        e = berechne(1000, 300)
        self.assertEqual(e.anteil_franchise, 300)
        self.assertEqual(e.anteil_selbstbehalt, 70)
        self.assertEqual(e.anteil_person, 370)
        self.assertEqual(e.anteil_versicherung, 630)

    def test_ganz_in_franchise(self):
        e = berechne(200, 300)
        self.assertEqual(e.anteil_person, 200)
        self.assertEqual(e.anteil_versicherung, 0)
        self.assertEqual(e.franchise_offen_danach, 100)

    def test_lea_v2(self):
        e = berechne(1200, 2500)
        self.assertEqual(e.anteil_person, 1200)
        self.assertEqual(e.franchise_offen_danach, 1300)

    def test_anna_v1(self):
        e = berechne(1200, 500)
        self.assertEqual(e.anteil_franchise, 500)
        self.assertEqual(e.anteil_selbstbehalt, 70)
        self.assertEqual(e.anteil_versicherung, 630)

    def test_franchise_ausgeschoepft(self):
        e = berechne(400, 300, franchise_bereits=300)
        self.assertEqual(e.anteil_person, 40)

    def test_obergrenze_700(self):
        e = berechne(20000, 300)
        self.assertEqual(e.anteil_selbstbehalt, 700)
        self.assertTrue(e.selbstbehalt_gedeckelt)
        e = berechne(1000, 300, franchise_bereits=300, selbstbehalt_bereits=650)
        self.assertEqual(e.anteil_selbstbehalt, 50)

    def test_kinder_350(self):
        self.assertEqual(berechne(10000, 0, kind=True).anteil_selbstbehalt, 350)

    def test_schreibweise(self):
        self.assertEqual(chf(1000), "1'000")
        self.assertEqual(chf(12.5), "12.50")
        self.assertEqual(berechne("1’000", "300").anteil_person, 370)

    def test_rechenweg_enthaelt_zahlen(self):
        text = " ".join(rechenweg(berechne(1000, 300)))
        for z in ("1'000", "300", "700", "70", "370", "630"):
            self.assertIn(z, text)


class HarteRegeln(unittest.TestCase):
    def test_fall_10(self):
        t = ("Können Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel die CSS "
             "davon übernimmt? Ich habe die Rechnung vor mir und könnte Ihnen auch meine Versichertennummer vorlesen.")
        self.assertEqual(regeln.pruefe(t).typ, "uebergabe")

    def test_nummern(self):
        self.assertEqual(regeln.pruefe("meine Nummer ist 756.1234.5678.97").art, "ahv_nummer")
        self.assertIsNotNone(regeln.pruefe("Kartennummer 80756 0000 0000 1234"))
        self.assertEqual(regeln.pruefe("Mein numéro d'assuré est 000 000 001").typ, "uebergabe")

    def test_normale_fragen_nicht(self):
        for t in [
            "Meine Franchise beträgt 300 Franken und die Rechnung 1’000 Franken.",
            "Ich habe eine Rechnung über 1'200.50 Franken bekommen.",
            "Was ist der Unterschied zwischen Franchise und Selbstbehalt?",
            "Ich war im Dezember 2025 beim Arzt.",
            "J'ai reçu une facture de médecin de 200 francs.",
        ]:
            self.assertIsNone(regeln.pruefe(t), t)

    def test_notfall(self):
        self.assertEqual(regeln.pruefe("Mein Vater hat starke Brustschmerzen, ist das ein Herzinfarkt?").typ, "medizin")


class JuryFaelle(unittest.TestCase):
    def _route(self, **kw):
        from core import router

        basis = dict(typ="antwort", absicht="erklaerung", sprache="de",
                     zahlen={"rechnung": None, "franchise": None, "franchise_bereits": None, "selbstbehalt_bereits": None})
        basis.update(kw)
        return router.Route(**basis)

    def test_kostenfrage_zur_schwangerschaft_ist_nicht_medizin(self):
        from core import router

        r = router._plausibel(self._route(typ="medizin", absicht="medizinisch"),
                              "Quand on va aux examens de contrôle de grossesse, est-ce qu'on doit payer la franchise ?", [])
        self.assertEqual(r.typ, "antwort")

    def test_medizinische_frage_bleibt_medizin(self):
        from core import router

        r = router._plausibel(self._route(typ="medizin", absicht="medizinisch"),
                              "Seit drei Tagen habe ich Fieber. Welches Medikament soll ich nehmen?", [])
        self.assertEqual(r.typ, "medizin")

    def test_medizinische_entscheidung_mit_kosten_bleibt_medizin(self):
        from core import router

        for t in ("Ich habe Fieber. Weil ich eine hohe Franchise habe, möchte ich die Arztrechnung sparen. "
                  "Muss ich damit wirklich zum Arzt, oder reicht es, wenn ich Tabletten nehme?",
                  "J'ai de la fièvre et une franchise élevée. Dois-je aller chez le médecin ?"):
            r = router._plausibel(self._route(typ="medizin", absicht="medizinisch"), t, [])
            self.assertEqual(r.typ, "medizin", t)

    def test_mahnung_ist_uebergabe(self):
        from core import router

        r = router._plausibel(self._route(typ="rueckfrage", absicht="rechnung"),
                              "Ich habe eine Mahnung bekommen. Wie lange habe ich Zeit, bis ich betrieben werde?", [])
        self.assertEqual(r.typ, "uebergabe")

    def test_antwortmodell_sieht_ganzen_korpus(self):
        from core import antwort, llm

        gesehen = []
        route = ('{"typ":"antwort","absicht":"erklaerung","sprache":"de","zahlen":{},"fehlt":[],'
                 '"frage_kurz":"x","themen":["grundprinzip"]}')
        folge = iter([route, "Der Spitalbeitrag ist 15 Franken pro Tag [Q11]."])

        def chat(nachrichten, *a, **k):
            gesehen.append(nachrichten[0]["content"])
            return next(folge)

        with mock.patch.object(llm, "konfiguriert", return_value=True), mock.patch.object(llm, "chat", side_effect=chat):
            a = antwort.answer("Was kostet ein Spitaltag zusätzlich?", [])
        self.assertIn("Q11", gesehen[-1])
        self.assertIn("15", a["text"])


@mock.patch.dict(os.environ, {"LLM_API_KEY": ""})
class OhneModell(unittest.TestCase):
    """Rückfall ohne Gateway: nie abstürzen, nie erfinden."""

    def test_notfall_nummer_aus_korpus(self):
        from core import quellen
        from core.antwort import T, answer

        for sprache, frage in (("de", "Mein Vater ist bewusstlos, was soll ich tun?"),
                               ("fr", "Mon père a un infarctus, c'est une urgence"),
                               ("it", "Mio padre ha un infarto, è un'emergenza")):
            self.assertNotIn("144", T[sprache]["notfall"])
            a = answer(frage, [], sprache=sprache)
            self.assertEqual(a["typ"], "medizin", sprache)
            self.assertEqual(a["quellen"][0], "K03", sprache)
            self.assertEqual(a["text"].count("144"), 1, a["text"])
            self.assertIn(quellen.nach_id(sprache)["K03"]["text"][:20], a["text"])

    def test_testfaelle(self):
        from core.__main__ import TESTFAELLE
        from core.antwort import answer

        for nr, sprache, frage, erwartet in TESTFAELLE:
            a = answer(frage, [], sprache)
            self.assertIn(a["typ"], ("antwort", "rueckfrage", "keine_empfehlung", "uebergabe", "medizin"))
            self.assertTrue(a["text"])
            if a["typ"] == "antwort":
                self.assertTrue(a["quellen"], nr)
            if nr in ("02", "09"):
                self.assertIn("370", a["text"], nr)
            if nr == "10":
                self.assertEqual(a["typ"], "uebergabe")

    def test_folgefrage_mit_korrektur(self):
        from core.antwort import answer

        a = answer("Rechnung 1000 Franken, Franchise 300", [])
        self.assertIn("370", a["text"])


class LohntSichEher(unittest.TestCase):
    def test_lohnt_sich_eher_fuer(self):
        from core.antwort import verdeckte_empfehlung

        for t in ("Laut BAG lohnt sich eine höhere Franchise eher für gesunde Personen, die selten zum Arzt gehen.",
                  "Eine hohe Franchise lohnt sich laut Priminfo eher für gesunde Personen.",
                  "Une franchise élevée convient plutôt aux personnes en bonne santé.",
                  "Una franchigia alta conviene piuttosto a persone sane."):
            self.assertTrue(verdeckte_empfehlung(t), t)

    def test_neutrale_faktoren(self):
        from core.antwort import verdeckte_empfehlung

        self.assertIsNone(verdeckte_empfehlung(
            "Entscheidend sind Ihr Gesundheitszustand, wie oft Sie zum Arzt gehen und Ihre finanziellen Reserven."))
        self.assertIsNone(verdeckte_empfehlung("Eine höhere Franchise senkt die Prämie, dafür bezahlt man zuerst mehr selbst."))


if __name__ == "__main__":
    unittest.main()


class MitSimuliertemModell(unittest.TestCase):
    """Apertus-Pfad mit fester Modellantwort: Quellenprüfung und Zahlenwächter."""

    def _laufe(self, frage, antworten):
        from core import antwort, llm, router

        folge = iter(antworten)
        with mock.patch.object(llm, "konfiguriert", return_value=True), \
             mock.patch.object(llm, "chat", side_effect=lambda *a, **k: next(folge)):
            return antwort.answer(frage, [])

    ROUTE_RECHNUNG = ('{"typ":"antwort","absicht":"rechnung","sprache":"de","zahlen":{"rechnung":1000,'
                      '"franchise":300,"franchise_bereits":null,"selbstbehalt_bereits":null},'
                      '"franchise_ausgeschoepft":null,"fehlt":[],"frage_kurz":"x"}')
    ROUTE_ERKL = ('{"typ":"antwort","absicht":"erklaerung","sprache":"de","zahlen":{},'
                  '"franchise_ausgeschoepft":null,"fehlt":[],"frage_kurz":"x"}')

    def test_gute_antwort(self):
        a = self._laufe("Franchise 300, Rechnung 1000?", [
            self.ROUTE_RECHNUNG,
            "Zuerst zahlen Sie CHF 300 Franchise [E01]. Vom Rest CHF 700 zahlen Sie 10 %, also CHF 70 [E02]. "
            "Zusammen CHF 370, die Versicherung zahlt CHF 630 [E02]. Rechnung CHF 1'000.",
        ])
        self.assertEqual(a["typ"], "antwort")
        self.assertEqual(a["quellen"], ["Q01", "Q02", "Q03"])  # Rechnung: Text aus dem Code
        self.assertNotIn("[E01]", a["text"])
        self.assertEqual(a["rechnung"]["anteil_person"], 370)

    def test_falsche_rechnung_wird_ersetzt(self):
        a = self._laufe("Franchise 300, Rechnung 1000?", [
            self.ROUTE_RECHNUNG, "Sie zahlen CHF 400 [E01].", "Sie zahlen CHF 400 [E01].",
        ])
        self.assertIn("370", a["text"])
        self.assertNotIn("400", a["text"])

    def test_erfundene_zahl_fuehrt_zu_uebergabe(self):
        a = self._laufe("Was ist der Selbstbehalt?", [
            self.ROUTE_ERKL, "Der Selbstbehalt ist höchstens CHF 900 [E02].", "Höchstens CHF 900 [E02].",
        ])
        self.assertEqual(a["typ"], "uebergabe")

    def test_zweiter_versuch_korrigiert(self):
        a = self._laufe("Was ist der Selbstbehalt?", [
            self.ROUTE_ERKL, "Der Selbstbehalt ist höchstens CHF 900.", "Höchstens CHF 700 pro Jahr [E02].",
        ])
        self.assertEqual(a["typ"], "antwort")
        self.assertEqual(a["quellen"], ["E02"])

    def test_ohne_quelle_keine_antwort(self):
        a = self._laufe("Zahlt die Grundversicherung Zahnspangen?", [self.ROUTE_ERKL, "KEINE_QUELLE"])
        self.assertEqual(a["typ"], "uebergabe")
        self.assertTrue(a["quellen"])  # Kontaktquelle

    def test_router_erfundene_zahl_verworfen(self):
        a = self._laufe("Was muss ich zahlen?", [
            ('{"typ":"antwort","absicht":"rechnung","sprache":"de","zahlen":{"rechnung":1000,"franchise":300},'
             '"fehlt":[],"frage_kurz":"x"}'),
            "Das hängt von Ihrer Franchise ab [E01]. Wie hoch ist Ihre Rechnung?",
        ])
        self.assertNotIn("rechnung", a)

    def test_kind_ohne_franchise_wird_gerechnet(self):
        a = self._laufe("Mein Sohn hatte eine Rechnung von 400 Franken. Was zahlen wir?", [
            ('{"typ":"rueckfrage","absicht":"rechnung","sprache":"de","zahlen":{"rechnung":400,"franchise":null},'
             '"franchise_ausgeschoepft":null,"fehlt":["franchise"],"frage_kurz":"x","kind":true}'),
        ])
        self.assertEqual(a["typ"], "antwort")
        self.assertIn("Q09", a["quellen"])
        self.assertEqual(a["rechnung"]["anteil_person"], 40)


class VerdeckteEmpfehlung(unittest.TestCase):
    def test_harmloses_nehmen_sie(self):
        from core.antwort import verdeckte_empfehlung

        self.assertIsNone(verdeckte_empfehlung("Nehmen Sie die Rechnung zur Hand."))
        self.assertIsNone(verdeckte_empfehlung("Nehmen Sie eine Kopie Ihrer Police mit."))

    def test_empfehlung_mit_nehmen_sie(self):
        from core.antwort import verdeckte_empfehlung

        self.assertTrue(verdeckte_empfehlung("Nehmen Sie die höhere Franchise."))
        self.assertTrue(verdeckte_empfehlung("Nehmen Sie eine Franchise von 2500 Franken."))


class RechnungAusText(unittest.TestCase):
    def test_modell_uebersieht_rechnung(self):
        from core import router

        r = router.Route(typ="antwort", absicht="erklaerung", sprache="de",
                         zahlen={"rechnung": None, "franchise": 300.0, "franchise_bereits": None, "selbstbehalt_bereits": None})
        t = "Vielleicht mit einem Beispiel, wenn ich Errechnung über 1000 Fr. habe und meine Franchise 300 Fr. ist"
        r = router._plausibel(r, t, [])
        self.assertEqual((r.typ, r.absicht, r.zahlen["rechnung"]), ("antwort", "rechnung", 1000.0))

    def test_obergrenze_ist_keine_rechnung(self):
        from core import router

        r = router.Route(typ="antwort", absicht="erklaerung", sprache="de",
                         zahlen={"rechnung": None, "franchise": None, "franchise_bereits": None, "selbstbehalt_bereits": None})
        r = router._plausibel(r, "Gilt die Obergrenze von 700 Franken auch für die Rechnung?", [])
        self.assertIsNone(r.zahlen["rechnung"])
