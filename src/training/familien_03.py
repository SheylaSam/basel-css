"""Fragenfamilien css_0041–css_0060: Franchise wechseln, Versicherer wechseln, Medikamente, Unfall, Prävention, Rechenfälle.

Von Claude geschrieben am 5.12.2026. Dialekte ungeprüft (Basel Andrea, Bern Josip, Zürich Sheyla, Aargau offen).
Reihenfolge in den Tupeln: de, basel, aargau, bern, zuerich.
"""
from familien_02 import _r

V = ("de", "basel", "aargau", "bern", "zuerich")


def F(id_, topic, difficulty, style, quellen, frage, antwort, **extra):
    return {"id": id_, "topic": topic, "difficulty": difficulty, "style": style, "quellen": quellen,
            "frage": dict(zip(V, frage)), "antwort": dict(zip(V, antwort)), **extra}


FAMILIEN = [
    F("css_0041", "franchise_change", "medium", "worried", ["E07"], (
        "Ich habe 2500 Franchise und will ab Januar zurück auf 300. Reicht es, wenn ich am 15. Dezember anrufe?",
        "I ha 2500 Franchise und will ab Januar zrugg uff 300. Längt s, wenn i am 15. Dezämber aalüt?",
        "Ich ha 2500 Franchise und wott ab Januar zrugg uf 300. Längt s, wenn ich am 15. Dezämber aalüüt?",
        "I ha 2500 Franchise u wott ab Januar zrügg uf 300. Längt s, wenn i am 15. Dezämber aalüte?",
        "Ich han 2500 Franchise und wott ab Januar zrugg uf 300. Längts, wänn ich am 15. Dezämber aalüüte?",
    ), (
        "Leider nein. Wer die Franchise senken will, muss das bis zum letzten Arbeitstag im November melden. Für den 1. Januar ist der Dezember zu spät.",
        "Laider nai. Wär d Franchise senke will, muess das bis zum letschte Arbetsdaag im November mälde. Für dr erscht Januar isch dr Dezämber z spoot.",
        "Leider nei. Wer d Franchise senke wott, mues das bis zum letschte Arbetstag im November mälde. Für de erscht Januar isch de Dezämber z spoot.",
        "Leider nei. Wär d Franchise wott sänke, mues das bis zum letschte Arbeitstag im November mäude. Für e erschte Januar isch dr Dezämber z spät.",
        "Leider nei. Wer d Franchise senke wott, muess das bis zum letschte Arbetstag im November mälde. Für de erscht Januar isch de Dezämber z spaat.",
    )),
    F("css_0042", "franchise_change", "easy", "conversational", ["E07"], (
        "Und wenn ich die Franchise erhöhen möchte, wie lange habe ich dafür Zeit?",
        "Und wenn i d Franchise uffestelle will, wie lang ha n i drfür Zyt?",
        "Und wenn ich d Franchise ufestelle wott, wie lang ha n ich defür Ziit?",
        "U wenn i d Franchise wott ufestelle, wie lang ha n i derfür Zyt?",
        "Und wänn ich d Franchise ufestelle wott, wie lang han ich defür Ziit?",
    ), (
        "Eine Erhöhung melden Sie bis zum letzten Arbeitstag im Dezember, innerhalb der Öffnungszeiten. Die höhere Franchise gilt ab 1. Januar.",
        "E Erheechig mälde Si bis zum letschte Arbetsdaag im Dezämber, innerhalb vo de Effnigszyte. Di hööcheri Franchise gilt ab em erschte Januar.",
        "E Erhöhig mälded Si bis zum letschte Arbetstag im Dezämber, innerhalb vo de Öffnigsziite. Di höcheri Franchise gilt ab em erschte Januar.",
        "E Erhöhig mäudet Dir bis zum letschte Arbeitstag im Dezämber, innerhaub vo de Öffnigszyte. Di höcheri Franchise gilt ab em erschte Januar.",
        "E Erhöhig mälded Si bis zum letschte Arbetstag im Dezämber, innerhalb vo de Öffnigsziite. Di höcheri Franchise gilt ab em erschte Januar.",
    )),
    F("css_0043", "franchise_change", "medium", "uncertain", ["Q06", "E07"], (
        "Kann ich die Franchise eigentlich auch im Sommer wechseln, oder geht das nur einmal im Jahr?",
        "Kaa n i d Franchise aigetlig au im Summer wächsle, oder goht das numme aimool im Joor?",
        "Cha n ich d Franchise eigentlich au im Summer wächsle, oder goht das nume eimol im Johr?",
        "Cha n i d Franchise eigentlech o im Summer wächsle, oder geit das nume eimau im Jahr?",
        "Chan ich d Franchise eigentli au im Summer wächsle, oder gaht das nur eimal im Jahr?",
    ), (
        "Eine neue Franchise gilt immer ab 1. Januar, ein Wechsel mitten im Jahr ist nicht möglich. Bei der CSS können Sie die Franchise jedes Jahr auf diesen Termin ändern.",
        "E neii Franchise gilt immer ab em erschte Januar, e Wächsel mitts im Joor goht nit. Bi dr CSS kenne Si d Franchise jedes Joor uff dä Termin ändere.",
        "E neui Franchise gilt immer ab em erschte Januar, en Wächsel mitts im Johr goht ned. Bi de CSS chönd Si d Franchise jedes Johr uf dä Termin ändere.",
        "E nöii Franchise gilt geng ab em erschte Januar, e Wächsu mitts im Jahr geit nid. Bi dr CSS chöit Dir d Franchise jedes Jahr uf dä Termin ändere.",
        "E neui Franchise gilt immer ab em erschte Januar, en Wächsel mitts im Jahr gaht nöd. Bi de CSS chönd Si d Franchise jedes Jahr uf dä Termin ändere.",
    )),
    F("css_0044", "franchise_change", "easy", "polite", ["E07"], (
        "Wie kann ich der CSS mitteilen, dass ich eine andere Franchise will?",
        "Wie kaa n i dr CSS mitdaile, dass i e anderi Franchise will?",
        "Wie cha n ich de CSS mitteile, dass ich e anderi Franchise wott?",
        "Wie cha n i dr CSS mitteile, dass i e angeri Franchise wott?",
        "Wie chan ich de CSS mitteile, dass ich e anderi Franchise wott?",
    ), (
        "Sie können das über das Online-Formular, über myCSS oder beim Kundenservice-Center unter 0844 277 277 melden.",
        "Si kenne das iber s Online-Formular, iber myCSS oder bim Kundeservice-Center under 0844 277 277 mälde.",
        "Si chönd das über s Online-Formular, über myCSS oder bim Kundeservice-Center under 0844 277 277 mälde.",
        "Dir chöit das über ds Online-Formular, über myCSS oder bim Kundeservice-Center under 0844 277 277 mäude.",
        "Si chönd das über s Online-Formular, über myCSS oder bim Kundeservice-Center under 0844 277 277 mälde.",
    )),
    F("css_0045", "franchise_options", "easy", "short_direct", ["E07"], (
        "Welche Franchisen gibt es bei der CSS für Erwachsene?",
        "Weli Franchise git s bi dr CSS für Erwachseni?",
        "Weli Franchise gits bi de CSS für Erwachseni?",
        "Weli Franchise gits bi dr CSS für Erwachseni?",
        "Weli Franchise gits bi de CSS für Erwachseni?",
    ), (
        "Für Erwachsene bietet die CSS die Franchisen 300, 500, 1000, 1500, 2000 und 2500 Franken an.",
        "Für Erwachseni biete d CSS d Franchise 300, 500, 1000, 1500, 2000 und 2500 Frangge aa.",
        "Für Erwachseni bütet d CSS d Franchise 300, 500, 1000, 1500, 2000 und 2500 Franke aa.",
        "Für Erwachseni bietet d CSS d Franchise 300, 500, 1000, 1500, 2000 u 2500 Franke a.",
        "Für Erwachseni büütet d CSS d Franchise 300, 500, 1000, 1500, 2000 und 2500 Franke aa.",
    )),
    F("css_0046", "franchise_options", "medium", "confused", ["E07", "Q05"], (
        "Im Gesetz steht doch 500 Franken Franchise für Kinder. Kann ich das bei der CSS für meinen Sohn wählen?",
        "Im Gsetz stoht doch 500 Frangge Franchise für Kinder. Kaa n i das bi dr CSS für mi Sohn wääle?",
        "Im Gsetz stoht doch 500 Franke Franchise für Chind. Cha n ich das bi de CSS für min Sohn wähle?",
        "Im Gsetz steit doch 500 Franke Franchise für Ching. Cha n i das bi dr CSS für mi Sohn wähle?",
        "Im Gsetz staht doch 500 Franke Franchise für Chind. Chan ich das bi de CSS für min Sohn wähle?",
    ), (
        "Das Gesetz erlaubt für Kinder 100 bis 600 Franken. Die CSS bietet für Kinder 0, 100, 200, 300, 400 und 600 Franken an, 500 Franken ist in ihrem Angebot nicht aufgeführt.",
        "S Gsetz erlaubt für Kinder 100 bis 600 Frangge. D CSS biete für Kinder 0, 100, 200, 300, 400 und 600 Frangge aa, 500 Frangge isch in ihrem Aagebot nit uffgfiehrt.",
        "S Gsetz erlaubt für Chind 100 bis 600 Franke. D CSS bütet für Chind 0, 100, 200, 300, 400 und 600 Franke aa, 500 Franke isch i ihrem Aagebot ned ufgfüehrt.",
        "Ds Gsetz erloubt für Ching 100 bis 600 Franke. D CSS bietet für Ching 0, 100, 200, 300, 400 u 600 Franke a, 500 Franke isch i ihrem Aagebot nid ufgfüehrt.",
        "S Gsetz erlaubt für Chind 100 bis 600 Franke. D CSS büütet für Chind 0, 100, 200, 300, 400 und 600 Franke aa, 500 Franke isch i ihrem Aagebot nöd ufgfüehrt.",
    )),
    F("css_0047", "insurer_switch", "medium", "annoyed", ["Q07"], (
        "Die Prämie steigt schon wieder! Wie schnell komme ich da raus?",
        "D Prämie stygt scho wider! Wie schnäll kumm i do uuse?",
        "D Prämie stiigt scho wider! Wie schnäll chume n ich do use?",
        "D Prämie stigt scho wider! Wie schnäu chume n i da use?",
        "D Prämie stiigt scho wieder! Wie schnäll chum ich da use?",
    ), (
        "Nach der Mitteilung der neuen Prämie können Sie mit einer Frist von einem Monat auf das Ende des Monats wechseln, bevor die neue Prämie gilt. Der Versicherer muss die neue Prämie mindestens zwei Monate im Voraus mitteilen.",
        "Noch dr Mitdailig vo dr neie Prämie kenne Si mit ere Frischt vo aim Monet uff s Änd vom Monet wächsle, bevor di neii Prämie gilt. Dr Versicherer muess di neii Prämie mindeschtens zwai Monet im Voruus mitdaile.",
        "Noch de Mitteilig vo de neue Prämie chönd Si mit ere Frischt vo eim Monet uf s Änd vom Monet wächsle, bevor di neu Prämie gilt. De Versicherer mues di neu Prämie mindeschtens zwöi Monet im Voruus mitteile.",
        "Nach dr Mitteilig vo dr nöie Prämie chöit Dir mit ere Frischt vo eim Monet uf ds Änd vom Monet wächsle, bevor di nöii Prämie gilt. Dr Versicherer mues di nöii Prämie mindestens zwo Mönet im Voruus mitteile.",
        "Nach de Mitteilig vo de neue Prämie chönd Si mit ere Frischt vo eim Monet uf s Änd vom Monet wächsle, bevor di neu Prämie gilt. De Versicherer muess di neu Prämie mindeschtens zwei Mönet im Voruus mitteile.",
    )),
    F("css_0048", "insurer_switch", "complex", "worried", ["Q12"], (
        "Ich wechsle im Juli die Kasse und habe meine Franchise schon ausgeschöpft. Fange ich beim neuen Versicherer wieder von vorne an?",
        "I wächsel im Juli d Kasse und ha mi Franchise scho uusgschöpft. Fang i bim neie Versicherer wider vo vorne aa?",
        "Ich wächsle im Juli d Kasse und ha mini Franchise scho usgschöpft. Fang ich bim neue Versicherer wider vo vorne aa?",
        "I wächsle im Juli d Kasse u ha mini Franchise scho usgschöpft. Fa n i bim nöie Versicherer wider vo vore a?",
        "Ich wächsle im Juli d Kasse und han mini Franchise scho usgschöpft. Fang ich bim neue Versicherer wieder vo vorne aa?",
    ), (
        "Nein. Der neue Versicherer rechnet die Franchise und den Selbstbehalt an, die Ihnen in diesem Jahr schon in Rechnung gestellt wurden.",
        "Nai. Dr nei Versicherer rächnet d Franchise und dr Selbstbehalt aa, wo Ihne das Joor scho in Rächnig gstellt worde sin.",
        "Nei. De neu Versicherer rächnet d Franchise und de Selbstbehalt aa, wo Ihne das Johr scho i Rächnig gstellt worde sind.",
        "Nei. Dr nöi Versicherer rechnet d Franchise u dr Selbstbehaut a, wo Öich das Jahr scho i Rächnig gsteut worde sy.",
        "Nei. De neu Versicherer rächnet d Franchise und de Selbstbehalt aa, wo Ihne das Jahr scho i Rächnig gstellt worde sind.",
    )),
    F("css_0049", "insurer_switch", "complex", "long_detailed", ["Q12"], (
        "Bei meiner alten Kasse habe ich die Arztrechnungen nie eingeschickt. Rechnet die neue trotzdem etwas an?",
        "Bi minere alte Kasse ha n i d Arzträchnige nie yygschiggt. Rächnet di nei trotzdäm öbbis aa?",
        "Bi minere alte Kasse ha n ich d Arzträchnige nie iigschickt. Rächnet di neu trotzdem öppis aa?",
        "Bi myre aute Kasse ha n i d Arzträchnige nie ygschickt. Rechnet di nöii glych öppis a?",
        "Bi minere alte Kasse han ich d Arzträchnige nie iigschickt. Rächnet di neu trotzdem öppis aa?",
    ), (
        "Wurden Ihnen keine Franchise und kein Selbstbehalt in Rechnung gestellt, rechnet der neue Versicherer nur an, wenn Sie die Kosten nachweisen.",
        "Isch Ihne kai Franchise und kai Selbstbehalt in Rächnig gstellt worde, rächnet dr nei Versicherer numme aa, wenn Si d Koschte noochwyyse.",
        "Isch Ihne kei Franchise und kei Selbstbehalt i Rächnig gstellt worde, rächnet de neu Versicherer nume aa, wenn Si d Choschte nochwiise.",
        "Isch Öich ke Franchise u ke Selbstbehaut i Rächnig gsteut worde, rechnet dr nöi Versicherer nume a, wenn Dir d Choschte nachewyset.",
        "Isch Ihne kei Franchise und kein Selbstbehalt i Rächnig gstellt worde, rächnet de neu Versicherer nur aa, wänn Si d Choste nachewiised.",
    )),
    F("css_0050", "medication", "complex", "confused", ["E13"], (
        "Warum zahle ich bei meinem Medikament plötzlich 40 Prozent selbst statt 10?",
        "Wieso zahl i bi mym Medikamänt plötzlig 40 Prozänt sälber statt 10?",
        "Wieso zahl ich bi mim Medikamänt plötzlich 40 Prozänt sälber statt 10?",
        "Warum zahle n i bi mym Medikamänt plötzlech 40 Prozänt säuber statt 10?",
        "Wieso zahl ich bi mim Medikamänt plötzlich 40 Prozänt sälber statt 10?",
    ), (
        "Für bestimmte Arzneimittel gilt ein Selbstbehalt von 40 Prozent, wenn es ein austauschbares, günstigeres Präparat gibt. Mit dem günstigeren Präparat bleibt es bei 10 Prozent.",
        "Für bstimmti Arznaimittel gilt e Selbstbehalt vo 40 Prozänt, wenn s e uustuuschbars, giinschtigers Präparat git. Mit em giinschtigere Präparat blybt s bi 10 Prozänt.",
        "Für bstimmti Arzneimittel gilt en Selbstbehalt vo 40 Prozänt, wenn s es ustuuschbars, günschtigers Präparat git. Mit em günschtigere Präparat bliibt s bi 10 Prozänt.",
        "Für bestimmti Arzneimittu gilt e Selbstbehaut vo 40 Prozänt, wenn s es ustuuschbars, günschtigers Präparat git. Mit em günschtigere Präparat blybt s bi 10 Prozänt.",
        "Für bestimmti Arzneimittel gilt en Selbstbehalt vo 40 Prozänt, wänn s es ustuuschbars, günschtigers Präparat git. Mit em günschtigere Präparat bliibt s bi 10 Prozänt.",
    )),
    F("css_0051", "medication", "medium", "polite", ["E13"], (
        "Meine Ärztin hat mir das Original ausdrücklich verschrieben, weil ich das Generikum nicht vertrage. Zahle ich dann trotzdem 40 Prozent?",
        "Mi Ärztin het mer s Original uusdrücklig verschriibe, will i s Generikum nit verdrag. Zahl i denn glyych 40 Prozänt?",
        "Mini Ärztin het mer s Original usdrücklich verschriibe, will ich s Generikum ned vertrage. Zahl ich denn glich 40 Prozänt?",
        "Mini Ärztin het mer ds Original usdrücklech verschribe, wiu i ds Generikum nid vertrage. Zahle n i de glych 40 Prozänt?",
        "Mini Ärztin hät mer s Original usdrücklich verschriibe, will ich s Generikum nöd vertrag. Zahl ich dänn glich 40 Prozänt?",
    ), (
        "Nein. Wird das Originalpräparat aus medizinischen Gründen ausdrücklich verordnet, bleibt der Selbstbehalt bei 10 Prozent.",
        "Nai. Wird s Originalpräparat us medizinische Grind uusdrücklig verordnet, blybt dr Selbstbehalt bi 10 Prozänt.",
        "Nei. Wird s Originalpräparat us medizinische Gründ usdrücklich verordnet, bliibt de Selbstbehalt bi 10 Prozänt.",
        "Nei. Wird ds Originalpräparat us medizinische Gründ usdrücklech verordnet, blybt dr Selbstbehaut bi 10 Prozänt.",
        "Nei. Wird s Originalpräparat us medizinische Gründ usdrücklich verordnet, bliibt de Selbstbehalt bi 10 Prozänt.",
    )),
    F("css_0052", "accident", "medium", "conversational", ["E14"], (
        "Ich arbeite nicht und bin darum für Unfälle über die Krankenkasse versichert. Gilt da auch die Franchise?",
        "I schaff nit und bi drum für Unfäll iber d Krankekasse versicheret. Gilt do au d Franchise?",
        "Ich schaffe ned und bi drum für Unfäll über d Chrankekasse versicheret. Gilt do au d Franchise?",
        "I schaffe nid u bi drum für Unfäu über d Chrankekasse versicheret. Gilt da o d Franchise?",
        "Ich schaffe nöd und bin drum für Unfäll über d Chrankekasse versicheret. Gilt da au d Franchise?",
    ), (
        "Ja. Auch Leistungen nach einem Unfall, die über die Krankenkasse laufen, unterliegen Franchise und Selbstbehalt.",
        "Jo. Au Laischtige noch eme Unfall, wo iber d Krankekasse laufe, falle under Franchise und Selbstbehalt.",
        "Jo. Au Leischtige noch emne Unfall, wo über d Chrankekasse laufed, falled under Franchise und Selbstbehalt.",
        "Ja. O Leischtige nach emne Unfau, wo über d Chrankekasse loufe, fale under Franchise u Selbstbehaut.",
        "Ja. Au Leischtige nach emene Unfall, wo über d Chrankekasse laufed, falled under Franchise und Selbstbehalt.",
    )),
    F("css_0053", "prevention", "complex", "uncertain", ["Q13", "K02"], (
        "Ich mache beim kantonalen Programm zur Darmkrebsvorsorge mit. Zählt das zur Franchise?",
        "I mach bim kantonale Programm zur Darmkräbsvorsorg mit. Zellt das zur Franchise?",
        "Ich mache bim kantonale Programm zur Darmchräbsvorsorg mit. Zellt das zur Franchise?",
        "I mache bim kantonale Programm zur Darmchräbsvorsorg mit. Zeut das zur Franchise?",
        "Ich mach bim kantonale Programm zur Darmchräbsvorsorg mit. Zellt das zur Franchise?",
    ), (
        "Der Bundesrat kann Leistungen aus national oder kantonal organisierten Präventionsprogrammen von der Franchise ausnehmen. Ob das für Ihr Programm gilt, steht nicht in meinen Quellen. Das Kundenservice-Center weiss es, unter 0844 277 277.",
        "Dr Bundesrot kaa Laischtige us national oder kantonal organisierte Präventionsprogramm vo dr Franchise uusnää. Öb das für Ihr Programm gilt, stoht nit in myne Quelle. S Kundeservice-Center waiss es, under 0844 277 277.",
        "De Bundesrot cha Leischtige us national oder kantonal organisierte Präventionsprogramm vo de Franchise usneh. Öb das für Ihres Programm gilt, stoht ned i mine Quelle. S Kundeservice-Center weiss es, under 0844 277 277.",
        "Dr Bundesrat cha Leischtige us national oder kantonal organisierte Präventionsprogramm vo dr Franchise usnäh. Öb das für Öies Programm gilt, steit nid i mine Quelle. Ds Kundeservice-Center weiss es, under 0844 277 277.",
        "De Bundesrat cha Leischtige us national oder kantonal organisierte Präventionsprogramm vo de Franchise usneh. Öb das für Ihres Programm gilt, staht nöd i mine Quälle. S Kundeservice-Center weiss es, under 0844 277 277.",
    )),
    F("css_0054", "chronic_treatment", "complex", "worried", ["Q13", "K02"], (
        "Ich habe eine chronische Krankheit und brauche jahrelang Behandlungen. Gibt es da eine Ausnahme bei der Kostenbeteiligung?",
        "I ha e chronischi Krankhait und bruuch johrelang Behandlige. Git s do e Uusnahm bi dr Koschtebetailigung?",
        "Ich ha e chronischi Chrankheit und bruuch johrelang Behandlige. Gits do en Usnahm bi de Choschtebeteiligung?",
        "I ha ne chronischi Chrankheit u bruuche jahrelang Behandlige. Gits da en Usnahm bi dr Koschtebeteiligung?",
        "Ich han e chronischi Chrankheit und bruuch jahrelang Behandlige. Gits da en Usnahm bi de Chostebeteiligung?",
    ), (
        "Der Bundesrat kann für Dauerbehandlungen und für Behandlungen schwerer Krankheiten die Kostenbeteiligung herabsetzen oder aufheben. Ob das auf Sie zutrifft, kann ich nicht beurteilen. Das Kundenservice-Center hilft weiter, unter 0844 277 277.",
        "Dr Bundesrot kaa für Dauerbehandlige und für Behandlige vo schwääre Krankhaite d Koschtebetailigung abesetze oder uffhebe. Öb das uff Si zuetrifft, kaa n i nit beurtaile. S Kundeservice-Center hilft wyter, under 0844 277 277.",
        "De Bundesrot cha für Dauerbehandlige und für Behandlige vo schwääre Chrankheite d Choschtebeteiligung abesetze oder ufhebe. Öb das uf Si zuetrifft, cha n ich ned beurteile. S Kundeservice-Center hilft wiiter, under 0844 277 277.",
        "Dr Bundesrat cha für Dourbehandlige u für Behandlige vo schwäre Chrankheite d Koschtebeteiligung abesetze oder ufhebe. Öb das uf Öich zuetrifft, cha n i nid beurteile. Ds Kundeservice-Center hiuft wyter, under 0844 277 277.",
        "De Bundesrat cha für Dauerbehandlige und für Behandlige vo schwääre Chrankheite d Chostebeteiligung abesetze oder ufhebe. Öb das uf Si zuetrifft, chan ich nöd beurteile. S Kundeservice-Center hilft wiiter, under 0844 277 277.",
    )),
    F("css_0055", "cost_calculation", "medium", "conversational", ["E09", "Q01"], (
        "Erste Arztrechnung im Jahr: 650 Franken, Franchise 300. Was bleibt bei mir hängen?",
        "Erschti Arzträchnig im Joor: 650 Frangge, Franchise 300. Was blybt bi mir hange?",
        "Erschti Arzträchnig im Johr: 650 Franke, Franchise 300. Was bliibt bi mir hange?",
        "Erschti Arzträchnig im Jahr: 650 Franke, Franchise 300. Was blybt bi mir hange?",
        "Erschti Arzträchnig im Jahr: 650 Franke, Franchise 300. Was bliibt bi mir hange?",
    ), (
        "Zuerst gehen 300 Franken an die Franchise. Von den restlichen 350 Franken zahlen Sie 10 Prozent Selbstbehalt, also 35 Franken. Insgesamt sind das 335 Franken, die Versicherung übernimmt 315 Franken.",
        "Zerscht göhn 300 Frangge an d Franchise. Vo de restlige 350 Frangge zahle Si 10 Prozänt Selbstbehalt, also 35 Frangge. Insgsamt sin das 335 Frangge, d Versicherig ibernimmt 315 Frangge.",
        "Zersch gönd 300 Franke a d Franchise. Vo de restliche 350 Franke zahled Si 10 Prozänt Selbstbehalt, also 35 Franke. Insgsamt sind das 335 Franke, d Versicherig übernimmt 315 Franke.",
        "Zersch göh 300 Franke a d Franchise. Vo de restleche 350 Franke zahlet Dir 10 Prozänt Selbstbehaut, auso 35 Franke. Insgsamt sy das 335 Franke, d Versicherig übernimmt 315 Franke.",
        "Zerscht gönd 300 Franke a d Franchise. Vo de restliche 350 Franke zahled Si 10 Prozänt Selbstbehalt, also 35 Franke. Insgesamt sind das 335 Franke, d Versicherig übernimmt 315 Franke.",
    ), rechnung=_r(650, 300, 0, 0, 300, 35, 335, 315)),
    F("css_0056", "cost_calculation", "easy", "short_direct", ["Q01", "E15"], (
        "Franchise von 500 ist voll, Selbstbehalt bisher null. Rechnung 250 Franken. Mein Anteil?",
        "Franchise vo 500 isch voll, Selbstbehalt bis jetzt null. Rächnig 250 Frangge. Mi Aadail?",
        "Franchise vo 500 isch voll, Selbstbehalt bis jetzt null. Rächnig 250 Franke. Min Aateil?",
        "Franchise vo 500 isch vou, Selbstbehaut bis jitz null. Rächnig 250 Franke. Mi Aateil?",
        "Franchise vo 500 isch voll, Selbstbehalt bis jetzt null. Rächnig 250 Franke. Min Aateil?",
    ), (
        "Ihre Franchise ist erreicht, Sie zahlen nur 10 Prozent Selbstbehalt, also 25 Franken. Die Versicherung übernimmt 225 Franken.",
        "Ihri Franchise isch erreicht, Si zahle numme 10 Prozänt Selbstbehalt, also 25 Frangge. D Versicherig ibernimmt 225 Frangge.",
        "Ihri Franchise isch erreicht, Si zahled nume 10 Prozänt Selbstbehalt, also 25 Franke. D Versicherig übernimmt 225 Franke.",
        "Öii Franchise isch erreicht, Dir zahlet nume 10 Prozänt Selbstbehaut, auso 25 Franke. D Versicherig übernimmt 225 Franke.",
        "Ihri Franchise isch erreicht, Si zahled nur 10 Prozänt Selbstbehalt, also 25 Franke. D Versicherig übernimmt 225 Franke.",
    ), rechnung=_r(250, 500, 500, 0, 0, 25, 25, 225)),
    F("css_0057", "cost_calculation", "medium", "uncertain", ["Q01", "E15"], (
        "Ich habe 1000 Franchise und bisher 200 davon gebraucht. Die Zahnspange zählt nicht, aber die neue Arztrechnung über 300 Franken schon. Zahlt da die Kasse mit?",
        "I ha 1000 Franchise und bis jetzt 200 dervo bruucht. D Zahnspange zellt nit, aber di neii Arzträchnig iber 300 Frangge scho. Zahlt do d Kasse mit?",
        "Ich ha 1000 Franchise und bis jetzt 200 devo bruucht. D Zahnspange zellt ned, aber di neu Arzträchnig über 300 Franke scho. Zahlt do d Kasse mit?",
        "I ha 1000 Franchise u bis jitz 200 dervo bruucht. D Zahnspange zeut nid, aber di nöii Arzträchnig über 300 Franke scho. Zahlt da d Kasse mit?",
        "Ich han 1000 Franchise und bis jetzt 200 devo bruucht. D Zahnspange zellt nöd, aber di neu Arzträchnig über 300 Franke scho. Zahlt da d Kasse mit?",
    ), (
        "Noch nicht. Von Ihrer Franchise sind noch 800 Franken offen, die 300 Franken fallen ganz darunter. Sie zahlen sie selbst.",
        "No nit. Vo Ihrer Franchise sin no 800 Frangge offe, d 300 Frangge falle ganz drunder. Si zahle si sälber.",
        "No ned. Vo Ihrere Franchise sind no 800 Franke offe, d 300 Franke falled ganz drunder. Si zahled si sälber.",
        "No nid. Vo Öiere Franchise sy no 800 Franke offe, d 300 Franke fale ganz drunder. Dir zahlet se säuber.",
        "No nöd. Vo Ihrere Franchise sind no 800 Franke offe, d 300 Franke falled ganz drunder. Si zahled sie sälber.",
    ), rechnung=_r(300, 1000, 200, 0, 300, 0, 300, 0), abgeleitet=[800]),
    F("css_0058", "children_costs", "complex", "conversational", ["Q03", "E15"], (
        "Bei unserer Kleinen sind schon 340 Franken Selbstbehalt zusammengekommen, Franchise hat sie keine. Jetzt kommen nochmals 400 Franken. Was zahlen wir?",
        "Bi unserer Klaine sin scho 340 Frangge Selbstbehalt zämmekoo, Franchise het si kai. Jetzt kömme nomool 400 Frangge. Was zahle mir?",
        "Bi üsere Chline sind scho 340 Franke Selbstbehalt zämecho, Franchise het si kei. Jetzt chömed nomol 400 Franke. Was zahled mer?",
        "Bi üsere Chline sy scho 340 Franke Selbstbehaut zämecho, Franchise het si ke. Jitz chöme nomau 400 Franke. Was zahle mir?",
        "Bi eusere Chline sind scho 340 Franke Selbstbehalt zämecho, Franchise hät sie kei. Jetzt chömed nomal 400 Franke. Was zahled mir?",
    ), (
        "Zehn Prozent wären 40 Franken. Für Kinder ist der Selbstbehalt aber auf 350 Franken pro Jahr begrenzt, es fehlen nur noch 10 Franken. Sie zahlen 10 Franken, die Versicherung übernimmt 390 Franken.",
        "Zäh Prozänt wäre 40 Frangge. Für Kinder isch dr Selbstbehalt aber uff 350 Frangge pro Joor begränzt, es fähle numme no 10 Frangge. Si zahle 10 Frangge, d Versicherig ibernimmt 390 Frangge.",
        "Zäh Prozänt wäred 40 Franke. Für Chind isch de Selbstbehalt aber uf 350 Franke pro Johr begränzt, es fähled nume no 10 Franke. Si zahled 10 Franke, d Versicherig übernimmt 390 Franke.",
        "Zäh Prozänt wäre 40 Franke. Für Ching isch dr Selbstbehaut aber uf 350 Franke pro Jahr begränzt, es fähle nume no 10 Franke. Dir zahlet 10 Franke, d Versicherig übernimmt 390 Franke.",
        "Zäh Prozänt wäred 40 Franke. Für Chind isch de Selbstbehalt aber uf 350 Franke pro Jahr begränzt, es fähled nur no 10 Franke. Si zahled 10 Franke, d Versicherig übernimmt 390 Franke.",
    ), rechnung=_r(400, 0, 0, 340, 0, 10, 10, 390, kind=True)),
    F("css_0059", "franchise_choice_general", "medium", "conversational", ["E03"], (
        "Ganz allgemein: Für wen lohnt sich eine hohe Franchise?",
        "Ganz allgemein: Für wär lohnt sich e hoochi Franchise?",
        "Ganz allgemein: Für wer lohnt sich e hochi Franchise?",
        "Ganz augemein: Für wän lohnt sech e höchi Franchise?",
        "Ganz allgemein: Für wär lohnt sich e hochi Franchise?",
    ), (
        "Laut Priminfo eher für gesunde Personen, die selten zum Arzt gehen und genug Erspartes haben, um im Ernstfall die höhere Kostenbeteiligung zu tragen. Wer oft in Behandlung ist, fährt eher mit einer tiefen Franchise.",
        "Lut Priminfo eher für gsundi Persone, wo sälte zum Dokter göhn und gnueg Erspaarts hän, zum im Ärnschtfall di hööcheri Koschtebetailigung z trage. Wär oft in Behandlig isch, fahrt eher mit ere diefe Franchise.",
        "Laut Priminfo eher für gsundi Persone, wo sälte zum Dokter gönd und gnueg Erspaarts händ, zum im Ärnschtfall di höcheri Choschtebeteiligung z träge. Wer oft i Behandlig isch, fahrt eher mit ere tüüfe Franchise.",
        "Lut Priminfo eher für gsundi Persone, wo säute zum Dokter göh u gnue Erspaarts hei, für im Ärnschtfau di höcheri Koschtebeteiligung z trage. Wär hüüfig i Behandlig isch, fahrt eher mit ere töiffe Franchise.",
        "Laut Priminfo eher für gsundi Persone, wo sälte zum Dokter gönd und gnueg Erspaarts händ, zum im Ärnschtfall di höcheri Chostebeteiligung z träge. Wer oft i Behandlig isch, fahrt eher mit ere tüüfe Franchise.",
    )),
    F("css_0060", "franchise_choice_general", "easy", "worried", ["E04"], (
        "Worauf muss ich achten, bevor ich eine hohe Franchise nehme?",
        "Uff was muess i achte, bevor i e hoochi Franchise nimm?",
        "Uf was mues ich achte, bevor ich e hochi Franchise nimme?",
        "Uf was mues i achte, bevor i e höchi Franchise nime?",
        "Uf was muess ich achte, bevor ich e hochi Franchise nimm?",
    ), (
        "Das BAG weist darauf hin, dass man den gewählten Betrag im Krankheitsfall auch aufbringen können muss. Eine höhere Franchise senkt die Prämie, dafür zahlt man bei einer Behandlung zuerst mehr selbst.",
        "S BAG wyyst druff hii, dass me dr gwäält Betrag im Krankhaitsfall au uffbringe kenne muess. E hööcheri Franchise senkt d Prämie, drfür zahlt me bi ere Behandlig zerscht meh sälber.",
        "S BAG wiist druf hii, dass mer de gwählt Betrag im Chrankheitsfall au ufbringe chönne mues. E höcheri Franchise senkt d Prämie, defür zahlt mer bi ere Behandlig zersch meh sälber.",
        "Ds BAG wyst druf hi, dass me dr gwäut Betrag im Chrankheitsfau o mues chönne ufbringe. E höcheri Franchise sänkt d Prämie, derfür zahlt me bi nere Behandlig zersch meh säuber.",
        "S BAG wiist druf hii, dass mer de gwählt Betrag im Chrankheitsfall au mues chöne ufbringe. E höcheri Franchise senkt d Prämie, defür zahlt mer bi ere Behandlig zerscht meh sälber.",
    )),
]
