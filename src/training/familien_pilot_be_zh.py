"""Bern (Höflichkeitsform «Dir») und Zürich («Si») für die 20 Pilot-Familien aus familien_pilot.py.

Von Claude geschrieben am 5.12.2026, ungeprüft. Prüfen: Bern Josip, Zürich Sheyla.
Formen angelehnt an die Sätze in src/core/dialekt_saetze.json (Sheyla, Josip).
"""

ERGAENZUNG = {
    "css_0001": {
        "frage": {"bern": "Ähm, churzi Frag: Faht d Franchise am erschte Januar eigentlech wider bi nüt a?",
                  "zuerich": "Ähm, churzi Frag: Fangt d Franchise am erschte Januar eigentli wieder bi null aa?"},
        "antwort": {"bern": "Ja. D Franchise gilt pro Kaländerjahr u faht am erschte Januar nöi a. Was Dir im aute Jahr zahlt heit, zeut im nöie Jahr nümm.",
                    "zuerich": "Ja. D Franchise gilt pro Kaländerjahr und fangt am erschte Januar neu aa. Was Si im alte Jahr zahlt händ, zellt im neue Jahr nümme."},
    },
    "css_0002": {
        "frage": {"bern": "Grüessech. Wenn i bi dr Franchise nie öppis usgwäut ha, wie höch isch si de?",
                  "zuerich": "Grüezi. Wänn ich bi de Franchise nie öppis usgwählt han, wie höch isch si dänn?"},
        "antwort": {"bern": "De heit Dir d ordentlechi Franchise vo 300 Franke pro Kaländerjahr. Süsch chöi Erwachseni 500, 1000, 1500, 2000 oder 2500 Franke wähle.",
                    "zuerich": "Dänn händ Si d ordentlichi Franchise vo 300 Franke pro Kaländerjahr. Susch chönd Erwachseni 500, 1000, 1500, 2000 oder 2500 Franke wähle."},
    },
    "css_0003": {
        "frage": {"bern": "Mini Tochter isch zwöufi. Chan i für se o e Franchise wähle, dass d Prämie abe geit? Oder geit das bi Ching gar nid?",
                  "zuerich": "Mini Tochter isch zwölfi. Chan ich für sie au e Franchise wähle, dass d Prämie abegaht? Oder gaht das bi Chind gar nöd?"},
        "antwort": {"bern": "Momou, das geit. Für Ching wird ordentlech ke Franchise verlangt, wähle chöit Dir 100 bis 600 Franke. E höcheri Franchise macht d Prämie günstiger, derfür zahlet Dir bi nere Behandlig zersch meh säuber.",
                    "zuerich": "Momol, das gaht. Für Chind wird ordentlich kei Franchise verlangt, wähle chönd Si 100 bis 600 Franke. E höcheri Franchise macht d Prämie günstiger, defür zahled Si bi ere Behandlig zerscht meh sälber."},
    },
    "css_0004": {
        "frage": {"bern": "Auso, mir hei drü Ching, aui bi dr glyche Chrankekasse. Zahle mir de dr Selbstbehaut drümau? Das wär ja zimli viu.",
                  "zuerich": "Also, mir händ drü Chind, alli bi de gliiche Chrankekasse. Zahled mir dänn de Selbstbehalt drüümal? Das wär ja zimli vill."},
        "antwort": {"bern": "Nid unbegränzt. Si mehreri Ching vo nere Familie bim glyche Versicherer, zahle si zäme höchstens d Franchise u dr Höchstbetrag vom Selbstbehalt vo nere erwachsene Person. Pro Ching ligt dr Selbstbehalt bi höchstens 350 Franke im Jahr.",
                    "zuerich": "Nöd unbegränzt. Sind mehreri Chind vo ere Familie bim gliiche Versicherer, zahled si zäme höchschtens d Franchise und de Höchschtbetrag vom Selbstbehalt vo ere erwachsene Person. Pro Chind liit de Selbstbehalt bi höchschtens 350 Franke im Jahr."},
    },
    "css_0005": {
        "frage": {"bern": "I mues nächscht Monet für es paar Täg is Spitau. Zeut dr Spitaubytrag pro Tag eigentlech o zum Höchstbetrag vo 700 Franke Selbstbehaut?",
                  "zuerich": "Ich muess nächscht Monet für es paar Täg is Spital. Zellt de Spitalbiitrag pro Tag eigentli au zum Höchschtbetrag vo 700 Franke Selbstbehalt?"},
        "antwort": {"bern": "Nei. Dr Spitaubytrag vo 15 Franke pro Tag wird nid a Höchstbetrag vom Selbstbehaut aagrechnet. Er chunnt zur Franchise u zum Selbstbehaut derzue.",
                    "zuerich": "Nei. De Spitalbiitrag vo 15 Franke pro Tag wird nöd a Höchschtbetrag vom Selbstbehalt aagrächnet. Er chunt zur Franchise und zum Selbstbehalt dezue."},
    },
    "css_0006": {
        "frage": {"bern": "I überchume im März mys Baby. Mues i für d Geburt u d Wuche drnache Franchise u Selbstbehaut zahle?",
                  "zuerich": "Ich überchum im März mis Baby. Muess ich für d Geburt und d Wuche dänach Franchise und Selbstbehalt zahle?"},
        "antwort": {"bern": "Nei. Während dr Geburt u bis acht Wuche drnache darf dr Versicherer für die Leischtige ke Koschtebeteiligung verlange. Dr Spitaubytrag zahlet Dir i däm Fau o nid.",
                    "zuerich": "Nei. Während de Geburt und bis acht Wuche dänach darf de Versicherer für die Leischtige kei Chostebeteiligung verlange. De Spitalbiitrag zahled Si i dem Fall au nöd."},
    },
    "css_0007": {
        "frage": {"bern": "I ha Physio vo Mitti Dezämber bis Änds Januar. Cha das sy, dass i drwäge zwöimau Franchise zahle?",
                  "zuerich": "Ich han Physio vo Mitti Dezämber bis Änds Januar. Chas sii, dass ich dewäge zweimal Franchise zahle?"},
        "antwort": {"bern": "Ja, das cha sy. E Behandlig zeut zum Kaländerjahr, wo si gmacht worde isch, u d Franchise faht am erschte Januar nöi a. E Behandlig über e Jahreswächsu cha d Franchise drum zwöimau hindereinander uslöse.",
                    "zuerich": "Ja, das cha sii. E Behandlig zellt zum Kaländerjahr, wo sie gmacht worde isch, und d Franchise fangt am erschte Januar neu aa. E Behandlig über de Jahreswächsel cha d Franchise drum zweimal hinderenand uslöse."},
    },
    "css_0008": {
        "frage": {"bern": "Wenn i bi dr CSS aalüte u mi medizinisch la berate, choschtet mi das öppis?",
                  "zuerich": "Wänn ich bi de CSS aalüüte und mich medizinisch la berate, chostet mich das öppis?"},
        "antwort": {"bern": "D telefonischi Erschtberatig dür medizinischi Fachpersone isch für CSS-Versicherti gratis. E ärztlechi Beratig am Telefon, Rezäpt u Arbeitsunfähigkeitszügnis wärde aber wie ne Praxisbsuech abgrechnet, auso mit Franchise u Selbstbehaut.",
                    "zuerich": "D telefonischi Erschtberatig dur medizinischi Fachpersone isch für CSS-Versicherti gratis. E ärztlichi Beratig am Telefon, Rezäpt und Arbetsunfähigkeitszügnis wärded aber wie en Praxisbsuech abgrächnet, also mit Franchise und Selbstbehalt."},
    },
    "css_0009": {
        "frage": {"bern": "I wott dr Franchiserächner vom Bund usprobiere. Was mues i da aues aagä?",
                  "zuerich": "Ich wott de Franchiserächner vom Bund usprobiere. Was muess ich da alles aagää?"},
        "antwort": {"bern": "Dir gät Wohnort oder Poschtleitzahl, Geburtsjahr, Chrankekasse u Versicherigsmodäu a. Derzue, öb d Person es Ching isch u öb si d Unfaudeckig bruucht. Dr Rächner verglycht de di gsamte Choschte pro Jahr für jedi Franchise.",
                    "zuerich": "Si gänd Wohnort oder Poschtleitzahl, Geburtsjahr, Chrankekasse und Versicherigsmodell aa. Dezue, öb d Person es Chind isch und öb sie d Unfalldeckig bruucht. De Rächner vergliicht dänn d gsamte Choste pro Jahr für jedi Franchise."},
    },
    "css_0010": {
        "frage": {"bern": "Gilt d Franchise eigentlech nume bim Huusarzt, oder o wenn i im Spitau lige?",
                  "zuerich": "Gilt d Franchise eigentli nume bim Huusarzt, oder au wänn ich im Spital liege?"},
        "antwort": {"bern": "Franchise u Selbstbehaut gäute für ambulanti u für stationäri Behandlige, solang si im Kaländerjahr no nid usgschöpft sy. Im Spitau chunnt zuesätzlech dr Spitaubytrag vo 15 Franke pro Tag derzue.",
                    "zuerich": "Franchise und Selbstbehalt gälted für ambulanti und für stationäri Behandlige, solang sie im Kaländerjahr no nöd usgschöpft sind. Im Spital chunt zuesätzlich de Spitalbiitrag vo 15 Franke pro Tag dezue."},
    },
    "css_0011": {
        "frage": {"bern": "I bi im Modäu Multimed versicheret. Gilt bi mir o d Gränze vo 700 Franke bim Selbstbehaut?",
                  "zuerich": "Ich bin im Modell Multimed versicheret. Gilt bi mir au d Gränze vo 700 Franke bim Selbstbehalt?"},
        "antwort": {"bern": "Im CSS-Modäu Multimed ligt dr Höchstbetrag vom Selbstbehaut bi 400 Franke pro Kaländerjahr, nid bi 700 Franke. D Jahresübersicht im myCSS zeigt aui Abrechnige.",
                    "zuerich": "Im CSS-Modell Multimed liit de Höchschtbetrag vom Selbstbehalt bi 400 Franke pro Kaländerjahr, nöd bi 700 Franke. D Jahresübersicht im myCSS zeigt alli Abrächnige."},
    },
    "css_0012": {
        "frage": {"bern": "I ha d Franchise vo 1000 Franke gwäut, u 600 dervo sy scho zahlt, ähm, nei, aagrechnet. Dr Huusarzt verlangt jitz 900 Franke. Wele Teil dervo geit uf mi?",
                  "zuerich": "Ich han d Franchise vo 1000 Franke gwählt, und 600 devo sind scho zahlt, ähm, nei, aagrächnet. De Huusarzt verlangt jetzt 900 Franke. Weli Teil devo gaht uf mini Chöste?"},
        "antwort": {"bern": "Zersch zahlet Dir di restleche 400 Franke vo Öiere Franchise. Vo de übrige 500 Franke zahlet Dir 10 Prozänt Selbstbehaut, auso 50 Franke. Zäme sy das 450 Franke, d Versicherig übernimmt 450 Franke.",
                    "zuerich": "Zerscht zahled Si di restliche 400 Franke vo Ihrere Franchise. Vo de übrige 500 Franke zahled Si 10 Prozänt Selbstbehalt, also 50 Franke. Zäme sind das 450 Franke, d Versicherig übernimmt 450 Franke."},
    },
    "css_0013": {
        "frage": {"bern": "Bi mir isch d Franchise für das Jahr düre, u Selbstbehaut ha n i o scho 650 Franke hinger mir. Jitz ligt no ne Physio-Rächnig vo 1200 Franke da. Mues i dervo wider zäh Prozänt zahle?",
                  "zuerich": "Bi mir isch d Franchise für das Jahr dure, und Selbstbehalt han ich au scho 650 Franke hinder mir. Jetzt liit no e Physio-Rächnig vo 1200 Franke da. Muess ich devo wieder zäh Prozänt zahle?"},
        "antwort": {"bern": "Zäh Prozänt vo 1200 Franke wäre 120 Franke. Dr Selbstbehaut isch aber uf 700 Franke pro Jahr begränzt, bis dert fähle Öich nume no 50 Franke. Dir zahlet auso 50 Franke, d Versicherig übernimmt 1150 Franke.",
                    "zuerich": "Zäh Prozänt vo 1200 Franke wäred 120 Franke. De Selbstbehalt isch aber uf 700 Franke pro Jahr begränzt, bis det fähled Ihne nur no 50 Franke. Si zahled also 50 Franke, d Versicherig übernimmt 1150 Franke."},
    },
    "css_0014": {
        "frage": {"bern": "Uf mynere Leischtigsabrechnig steit Koschtebeteiligung. Was isch das genau?",
                  "zuerich": "Uf minere Leischtigsabrächnig staht Chostebeteiligung. Was isch das genau?"},
        "antwort": {"bern": "D Koschtebeteiligung isch das, wo Dir säuber traget: d Franchise u dr Selbstbehaut zäme. D Leischtigsabrechnig zeigt, was Dir zahlet, was d CSS übernimmt u weli Choschte nid versicheret sy. Im myCSS gseht Dir d Abrechnige vo de letschte füf Jahr.",
                    "zuerich": "D Chostebeteiligung isch das, wo Si sälber träged: d Franchise und de Selbstbehalt zäme. D Leischtigsabrächnig zeigt, was Si zahled, was d CSS übernimmt und weli Choste nöd versicheret sind. Im myCSS gsehnd Si d Abrächnige vo de letschte füf Jahr."},
    },
    "css_0015": {
        "frage": {"bern": "Cha n i d Chrankekasse eigentlech o mitts im Jahr wächsle, oder nume uf Nöijahr?",
                  "zuerich": "Chan ich d Chrankekasse eigentli au mitts im Jahr wächsle, oder nur uf Neujahr?"},
        "antwort": {"bern": "Grundsätzlech chöit Dir mit ere Kündigungsfrischt vo drei Mönet uf ds Änd vomne Kaländersemeschter wächsle. Heit Dir e wählbari Franchise, geit dr Wächsu zumne angere Versicherer nume uf ds Änd vomne Kaländerjahr.",
                    "zuerich": "Grundsätzlich chönd Si mit ere Kündigungsfrischt vo drei Mönet uf s Änd vomene Kaländersemeschter wächsle. Händ Si e wählbari Franchise, gaht de Wächsel zumene andere Versicherer nur uf s Änd vomene Kaländerjahr."},
    },
    "css_0016": {
        "frage": {"bern": "Hiuf, mys Mami isch umgheit u reagiert nümm! Zahlt d Kasse dr Chrankewage?",
                  "zuerich": "Hilfe, mis Mami isch umkippt und reagiert nümme! Zahlt d Kasse de Chrankewage?"},
        "antwort": {"bern": "Lütet jitz sofort em Sanitätsnotruef 144 a, er isch rund um d Uhr erreichbar. D Koschtefrag kläre mir speter, dä Assistänt ersetzt dr Notruef nid.",
                    "zuerich": "Lüüted Si jetzt sofort em Sanitätsnotruef 144 aa, er isch rund um d Uhr erreichbar. D Chostefrag kläred mir spöter, dä Assistänt ersetzt de Notruef nöd."},
    },
    "css_0017": {
        "frage": {"bern": "Mys Mami nimmt regumässig Medikamänt. Weli Franchise söu si de näh?",
                  "zuerich": "Mis Mami nimmt regelmässig Medikamänt. Weli Franchise sött sie dänn neh?"},
        "antwort": {"bern": "E persönlechi Empfählig darf i nid gä. Entscheidend sy lut Priminfo dr Gsundheitszuestand, wie viu Behandlige me bruucht, u d finanzielle Reserve. Dr Franchiserächner vom Bund verglycht d Gsamtchoschte pro Jahr für jedi Franchise.",
                    "zuerich": "E persönlichi Empfählig darf ich nöd gää. Entscheidend sind laut Priminfo de Gsundheitszuestand, wie vill Behandlige mer bruucht, und d finanzielle Reserve. De Franchiserächner vom Bund vergliicht d Gsamtchoste pro Jahr für jedi Franchise."},
    },
    "css_0018": {
        "frage": {"bern": "I bi züglet. Chöit Dir bitte grad mini nöii Adrässe ytrage?",
                  "zuerich": "Ich bin zügled. Chönd Si bitte grad mini neui Adrässe iitrage?"},
        "antwort": {"bern": "Das chan i nid, i bi ne KI-Assistänt u ha ke Zuegriff uf Öie Vertrag. Bitte säget mir keni persönleche Date. Für Vertragsänderige hiuft Öich ds Kundenservice-Center wyter, Mänti bis Fritig vo 8 bis 18 Uhr under 0844 277 277, oder online über myCSS.",
                    "zuerich": "Das chan ich nöd, ich bin en KI-Assistänt und han kein Zuegriff uf Ihre Vertrag. Bitte säged Si mir kei persönlichi Date. Für Vertragsänderige hilft Ihne s Kundenservice-Center wiiter, Mäntig bis Friitig vo 8 bis 18 Uhr under 0844 277 277, oder online über myCSS."},
    },
    "css_0019": {
        "frage": {"bern": "Zahlt mir d Grundversicherig eigentlech e nöii Brüue?",
                  "zuerich": "Zahlt mir d Grundversicherig eigentli e neui Brille?"},
        "antwort": {"bern": "Derzue ha n i i mine Quelle keni Aagabe, u i wott Öich nüt Fautsches säge. Ds Kundenservice-Center hiuft Öich wyter, Mänti bis Fritig vo 8 bis 18 Uhr under 0844 277 277.",
                    "zuerich": "Dezue han ich i mine Quälle kei Aagabe, und ich wott Ihne nüüt Falsches säge. S Kundenservice-Center hilft Ihne wiiter, Mäntig bis Friitig vo 8 bis 18 Uhr under 0844 277 277."},
    },
    "css_0020": {
        "frage": {"bern": "Mys Ching het sit geschter e rote Usschlag am Buuch. Mues i dermit zum Chinderarzt?",
                  "zuerich": "Mis Chind hät sit geschter en rote Usschlag am Buuch. Muess ich dämit zum Chinderarzt?"},
        "antwort": {"bern": "Das chan i medizinisch nid beurteile. Fachpersone vo dr CSS berate Öich rund um d Uhr am Telefon under 058 277 77 77. Wenn s läbesbedrohlech usgseht, wählet sofort dr Notruef 144.",
                    "zuerich": "Das chan ich medizinisch nöd beurteile. Fachpersone vo de CSS berated Si rund um d Uhr am Telefon under 058 277 77 77. Wänn s läbesbedrohlich usgseht, wähled Si sofort de Notruef 144."},
    },
}
