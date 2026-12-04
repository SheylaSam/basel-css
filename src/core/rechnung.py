"""Rechenfunktion für Franchise und Selbstbehalt.

Rechnen macht Code, nie das Modell (docs/struktur.md, Regel 3).
Nur Standardbibliothek. Alle Beträge in Rappen, damit nichts rundet.

Vereinfachtes Grundmodell der obligatorischen Krankenpflegeversicherung:
1. Zuerst trägt die versicherte Person die Kosten bis die Jahresfranchise
   ausgeschöpft ist.
2. Von den Kosten über der Franchise trägt sie 10 % Selbstbehalt,
   höchstens CHF 700 pro Kalenderjahr (Kinder CHF 350).
3. Den Rest übernimmt die Versicherung.

Nicht abgebildet: Spitalbeitrag (CHF 15 pro Tag), 40 % Selbstbehalt bei
Originalpräparaten, Mutterschaft, Leistungen ohne Kostenbeteiligung.
Das gehört in die Annahmen jeder Antwort (siehe `ANNAHMEN`).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

SELBSTBEHALT_SATZ = 0.10
MAX_SELBSTBEHALT_ERWACHSENE = 700_00  # Rappen
MAX_SELBSTBEHALT_KINDER = 350_00

FRANCHISEN_ERWACHSENE = (300, 500, 1000, 1500, 2000, 2500)
FRANCHISEN_KINDER = (0, 100, 200, 300, 400, 500, 600)

ANNAHMEN = {
    "de": [
        "Vereinfachtes Grundmodell der Grundversicherung für Erwachsene.",
        "Die Rechnung ist von der Versicherung anerkannt.",
        "Ohne Spitalbeitrag und ohne Sonderfälle wie Mutterschaft oder Originalpräparate.",
    ],
    "fr": [
        "Modèle de base simplifié de l'assurance de base pour adultes.",
        "La facture est reconnue par l'assurance.",
        "Sans contribution aux frais hospitaliers ni cas particuliers comme la maternité ou les préparations originales.",
    ],
    "it": [
        "Modello di base semplificato dell'assicurazione di base per adulti.",
        "La fattura è riconosciuta dall'assicurazione.",
        "Senza contributo ai costi ospedalieri né casi particolari come maternità o preparati originali.",
    ],
}


ANNAHME_KURZ = {
    "de": "Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle.",
    "fr": "Je pars du modèle de base simplifié : la facture est reconnue, sans contribution hospitalière ni cas particuliers.",
    "it": "Parto dal modello di base semplificato: la fattura è riconosciuta, senza contributo ospedaliero né casi particolari.",
}

GESPROCHEN = {
    "de": {
        "start": "Bei einer Rechnung von {r} Franken und einer Franchise von {f} Franken:",
        "start_bereits": "Bei einer Rechnung von {r} Franken, einer Franchise von {f} Franken, von der schon {f0} Franken angerechnet sind:",
        "start_kind": "Bei einer Rechnung von {r} Franken für ein Kind, ohne Franchise:",
        "f": "Zuerst zahlen Sie {af} Franken selbst, das ist der noch offene Teil Ihrer Franchise.",
        "f_null": "Ihre Franchise ist schon ausgeschöpft, dafür fällt nichts mehr an.",
        "rest": "Vom Rest, also {rest} Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind {sb} Franken.",
        "rest_cap": "Vom Rest, {rest} Franken, wären es zehn Prozent, aber der Selbstbehalt ist auf {max} Franken pro Jahr begrenzt. Sie zahlen deshalb noch {sb} Franken.",
        "kein_rest": "Die ganze Rechnung fällt unter die Franchise, ein Selbstbehalt kommt noch nicht dazu.",
        "total": "Zusammen zahlen Sie {p} Franken, die Versicherung übernimmt {v} Franken.",
    },
    "fr": {
        "start": "Pour une facture de {r} francs et une franchise de {f} francs :",
        "start_bereits": "Pour une facture de {r} francs et une franchise de {f} francs, dont {f0} francs sont déjà payés :",
        "start_kind": "Pour une facture de {r} francs pour un enfant, sans franchise :",
        "f": "Vous payez d'abord {af} francs vous-même, la part encore ouverte de votre franchise.",
        "f_null": "Votre franchise est déjà épuisée, vous ne payez plus rien à ce titre.",
        "rest": "Sur le reste, soit {rest} francs, vous payez dix pour cent de quote-part, soit {sb} francs.",
        "rest_cap": "Sur le reste, {rest} francs, ce serait dix pour cent, mais la quote-part est plafonnée à {max} francs par an. Vous payez donc encore {sb} francs.",
        "kein_rest": "Toute la facture tombe dans la franchise, il n'y a pas encore de quote-part.",
        "total": "Au total, vous payez {p} francs, l'assurance prend en charge {v} francs.",
    },
    "it": {
        "start": "Con una fattura di {r} franchi e una franchigia di {f} franchi:",
        "start_bereits": "Con una fattura di {r} franchi e una franchigia di {f} franchi, di cui {f0} franchi già pagati:",
        "start_kind": "Con una fattura di {r} franchi per un bambino, senza franchigia:",
        "f": "Prima paga {af} franchi di tasca propria, la parte ancora aperta della franchigia.",
        "f_null": "La franchigia è già esaurita, per questa non paga più nulla.",
        "rest": "Sul resto, cioè {rest} franchi, paga il dieci per cento di aliquota percentuale, cioè {sb} franchi.",
        "rest_cap": "Sul resto, {rest} franchi, sarebbe il dieci per cento, ma l'aliquota è limitata a {max} franchi all'anno. Paga quindi ancora {sb} franchi.",
        "kein_rest": "Tutta la fattura rientra nella franchigia, l'aliquota percentuale non si aggiunge ancora.",
        "total": "In totale paga {p} franchi, l'assicurazione assume {v} franchi.",
    },
}


# Feste Dialektfassungen des Rechenwegs, von Muttersprachlern geschrieben (bs: Andrea).
# Rechnungsantworten baut der Code; mit diesen Sätzen braucht die Mundart keinen Modellaufruf.
GESPROCHEN_DIALEKT = {
    "bs": {
        "start": "Bi ere Rächnig vo {r} Frangge und ere Franchise vo {f} Frangge:",
        "start_bereits": "Bi ere Rächnig vo {r} Frangge und ere Franchise vo {f} Frangge, wo scho {f0} Frangge dervo aagrächnet worde sin:",
        "start_kind": "Bi ere Rächnig vo {r} Frangge für e Kind, ohni Franchise:",
        "f": "Zerscht zahle Si {af} Frangge sälber, das isch dr Rescht vo Ihrer Franchise.",
        "f_null": "Ihri Franchise isch scho uffbruucht, drum kunnt do nüt me drzue.",
        "rest": "Vom Rescht, also {rest} Frangge, zahle Si 10 Prozänt Selbstbehalt, das sin {sb} Frangge.",
        "rest_cap": "Vom Rescht, {rest} Frangge, wärs 10 Prozänt, aber dr Selbstbehalt isch uff {max} Frangge pro Joor begränzt. Si zahle drum numme {sb} Frangge.",
        "kein_rest": "D ganzi Rächnig fallt under d Franchise, e Selbstbehalt kunnt no nit drzue.",
        "total": "Zämme zahle Si {p} Frangge, d Versicherig ibernimmt {v} Frangge.",
        "annahme": "Dbii gang i vom vereifachte Grundmodell us: D Rächnig isch aagno, ohni Spitalbytrag und ohni Sonderfäll.",
        "kein_rat": "Das isch en allgemeini Information, kai verbindligi Beurteilig vo Ihrer Abrächnig.",
    },
}


VOM_REST = {
    "de": ("Vom Rest, also", "Von der Rechnung,", "Vom Rest,"),
    "fr": ("Sur le reste, soit", "Sur la facture,", "Sur le reste,"),
    "it": ("Sul resto, cioè", "Sulla fattura,", "Sul resto,"),
    "bs": ("Vom Rescht, also", "Vo dr Rächnig,", "Vom Rescht,"),
}


class Rechenfehler(ValueError):
    """Ungültige Eingabe, etwa eine negative Rechnung."""


@dataclass(frozen=True)
class Ergebnis:
    rechnung: float
    franchise: float
    franchise_bereits: float
    selbstbehalt_bereits: float
    kind: bool
    # Ergebnis
    anteil_franchise: float
    rest_nach_franchise: float
    anteil_selbstbehalt: float
    selbstbehalt_gedeckelt: bool
    anteil_person: float
    anteil_versicherung: float
    franchise_offen_danach: float
    selbstbehalt_offen_danach: float

    def als_dict(self) -> dict:
        return asdict(self)

    def zahlen(self) -> set[str]:
        """Alle Beträge, die eine Antwort enthalten muss, im Format chf()."""
        werte = {
            self.rechnung,
            self.anteil_franchise,
            self.anteil_selbstbehalt,
            self.anteil_person,
            self.anteil_versicherung,
        }
        return {chf(w) for w in werte}


def _rappen(betrag: float | int | str) -> int:
    if isinstance(betrag, str):
        betrag = betrag.replace("'", "").replace("’", "").replace(" ", "").replace(",", ".")
    try:
        wert = round(float(betrag) * 100)
    except (TypeError, ValueError) as e:
        raise Rechenfehler(f"keine Zahl: {betrag!r}") from e
    if wert < 0:
        raise Rechenfehler(f"negativer Betrag: {betrag!r}")
    return wert


def berechne(
    rechnung: float | int | str,
    franchise: float | int | str,
    franchise_bereits: float | int | str = 0,
    selbstbehalt_bereits: float | int | str = 0,
    kind: bool = False,
) -> Ergebnis:
    """Teilt eine anerkannte Rechnung auf versicherte Person und Versicherung auf.

    franchise_bereits: im laufenden Kalenderjahr schon an die Franchise angerechnet.
    selbstbehalt_bereits: im laufenden Kalenderjahr schon bezahlter Selbstbehalt.

    Kontrollwert: berechne(1000, 300) -> Person 370, Versicherung 630.
    """
    r = _rappen(rechnung)
    f = _rappen(franchise)
    f0 = min(_rappen(franchise_bereits), f)
    max_sb = MAX_SELBSTBEHALT_KINDER if kind else MAX_SELBSTBEHALT_ERWACHSENE
    s0 = min(_rappen(selbstbehalt_bereits), max_sb)

    anteil_franchise = min(r, f - f0)
    rest = r - anteil_franchise
    sb_roh = round(rest * SELBSTBEHALT_SATZ)
    sb_offen = max_sb - s0
    anteil_sb = min(sb_roh, sb_offen)
    person = anteil_franchise + anteil_sb

    return Ergebnis(
        rechnung=r / 100,
        franchise=f / 100,
        franchise_bereits=f0 / 100,
        selbstbehalt_bereits=s0 / 100,
        kind=kind,
        anteil_franchise=anteil_franchise / 100,
        rest_nach_franchise=rest / 100,
        anteil_selbstbehalt=anteil_sb / 100,
        selbstbehalt_gedeckelt=sb_roh > sb_offen,
        anteil_person=person / 100,
        anteil_versicherung=(r - person) / 100,
        franchise_offen_danach=(f - f0 - anteil_franchise) / 100,
        selbstbehalt_offen_danach=(sb_offen - anteil_sb) / 100,
    )


def chf(betrag: float) -> str:
    """Schweizer Schreibweise: 1'000, 370, 12.50."""
    rappen = round(betrag * 100)
    franken, rest = divmod(rappen, 100)
    ganz = f"{franken:,}".replace(",", "'")
    return ganz if rest == 0 else f"{ganz}.{rest:02d}"


