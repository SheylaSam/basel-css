import unittest

from voice.omni_tts import saetze, zum_sprechen


class SaetzeTest(unittest.TestCase):
    def test_teilt_an_satzenden(self):
        text = ("Zuerst zahlen Sie 300 Franken selbst, das ist Ihre Franchise. "
                "Vom Rest zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken.")
        self.assertEqual(len(saetze(text)), 2)

    def test_nicht_nach_abkuerzungen(self):
        text = "Das gilt ab der 13. Schwangerschaftswoche, siehe Art. 29 Abs. 2 KVG, z. B. für Kontrollen."
        self.assertEqual(saetze(text), [text])

    def test_kurze_stuecke_haengen_am_naechsten_satz(self):
        self.assertEqual(saetze("Grüezi. Wie kann ich Ihnen bei Ihrer Rechnung helfen?"),
                         ["Grüezi. Wie kann ich Ihnen bei Ihrer Rechnung helfen?"])

    def test_leer(self):
        self.assertEqual(saetze("   "), [])


class ZumSprechenTest(unittest.TestCase):
    def test_franchise_deutsch(self):
        self.assertIn("Fransch-iese", zum_sprechen("Ihre Franchise beträgt CHF 300.", "de"))

    def test_franchise_franzoesisch_bleibt(self):
        self.assertIn("franchise", zum_sprechen("Votre franchise est de CHF 300.", "fr"))

    def test_betrag_und_prozent_franzoesisch(self):
        self.assertEqual(zum_sprechen("CHF 1'200 et 10 %", "fr"), "1200 francs et 10 pour cent")

    def test_rappen_italienisch(self):
        self.assertEqual(zum_sprechen("CHF 54.10", "it"), "54 franchi 10")

    def test_webadresse_italienisch(self):
        self.assertEqual(zum_sprechen("priminfo.admin.ch", "it"), "priminfo punto admin punto ch")

    def test_telefon_ziffernweise(self):
        self.assertEqual(zum_sprechen("0844 277 277", "fr"), "0 8 4 4, 2 7 7, 2 7 7")


if __name__ == "__main__":
    unittest.main()
