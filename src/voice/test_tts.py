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