SCHRITTE = {
    "de": {
        "f": "1. Franchise: Von der Rechnung über CHF {r} zahlen Sie zuerst CHF {af} selbst{f_info}.",
        "f_info": ", bis Ihre Franchise von CHF {f} ausgeschöpft ist",
        "rest": "2. Selbstbehalt: Vom Rest (CHF {rest}) zahlen Sie 10 %, also CHF {sb}.",
        "rest_cap": "2. Selbstbehalt: Vom Rest (CHF {rest}) wären es 10 %, aber die Jahresobergrenze ist erreicht. Sie zahlen noch CHF {sb}.",
        "kein_rest": "2. Selbstbehalt: Es bleibt nichts über der Franchise, also fällt noch kein Selbstbehalt an.",
        "total": "3. Zusammen zahlen Sie CHF {p}. Die Versicherung übernimmt CHF {v}.",
    },
    "fr": {
        "f": "1. Franchise : sur la facture de CHF {r}, vous payez d'abord CHF {af} vous-même{f_info}.",
        "f_info": ", jusqu'à épuisement de votre franchise de CHF {f}",
        "rest": "2. Quote-part : sur le reste (CHF {rest}), vous payez 10 %, soit CHF {sb}.",
        "rest_cap": "2. Quote-part : sur le reste (CHF {rest}), ce serait 10 %, mais le plafond annuel est atteint. Vous payez encore CHF {sb}.",
        "kein_rest": "2. Quote-part : il ne reste rien au-delà de la franchise, donc pas encore de quote-part.",
        "total": "3. Au total, vous payez CHF {p}. L'assurance prend en charge CHF {v}.",
    },
    "it": {
        "f": "1. Franchigia: della fattura di CHF {r} paga prima CHF {af} di tasca propria{f_info}.",
        "f_info": ", fino a esaurimento della sua franchigia di CHF {f}",
        "rest": "2. Aliquota percentuale: sul resto (CHF {rest}) paga il 10 %, cioè CHF {sb}.",
        "rest_cap": "2. Aliquota percentuale: sul resto (CHF {rest}) sarebbe il 10 %, ma il limite annuo è raggiunto. Paga ancora CHF {sb}.",
        "kein_rest": "2. Aliquota percentuale: non resta nulla oltre la franchigia, quindi non c'è ancora aliquota.",
        "total": "3. In totale paga CHF {p}. L'assicurazione assume CHF {v}.",
    },
}


