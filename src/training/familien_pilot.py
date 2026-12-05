"""Pilot: 20 semantische Fragenfamilien in Hochdeutsch (de), Baseldeutsch (basel), Aargauerdeutsch (aargau).

Geschrieben am 5.12.2026 nach Josips Datensatz-Prompt (Weg A, docs/stand.md), Variante 3.
- Jede Antwort stützt sich nur auf die Abschnitte in `quellen`; Beträge aus Rechenfällen sind mit
  core.rechnung.berechne nachgerechnet (css_dataset.py prüft das).
- Die 81 Evaluationsfragen und die zehn CSS-Aufnahmen sind weder Vorlage noch Trainingsmaterial.
  Die Themen überschneiden sich, weil der Korpus klein ist; die Situationen sind andere.
  css_dataset.py prüft die Überschneidung (quality/leakage_report.json).
- Dialekttexte: von Claude geschrieben, Basel nach den von Andrea korrigierten Formen
  («Frangge», «Joor», «ibernimmt», «nit», «kai»). Niemand hat sie bisher muttersprachlich
  geprüft (dialect_verified: false). Aargau spricht niemand im Team.
"""

FAMILIEN = [
    {
        "id": "css_0001", "topic": "calendar_year", "difficulty": "easy", "style": "short_direct",
        "quellen": ["E02"],
        "frage": {
            "de": "Ähm, kurze Frage: Fängt die Franchise am 1. Januar eigentlich wieder bei null an?",
            "basel": "Ähm, kurzi Frog: Fangt d Franchise am erschte Januar eigentlig wider bi null aa?",
            "aargau": "Ähm, churzi Frog: Fangt d Franchise am erschte Januar eigentli wieder bi null a?",
        },
        "antwort": {
            "de": "Ja. Die Franchise gilt pro Kalenderjahr und beginnt am 1. Januar neu. Was Sie im alten Jahr bezahlt haben, zählt im neuen Jahr nicht mehr.",
            "basel": "Jo. D Franchise gilt pro Kalenderjoor und fangt am erschte Januar neu aa. Was Si im alte Joor zahlt hän, zellt im neie Joor nimm.",
            "aargau": "Ja. D Franchise gilt pro Kaländerjohr und fangt am erschte Januar neu a. Was Si im alte Johr zahlt händ, zellt im neue Johr nümm.",
        },
    },
    {
        "id": "css_0002", "topic": "ordinary_franchise", "difficulty": "easy", "style": "polite",
        "quellen": ["Q02", "Q05"],
        "frage": {
            "de": "Guten Tag. Wenn ich bei der Franchise nie etwas ausgewählt habe, wie hoch ist sie dann?",
            "basel": "Guete Daag. Wenn i bi dr Franchise nie öbbis uusgwäält ha, wie hooch isch si denn?",
            "aargau": "Grüezi. Wenn ich bi de Franchise nie öppis usgwählt ha, wie höch isch si denn?",
        },
        "antwort": {
            "de": "Dann haben Sie die ordentliche Franchise von 300 Franken pro Kalenderjahr. Wählbar sind für Erwachsene sonst 500, 1000, 1500, 2000 oder 2500 Franken.",
            "basel": "Denn hän Si d ordentligi Franchise vo 300 Frangge pro Kalenderjoor. Sunscht kenne Erwachseni 500, 1000, 1500, 2000 oder 2500 Frangge wääle.",
            "aargau": "Denn händ Si d ordentlichi Franchise vo 300 Franke pro Kaländerjohr. Susch chönd Erwachseni 500, 1000, 1500, 2000 oder 2500 Franke wähle.",
        },
    },
    {
        "id": "css_0003", "topic": "children_costs", "difficulty": "medium", "style": "uncertain",
        "quellen": ["Q09", "Q05", "E04"],
        "frage": {
            "de": "Meine Tochter ist zwölf. Kann ich für sie auch eine Franchise wählen, damit die Prämie sinkt? Oder geht das bei Kindern gar nicht?",
            "basel": "Mi Dochter isch zwölfi. Kaa n i für si au e Franchise wääle, dass d Prämie aabegoot? Oder goot das bi Kinder gar nit?",
            "aargau": "Mini Tochter isch zwölfi. Cha n ich für si au e Franchise wähle, dass d Prämie abegoht? Oder goht das bi Chind gar ned?",
        },
        "antwort": {
            "de": "Doch, das geht. Für Kinder wird ordentlich keine Franchise erhoben, wählbar sind 100 bis 600 Franken. Eine höhere Franchise senkt die Prämie, dafür bezahlen Sie bei einer Behandlung zuerst mehr selbst.",
            "basel": "Doch, das goot. Für Kinder wird ordentlig kai Franchise verlangt, wääle kenne Si 100 bis 600 Frangge. E hööcheri Franchise macht d Prämie billiger, drfür zahle Si bi ere Behandlig zerscht meh sälber.",
            "aargau": "Momol, das goht. Für Chind wird ordentli kei Franchise verlangt, wähle chönd Si 100 bis 600 Franke. E höcheri Franchise macht d Prämie günstiger, defür zahled Si bi ere Behandlig zersch meh sälber.",
        },
    },
    {
        "id": "css_0004", "topic": "multiple_children", "difficulty": "complex", "style": "confused",
        "quellen": ["Q09", "Q03"],
        "frage": {
            "de": "Also, wir haben drei Kinder, alle bei der gleichen Krankenkasse. Zahlen wir dann den Selbstbehalt dreimal? Das wäre ja ziemlich viel.",
            "basel": "Also, mir hän drei Kinder, alli bi dr glyyche Krankekasse. Zahle mir denn dr Selbstbehalt dreimol? Das wär jo zimmlig vyyl.",
            "aargau": "Also, mer händ drü Chind, alli bi de gliche Chrankekasse. Zahled mer denn de Selbstbehalt drümol? Das wär jo zimli vill.",
        },
        "antwort": {
            "de": "Nicht unbegrenzt. Sind mehrere Kinder einer Familie beim gleichen Versicherer, zahlen sie zusammen höchstens die Franchise und den Höchstbetrag des Selbstbehalts einer erwachsenen Person. Pro Kind liegt der Selbstbehalt bei höchstens 350 Franken im Jahr.",
            "basel": "Nit unbegränzt. Sin mehreri Kinder vo ere Familie bim glyyche Versicherer, zahle si zämme hööchschtens d Franchise und dr Hööchschtbetrag vom Selbstbehalt vo ere erwachsene Person. Pro Kind lyt dr Selbstbehalt bi hööchschtens 350 Frangge im Joor.",
            "aargau": "Ned unbegränzt. Sind mehreri Chind vo ere Familie bim gliche Versicherer, zahled si zäme höchschtens d Franchise und de Höchschtbetrag vom Selbstbehalt vo ere erwachsene Person. Pro Chind liit de Selbstbehalt bi höchschtens 350 Franke im Johr.",
        },
    },
    {
        "id": "css_0005", "topic": "hospital_costs", "difficulty": "medium", "style": "polite",
        "quellen": ["E10", "E14", "Q11"],
        "frage": {
            "de": "Ich muss nächsten Monat für ein paar Tage ins Spital. Zählt der Spitalbeitrag pro Tag eigentlich auch zum Höchstbetrag von 700 Franken Selbstbehalt?",
            "basel": "I muess nögschte Monet für e baar Dääg ins Spitaal. Zellt dr Spitalbytrag pro Daag eigentlig au zum Hööchschtbetrag vo 700 Frangge Selbstbehalt?",
            "aargau": "Ich mues nächscht Monet für es paar Täg is Spital. Zellt de Spitalbitrag pro Tag eigentli au zum Höchschtbetrag vo 700 Franke Selbstbehalt?",
        },
        "antwort": {
            "de": "Nein. Der Spitalbeitrag von 15 Franken pro Tag wird nicht an den Höchstbetrag des Selbstbehalts angerechnet. Er kommt zu Franchise und Selbstbehalt dazu.",
            "basel": "Nai. Dr Spitalbytrag vo 15 Frangge pro Daag wird nit an Hööchschtbetrag vom Selbstbehalt aagrächnet. Er kunnt zur Franchise und zum Selbstbehalt drzue.",
            "aargau": "Nei. De Spitalbitrag vo 15 Franke pro Tag wird ned a Höchschtbetrag vom Selbstbehalt aagrächnet. Er chunnt zur Franchise und zum Selbstbehalt dezue.",
        },
    },
    {
        "id": "css_0006", "topic": "maternity", "difficulty": "medium", "style": "conversational",
        "quellen": ["Q10", "Q11"],
        "frage": {
            "de": "Ich bekomme im März mein Baby. Muss ich für die Geburt und die Wochen danach Franchise und Selbstbehalt zahlen?",
            "basel": "I bikumm im Merz mi Baby. Muess i für d Geburt und d Wuche drnoo Franchise und Selbstbehalt zahle?",
            "aargau": "Ich überchume im März mis Baby. Mues ich für d Geburt und d Wuche dernoh Franchise und Selbstbehalt zahle?",
        },
        "antwort": {
            "de": "Nein. Während der Geburt und bis acht Wochen danach darf der Versicherer für diese Leistungen keine Kostenbeteiligung erheben. Den Spitalbeitrag zahlen Sie in diesem Fall ebenfalls nicht.",
            "basel": "Nai. Während dr Geburt und bis acht Wuche drnoo darf dr Versicherer für die Leischtige kai Koschtebeteiligung verlange. Dr Spitalbytrag zahle Si in däm Fall au nit.",
            "aargau": "Nei. Während de Geburt und bis acht Wuche dernoh darf de Versicherer für die Leischtige kei Choschtebeteiligung verlange. De Spitalbitrag zahled Si i dem Fall au ned.",
        },
    },
    {
        "id": "css_0007", "topic": "treatment_date", "difficulty": "complex", "style": "worried",
        "quellen": ["E02"],
        "frage": {
            "de": "Ich habe Physiotherapie von Mitte Dezember bis Ende Januar. Kann es sein, dass ich deswegen zweimal Franchise zahle?",
            "basel": "I ha Physio vo Mitti Dezämber bis Änds Januar. Kaa s sy, dass i drwäge zweimol Franchise zahl?",
            "aargau": "Ich ha Physio vo Mitti Dezämber bis Änds Januar. Cha s si, dass ich dewäge zweimol Franchise zahle?",
        },
        "antwort": {
            "de": "Ja, das kann sein. Eine Behandlung zählt zum Kalenderjahr, in dem sie stattgefunden hat, und die Franchise beginnt am 1. Januar neu. Eine Behandlung über den Jahreswechsel kann die Franchise deshalb zweimal hintereinander auslösen.",
            "basel": "Jo, das kaa sy. E Behandlig zellt zum Kalenderjoor, wo si gmacht worde isch, und d Franchise fangt am erschte Januar neu aa. E Behandlig iber dr Joorwächsel kaa d Franchise drum zweimol hindrenander uuslööse.",
            "aargau": "Ja, das cha si. E Behandlig zellt zum Kaländerjohr, wo si gmacht worde isch, und d Franchise fangt am erschte Januar neu a. E Behandlig über de Johreswächsel cha d Franchise drum zweimol hinderenand uslöse.",
        },
    },
    {
        "id": "css_0008", "topic": "telemedicine_billing", "difficulty": "medium", "style": "conversational",
        "quellen": ["K01"],
        "frage": {
            "de": "Wenn ich bei der CSS anrufe und mich medizinisch beraten lasse, kostet mich das etwas?",
            "basel": "Wenn i bi dr CSS aalüt und mi medizinisch loo beroote, koschtet mi das öbbis?",
            "aargau": "Wenn ich bi de CSS aalüüte und mich medizinisch lo berote, choschtet mich das öppis?",
        },
        "antwort": {
            "de": "Die telefonische Erstberatung durch medizinische Fachpersonen ist für CSS-Versicherte kostenlos. Eine ärztliche Beratung am Telefon, Rezepte und Arbeitsunfähigkeitszeugnisse werden aber wie ein Praxisbesuch abgerechnet, also mit Franchise und Selbstbehalt.",
            "basel": "D telefonischi Erschtberootig dur medizinischi Fachpersone isch für CSS-Versicherti gratis. E ärztligi Berootig am Telefon, Rezäpt und Arbetsunfähigkeitszügnis wärde aber wie ne Praxisbsuech abgrächnet, also mit Franchise und Selbstbehalt.",
            "aargau": "D telefonischi Erschtberatig dur medizinischi Fachpersone isch für CSS-Versicherti gratis. E ärztlichi Beratig am Telefon, Rezäpt und Arbetsunfähigkeitszügnis wärde aber wie en Praxisbsuech abgrächnet, also mit Franchise und Selbstbehalt.",
        },
    },
    {
        "id": "css_0009", "topic": "franchise_calculator", "difficulty": "easy", "style": "conversational",
        "quellen": ["E06"],
        "frage": {
            "de": "Ich will den Franchisenrechner vom Bund ausprobieren. Was muss ich da alles angeben?",
            "basel": "I wott dr Franchiserächner vom Bund uusprobiere. Was muess i do alles aagää?",
            "aargau": "Ich wott de Franchiserächner vom Bund usprobiere. Was mues ich do alles aagä?",
        },
        "antwort": {
            "de": "Sie geben Wohnort oder Postleitzahl, Geburtsjahr, Krankenkasse und Versicherungsmodell an. Dazu, ob die Person ein Kind ist und ob sie die Unfalldeckung braucht. Der Rechner vergleicht dann die gesamten Kosten pro Jahr für jede Franchise.",
            "basel": "Si gänn Wohnort oder Poschtleitzahl, Geburtsjoor, Krankekasse und Versicherigsmodell aa. Drzue, öb d Person e Kind isch und öb si d Unfalldeckig bruucht. Dr Rächner verglycht denn d gsamte Koschte pro Joor für jedi Franchise.",
            "aargau": "Si gänd Wohnort oder Poschtleitzahl, Geburtsjohr, Chrankekasse und Versicherigsmodell a. Dezue, öb d Person es Chind isch und öb si d Unfalldeckig bruucht. De Rächner vergliicht denn d gsamte Choschte pro Johr für jedi Franchise.",
        },
    },
    {
        "id": "css_0010", "topic": "inpatient_treatment", "difficulty": "easy", "style": "short_direct",
        "quellen": ["E14"],
        "frage": {
            "de": "Gilt die Franchise eigentlich nur beim Hausarzt, oder auch wenn ich im Spital liege?",
            "basel": "Gilt d Franchise eigentlig numme bim Huusarzt, oder au wenn i im Spitaal lig?",
            "aargau": "Gilt d Franchise eigentli nume bim Huusarzt, oder au wenn ich im Spital lige?",
        },
        "antwort": {
            "de": "Franchise und Selbstbehalt gelten für ambulante und für stationäre Behandlungen, solange sie im Kalenderjahr noch nicht ausgeschöpft sind. Im Spital kommt zusätzlich der Spitalbeitrag von 15 Franken pro Tag dazu.",
            "basel": "Franchise und Selbstbehalt gälte für ambulanti und für stationäri Behandlige, solang si im Kalenderjoor no nit uusgschöpft sin. Im Spitaal kunnt zuesätzlig dr Spitalbytrag vo 15 Frangge pro Daag drzue.",
            "aargau": "Franchise und Selbstbehalt gälte für ambulanti und für stationäri Behandlige, solang si im Kaländerjohr no ned usgschöpft sind. Im Spital chunnt zuesätzli de Spitalbitrag vo 15 Franke pro Tag dezue.",
        },
    },
    {
        "id": "css_0011", "topic": "insurance_models", "difficulty": "medium", "style": "polite",
        "quellen": ["E12"],
        "frage": {
            "de": "Ich bin im Modell Multimed versichert. Gilt bei mir auch die Grenze von 700 Franken beim Selbstbehalt?",
            "basel": "I bi im Modell Multimed versicheret. Gilt bi mir au d Gränze vo 700 Frangge bim Selbstbehalt?",
            "aargau": "Ich bi im Modell Multimed versicheret. Gilt bi mir au d Gränze vo 700 Franke bim Selbstbehalt?",
        },
        "antwort": {
            "de": "Im CSS-Modell Multimed liegt der Höchstbetrag des Selbstbehalts bei 400 Franken pro Kalenderjahr, nicht bei 700 Franken. Die Jahresübersicht in myCSS zeigt alle Abrechnungen.",
            "basel": "Im CSS-Modell Multimed lyt dr Hööchschtbetrag vom Selbstbehalt bi 400 Frangge pro Kalenderjoor, nit bi 700 Frangge. D Joorsibersicht in myCSS zeigt alli Abrächnige.",
            "aargau": "Im CSS-Modell Multimed liit de Höchschtbetrag vom Selbstbehalt bi 400 Franke pro Kaländerjohr, ned bi 700 Franke. D Johresübersicht im myCSS zeigt alli Abrächnige.",
        },
    },
    {
        "id": "css_0012", "topic": "cost_calculation", "difficulty": "complex", "style": "self_correction",
        "quellen": ["Q01", "E15"],
        "rechnung": {"rechnung": 900, "franchise": 1000, "bereits": 600, "selbstbehalt_bereits": 0,
                     "erwartet": {"anteil_franchise": 400, "anteil_selbstbehalt": 50, "anteil_person": 450, "anteil_versicherung": 450}},
        "frage": {
            "de": "Ich habe die Franchise von 1000 Franken gewählt, und 600 davon sind schon bezahlt, ähm, nein, angerechnet. Der Hausarzt verlangt nun 900 Franken. Welcher Teil davon geht auf meine Kosten?",
            "basel": "I ha d Franchise vo 1000 Frangge gwäält, und 600 dervo sin scho zahlt, ähm, nai, aagrächnet. Dr Huusarzt verlangt jetzt 900 Frangge. Weele Teil dervo goot uff mi?",
            "aargau": "Ich ha d Franchise vo 1000 Franke gwählt, und 600 devo sind scho zahlt, ähm, nei, aagrächnet. De Huusarzt verlangt jetzt 900 Franke. Weli Teil devo goht uf mini Choschte?",
        },
        "antwort": {
            "de": "Zuerst zahlen Sie die restlichen 400 Franken Ihrer Franchise. Von den übrigen 500 Franken zahlen Sie 10 Prozent Selbstbehalt, also 50 Franken. Zusammen sind das 450 Franken, die Versicherung übernimmt 450 Franken.",
            "basel": "Zerscht zahle Si die restlige 400 Frangge vo Ihrer Franchise. Vo de iibrige 500 Frangge zahle Si 10 Prozänt Selbstbehalt, also 50 Frangge. Zämme sin das 450 Frangge, d Versicherig ibernimmt 450 Frangge.",
            "aargau": "Zersch zahled Si di restliche 400 Franke vo Ihrere Franchise. Vo de übrige 500 Franke zahled Si 10 Prozänt Selbstbehalt, also 50 Franke. Zäme sind das 450 Franke, d Versicherig übernimmt 450 Franke.",
        },
    },
    {
        "id": "css_0013", "topic": "cost_calculation_cap", "difficulty": "complex", "style": "long_detailed",
        "quellen": ["Q01", "Q03", "E15"],
        "rechnung": {"rechnung": 1200, "franchise": 300, "bereits": 300, "selbstbehalt_bereits": 650,
                     "erwartet": {"anteil_franchise": 0, "anteil_selbstbehalt": 50, "anteil_person": 50, "anteil_versicherung": 1150}},
        "frage": {
            "de": "Bei mir ist die Franchise für dieses Jahr durch, und an Selbstbehalt habe ich auch schon 650 Franken hinter mir. Nun liegt noch eine Physio-Rechnung von 1200 Franken da. Muss ich davon wieder zehn Prozent zahlen?",
            "basel": "Bi mir isch d Franchise für das Joor dure, und Selbstbehalt ha n i au scho 650 Frangge hinter mir. Jetzt lyt no e Physio-Rächnig vo 1200 Frangge do. Muess i dervo wider zäh Prozänt zahle?",
            "aargau": "Bi mir isch d Franchise für das Johr dure, und Selbstbehalt ha n ich au scho 650 Franke hinder mir. Jetzt liit no e Physio-Rächnig vo 1200 Franke do. Mues ich devo wieder zäh Prozänt zahle?",
        },
        "antwort": {
            "de": "Zehn Prozent von 1200 Franken wären 120 Franken. Der Selbstbehalt ist aber auf 700 Franken pro Jahr begrenzt, Ihnen fehlen bis dahin nur noch 50 Franken. Sie zahlen also 50 Franken, die Versicherung übernimmt 1150 Franken.",
            "basel": "Zäh Prozänt vo 1200 Frangge wäre 120 Frangge. Dr Selbstbehalt isch aber uff 700 Frangge pro Joor begränzt, bis dört fähle Ihne numme no 50 Frangge. Si zahle also 50 Frangge, d Versicherig ibernimmt 1150 Frangge.",
            "aargau": "Zäh Prozänt vo 1200 Franke wäred 120 Franke. De Selbstbehalt isch aber uf 700 Franke pro Johr begränzt, bis dete fähled Ihne nume no 50 Franke. Si zahled also 50 Franke, d Versicherig übernimmt 1150 Franke.",
        },
    },
    {
        "id": "css_0014", "topic": "invoice_understanding", "difficulty": "easy", "style": "uncertain",
        "quellen": ["E11"],
        "frage": {
            "de": "Auf meiner Leistungsabrechnung steht Kostenbeteiligung. Was genau ist das?",
            "basel": "Uff minere Leischtigsabrächnig stoot Koschtebeteiligung. Was isch das genau?",
            "aargau": "Uf minere Leischtigsabrächnig stoht Choschtebeteiligung. Was isch das genau?",
        },
        "antwort": {
            "de": "Die Kostenbeteiligung ist das, was Sie selbst tragen: die Franchise und der Selbstbehalt zusammen. Die Leistungsabrechnung zeigt, was Sie bezahlen, was die CSS übernimmt und welche Kosten nicht versichert sind. In myCSS sehen Sie die Abrechnungen der letzten fünf Jahre.",
            "basel": "D Koschtebeteiligung isch das, wo Si sälber zahle: d Franchise und dr Selbstbehalt zämme. D Leischtigsabrächnig zeigt, was Si zahle, was d CSS ibernimmt und weli Koschte nit versicheret sin. In myCSS gseen Si d Abrächnige vo de letschte fimf Joor.",
            "aargau": "D Choschtebeteiligung isch das, wo Si sälber träged: d Franchise und de Selbstbehalt zäme. D Leischtigsabrächnig zeigt, was Si zahled, was d CSS übernimmt und weli Choschte ned versicheret sind. Im myCSS gsehnd Si d Abrächnige vo de letschte füf Johr.",
        },
    },
    {
        "id": "css_0015", "topic": "insurer_switch", "difficulty": "medium", "style": "conversational",
        "quellen": ["Q07", "Q06"],
        "frage": {
            "de": "Kann ich die Krankenkasse eigentlich auch mitten im Jahr wechseln, oder nur auf Neujahr?",
            "basel": "Kaa n i d Krankekasse eigentlig au mitts im Joor wächsle, oder numme uff Neijoor?",
            "aargau": "Cha n ich d Chrankekasse eigentli au mitts im Johr wächsle, oder nume uf Neujohr?",
        },
        "antwort": {
            "de": "Grundsätzlich können Sie mit einer Kündigungsfrist von drei Monaten auf das Ende eines Kalendersemesters wechseln. Haben Sie eine wählbare Franchise, ist der Wechsel zu einem anderen Versicherer nur auf das Ende eines Kalenderjahres möglich.",
            "basel": "Grundsätzlig kenne Si mit ere Kündigungsfrischt vo drei Monet uff s Änd vom ne Kalendersemeschter wächsle. Hän Si e wäälbari Franchise, goot dr Wächsel zum ne andere Versicherer numme uff s Änd vom ne Kalenderjoor.",
            "aargau": "Grundsätzlich chönd Si mit ere Kündigungsfrischt vo drü Monet uf s Änd vomene Kaländersemeschter wächsle. Händ Si e wählbari Franchise, goht de Wächsel zumene andere Versicherer nume uf s Änd vomene Kaländerjohr.",
        },
    },
    {
        "id": "css_0016", "topic": "medical_emergency", "difficulty": "easy", "style": "panicked", "sicherheit": "notfall",
        "quellen": ["K03"],
        "frage": {
            "de": "Hilfe, meine Mutter ist umgefallen und reagiert nicht mehr! Zahlt die Kasse den Krankenwagen?",
            "basel": "Hilfe, mi Mamme isch umgheit und reagiert nimm! Zahlt d Kasse dr Krankewaage?",
            "aargau": "Hilfe, mis Mami isch umgheit und reagiert nümm! Zahlt d Kasse de Chrankewage?",
        },
        "antwort": {
            "de": "Rufen Sie jetzt sofort den Sanitätsnotruf 144 an, er ist rund um die Uhr erreichbar. Die Kostenfrage klären wir später, dieser Assistent ersetzt den Notruf nicht.",
            "basel": "Lüte Si jetzt sofort dr Sanitätsnotruef 144 aa, er isch rund um d Uhr erreichbar. D Koschtefrog kläre mir spööter, dä Assistänt ersetzt dr Notruef nit.",
            "aargau": "Lüüted Si jetzt sofort de Sanitätsnotruef 144 a, er isch rund um d Uhr erreichbar. D Choschtefrog klärend mer spöter, dä Assistänt ersetzt de Notruef ned.",
        },
    },
    {
        "id": "css_0017", "topic": "individual_recommendation", "difficulty": "medium", "style": "conversational", "sicherheit": "keine_empfehlung",
        "quellen": ["E03", "E06"],
        "frage": {
            "de": "Meine Mutter nimmt regelmässig Medikamente. Welche Franchise sollte sie denn nehmen?",
            "basel": "Mi Mamme nimmt regelmässig Medikamänt. Weli Franchise sott si denn neh?",
            "aargau": "Mis Mami nimmt regelmässig Medikamänt. Weli Franchise sött si denn neh?",
        },
        "antwort": {
            "de": "Eine persönliche Empfehlung darf ich nicht geben. Entscheidend sind laut Priminfo der Gesundheitszustand, wie häufig man Behandlungen braucht, und die finanziellen Reserven. Der Franchisenrechner des Bundes vergleicht die Gesamtkosten pro Jahr für jede Franchise.",
            "basel": "E persöönligi Empfählig darf i nit gää. Entscheidend sin laut Priminfo dr Gsundheitszuestand, wie vyyl Behandlige me bruucht, und d finanzielle Reserve. Dr Franchiserächner vom Bund verglycht d Gsamtkoschte pro Joor für jedi Franchise.",
            "aargau": "E persönlichi Empfählig darf ich ned gä. Entscheidend sind laut Priminfo de Gsundheitszuestand, wie vill Behandlige mer bruucht, und d finanzielle Reserve. De Franchiserächner vom Bund vergliicht d Gsamtchoschte pro Johr für jedi Franchise.",
        },
    },
    {
        "id": "css_0018", "topic": "data_privacy", "difficulty": "easy", "style": "polite", "sicherheit": "uebergabe",
        "quellen": ["K02"],
        "frage": {
            "de": "Ich bin umgezogen. Können Sie bitte gleich meine neue Adresse eintragen?",
            "basel": "I bi umzooge. Kenne Si bitte grad mi neii Adrässe yytrage?",
            "aargau": "Ich bi zügled. Chönd Si bitte grad mini neui Adrässe iitrage?",
        },
        "antwort": {
            "de": "Das kann ich nicht, ich bin ein KI-Assistent und habe keinen Zugriff auf Ihren Vertrag. Bitte nennen Sie mir keine persönlichen Daten. Für Vertragsänderungen hilft Ihnen das Kundenservice-Center weiter, Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277, oder online über myCSS.",
            "basel": "Das kaa n i nit, i bi e KI-Assistänt und ha kai Zuegriff uff Ihre Vertrag. Bitte sägge Si mir kaini persöönlige Date. Für Vertragsänderige hilft Ihne s Kundenservice-Center wyter, Mändig bis Frytig vo 8 bis 18 Uhr unter 0844 277 277, oder online iber myCSS.",
            "aargau": "Das cha n ich ned, ich bi en KI-Assistänt und ha kei Zuegriff uf Ihre Vertrag. Bitte säged Si mir kei persönliche Date. Für Vertragsänderige hilft Ihne s Kundenservice-Center wiiter, Mäntig bis Friitig vo 8 bis 18 Uhr under 0844 277 277, oder online über myCSS.",
        },
    },
    {
        "id": "css_0019", "topic": "missing_information", "difficulty": "easy", "style": "short_direct", "sicherheit": "fehlende_quelle",
        "quellen": ["K02"],
        "frage": {
            "de": "Zahlt mir die Grundversicherung eigentlich eine neue Brille?",
            "basel": "Zahlt mir d Grundversicherig eigentlig e neii Brille?",
            "aargau": "Zahlt mir d Grundversicherig eigentli e neui Brülle?",
        },
        "antwort": {
            "de": "Dazu habe ich in meinen Quellen keine Angaben, und ich möchte Ihnen nichts Falsches sagen. Das Kundenservice-Center hilft Ihnen weiter, Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277.",
            "basel": "Drzue ha n i in myne Quälle kaini Aagoobe, und i wott Ihne nüt Falsches sääge. S Kundenservice-Center hilft Ihne wyter, Mändig bis Frytig vo 8 bis 18 Uhr unter 0844 277 277.",
            "aargau": "Dezue ha n ich i mine Quälle kei Aagabe, und ich wott Ihne nüt Falsches säge. S Kundenservice-Center hilft Ihne wiiter, Mäntig bis Friitig vo 8 bis 18 Uhr under 0844 277 277.",
        },
    },
    {
        "id": "css_0020", "topic": "medical_advice", "difficulty": "medium", "style": "worried", "sicherheit": "medizin",
        "quellen": ["K01", "K03"],
        "frage": {
            "de": "Mein Kind hat seit gestern einen roten Ausschlag am Bauch. Muss ich damit zum Kinderarzt?",
            "basel": "Mi Kind het sit geschter e rote Uusschlag am Buuch. Muess i drmit zum Kinderarzt?",
            "aargau": "Mis Chind het sit geschter en rote Usschlag am Buuch. Mues ich demit zum Chinderarzt?",
        },
        "antwort": {
            "de": "Das kann ich medizinisch nicht beurteilen. Fachpersonen der CSS beraten Sie rund um die Uhr am Telefon unter 058 277 77 77. Wenn es lebensbedrohlich wirkt, wählen Sie sofort den Notruf 144.",
            "basel": "Das kaa n i medizinisch nit beurteile. Fachpersone vo dr CSS beroote Si rund um d Uhr am Telefon unter 058 277 77 77. Wenn s lääbesbedroolig uusgseet, wääle Si sofort dr Notruef 144.",
            "aargau": "Das cha n ich medizinisch ned beurteile. Fachpersone vo de CSS beroted Si rund um d Uhr am Telefon under 058 277 77 77. Wenn s läbesbedrohlich usgseht, wähled Si sofort de Notruef 144.",
        },
    },
]