def rechenweg(e: Ergebnis, sprache: str = "de", gesprochen: bool = False) -> list[str]:
    """Der Rechenweg in Sätzen. Diese Sätze sind die Wahrheit für die Antwort.

    gesprochen=True: ohne Nummerierung und «CHF», zum Vorlesen."""
    if gesprochen:
        return _gesprochen(e, sprache)
    t = SCHRITTE.get(sprache, SCHRITTE["de"])
    f_info = t["f_info"].format(f=chf(e.franchise)) if e.anteil_franchise > 0 else ""
    zeilen = [t["f"].format(r=chf(e.rechnung), af=chf(e.anteil_franchise), f_info=f_info)]
    if e.rest_nach_franchise <= 0:
        zeilen.append(t["kein_rest"])
    elif e.selbstbehalt_gedeckelt:
        zeilen.append(t["rest_cap"].format(rest=chf(e.rest_nach_franchise), sb=chf(e.anteil_selbstbehalt)))
    else:
        zeilen.append(t["rest"].format(rest=chf(e.rest_nach_franchise), sb=chf(e.anteil_selbstbehalt)))
    zeilen.append(t["total"].format(p=chf(e.anteil_person), v=chf(e.anteil_versicherung)))
    return zeilen


def rechenweg_dialekt(e: Ergebnis, dialekt: str) -> str | None:
    """Ganze Rechnungsantwort im Dialekt aus festen Sätzen, oder None, wenn es für den Dialekt keine gibt."""
    t = GESPROCHEN_DIALEKT.get(dialekt)
    if not t:
        return None
    return " ".join(_gesprochen(e, dialekt) + [t["annahme"], t["kein_rat"]])


def _gesprochen(e: Ergebnis, sprache: str) -> list[str]:
    t = GESPROCHEN_DIALEKT.get(sprache) or GESPROCHEN.get(sprache, GESPROCHEN["de"])
    if e.kind and e.franchise == 0:
        start = t["start_kind"].format(r=chf(e.rechnung))
    elif e.franchise_bereits > 0 and e.franchise_bereits < e.franchise:
        start = t["start_bereits"].format(r=chf(e.rechnung), f=chf(e.franchise), f0=chf(e.franchise_bereits))
    else:
        start = t["start"].format(r=chf(e.rechnung), f=chf(e.franchise))
    zeilen = [start]
    if e.anteil_franchise > 0:
        zeilen.append(t["f"].format(af=chf(e.anteil_franchise)))
    elif e.franchise > 0:
        zeilen.append(t["f_null"])
    if e.rest_nach_franchise <= 0:
        zeilen.append(t["kein_rest"])
    else:
        if e.selbstbehalt_gedeckelt:
            max_sb = (MAX_SELBSTBEHALT_KINDER if e.kind else MAX_SELBSTBEHALT_ERWACHSENE) / 100
            satz = t["rest_cap"].format(rest=chf(e.rest_nach_franchise), max=chf(max_sb), sb=chf(e.anteil_selbstbehalt))
        else:
            satz = t["rest"].format(rest=chf(e.rest_nach_franchise), sb=chf(e.anteil_selbstbehalt))
        if e.anteil_franchise == 0:
            satz = satz.replace(VOM_REST[sprache][0], VOM_REST[sprache][1]).replace(VOM_REST[sprache][2], VOM_REST[sprache][1])
        zeilen.append(satz)
    zeilen.append(t["total"].format(p=chf(e.anteil_person), v=chf(e.anteil_versicherung)))
    return zeilen
