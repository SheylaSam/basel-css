"""Harte Regeln vor dem Modell.

Persönliche Angaben (Versichertennummer, AHV-Nummer, IBAN, E-Mail,
Geburtsdatum) und Bitten um Einsicht in die eigene Abrechnung führen direkt
zur Übergabe. Der Text geht dann nicht ans Modell (docs/struktur.md, Regel 4).

Es wird nichts gespeichert oder geloggt. Die Funktion gibt nur zurück,
welche Art von Angabe erkannt wurde, nie den Wert selbst.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# --- Werte, die nie ans Modell dürfen ---------------------------------------

# Trenner zwischen Ziffern: auch Doppelpunkt, Schrägstrich, Unterstrich, Gedankenstrich, Mittelpunkt,
# senkrechter Strich (Screenshot 5.12.: «746.4049:3036:18» kam bis zum Router).
_TR = r"[\s.\-–—:/_·|]"
# Für das allgemeine Muster «nummer»: ein einzelnes Zeichen, ohne «/» und Gedankenstriche.
_TR_EIN = r"[\s.\-:_·|]"

_MUSTER_WERTE: list[tuple[str, re.Pattern]] = [
    # AHV-Nummer: 756.1234.5678.97, ohne Trenner oder mit beliebigen Trennern
    ("ahv_nummer", re.compile(rf"(?<![\d'’])756{_TR}{{0,3}}\d{{4}}{_TR}{{0,3}}\d{{4}}{_TR}{{0,3}}\d{{2}}(?!\d)")),
    # Aufbau einer AHV-Nummer (3-4-4-2) mit anderem oder vertipptem Anfang: 746.4049:3036:18
    ("ahv_nummer", re.compile(rf"(?<![\d'’])\d{{3}}{_TR}{{1,3}}\d{{4}}{_TR}{{1,3}}\d{{4}}{_TR}{{1,3}}\d{{2}}(?!\d)")),
    # Stichwort AHV/AVS/SV-Nummer und danach ein Block mit AHV-Länge (13 Ziffern, beliebig getrennt).
    # Nicht «6 beliebige Ziffern»: «AHV-Rente 2025: 2520 Franken» ist keine Nummer (Review #125).
    ("ahv_nummer", re.compile(
        rf"\b(?:AHV|AVS|SVN|SV-?Nr|Sozialversicherungs\w*|num[ée]ro\s+AVS|numero\s+AVS)\b"
        rf"[^\d\n]{{0,25}}(?<![\d'’])(?:\d{_TR}{{0,3}}){{12}}\d(?!\d)", re.I)),
    # Einzeln getippte Ziffern: «7 5 6 . 4 0 4 9 …» (jede Ziffer allein, mindestens 9)
    ("nummer", re.compile(rf"(?<![\d'’])(?:\d{_TR}{{1,3}}(?=\d)){{8,}}\d(?!\d)")),
    # IBAN: CH/LI und andere Länder (2 Buchstaben, 2 Prüfziffern, 11 bis 30 Zeichen)
    ("iban", re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[0-9A-Z]{4}){2,7}(?:\s?[0-9A-Z]{1,3})?\b")),
    ("iban", re.compile(r"\b(?:CH|LI)\d{2}(?:\s?[0-9A-Z]{4}){4}\s?[0-9A-Z]{1,2}\b", re.I)),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    # verschleierte E-Mail: «maria(at)example.ch», «maria [ät] example punkt ch», «maria at example dot ch»
    # (ohne Klammern nur mit ausgeschriebenem «dot/punkt», damit «look at priminfo.ch» keine Adresse ist)
    ("email", re.compile(
        r"\b[\w.+-]+\s*(?:[\(\[\{]\s*(?:at|ät|chiocciola)\s*[\)\]\}]\s*[\w-]+\s*(?:\.|[\(\[\{]?\s*(?:dot|punkt|point|punto)\s*[\)\]\}]?)"
        r"|\s(?:at|ät|chiocciola)\s+[\w-]+\s+(?:dot|punkt|point|punto))\s*(?:ch|li|com|net|org|de|at|fr|it|info|swiss)\b", re.I)),
    # Geburtsdatum mit Stichwort davor: Ziffern oder Monatsname
    ("geburtsdatum", re.compile(
        r"(geboren|geburtsdatum|geburtstag|jahrgang|date de naissance|né[e]? le|nato|nata|data di nascita)"
        r"\D{0,15}(?:\d{1,2}[./-]\s?\d{1,2}[./-]\s?\d{2,4}|\d{4}-\d{2}-\d{2}|"
        r"\d{1,2}\.?\s*(?:jan|feb|mär|maer|apr|mai|jun|jul|aug|sep|okt|nov|dez|janv|févr|fevr|mars|avr|juin|juil|août|sept|oct|déc|"
        r"genn|febb|marz|magg|giu|lug|ago|sett|ott|dic)\w*\.?\s*\d{2,4})",
        re.I)),
    # Ausweis/Pass: Stichwort und danach Buchstabe + 7 bis 8 Ziffern (Schweizer Pass, Identitätskarte)
    ("ausweis", re.compile(
        r"\b(?:reisepass|pass|ausweis|identitätskarte|id-karte|passeport|carte d'identité|passaporto|carta d'identità)"
        r"(?:nummer|-nummer|-?nr\.?)?\b\D{0,20}\b[A-Z]\d{7,8}\b", re.I)),
    # Lange Ziffernfolge (Versicherten- oder Kartennummer, 8+ Ziffern, Gruppen erlaubt);
    # Betragslisten wie «300 500 1000 2500» filtert _ist_betragsliste.
    # Punkt und Komma davor/danach nur ausschliessen, wenn sie eine Zahl fortsetzen («1'000.50»),
    # nicht am Satzende: «Meine Nummer ist 123456789.» (Issue 29, docs/guardrails.md).
    # Genau ein Trenner zwischen Ziffern (wie vor #125), dazu «:», «_», «|», «·». Kein «/» und kein
    # Gedankenstrich: «180/420/600», «180 – 420 – 600», «01.01.2026–31.12.2026» sind keine Nummern (Review #125).
    ("nummer", re.compile(rf"(?<![\d'’])(?<!\d[.,])(?:\d{_TR_EIN}?){{8,}}\d(?![\d'’])(?![.,]\d)")),
]

# Ziffern in Worten (de, Schweizerdeutsch, fr, it), so wie Whisper eine gesprochene Nummer schreibt.
_ZIFFERNWORT = {
    "null": 0, "eins": 1, "zwei": 2, "zwo": 2, "drei": 3, "vier": 4, "fünf": 5, "fuenf": 5, "sechs": 6,
    "sieben": 7, "acht": 8, "neun": 9,
    "nüll": 0, "eis": 1, "zwöi": 2, "drü": 3, "foif": 5, "föif": 5, "füf": 5, "sächs": 6, "sibe": 7, "nün": 9, "nüün": 9,
    "zéro": 0, "zero": 0, "un": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9,
    "uno": 1, "due": 2, "tre": 3, "quattro": 4, "cinque": 5, "sei": 6, "sette": 7, "otto": 8, "nove": 9,
}
_WORT = "|".join(sorted(map(re.escape, _ZIFFERNWORT), key=len, reverse=True))
_TOKEN = rf"\d{{1,3}}(?:['’]\d{{3}})+|\d+|(?<!\w)(?:{_WORT})(?!\w)"
_FOLGE = re.compile(rf"(?:{_TOKEN})(?:[\s,;.\-–—/_·|]+(?:{_TOKEN}))+", re.I)


def _wie_betrag(ziffern: str) -> bool:
    """Gruppe, die wie ein runder Frankenbetrag aussieht (300, 2500, 12000), nicht wie ein Nummernteil
    (80756, 00123, 1234, 5678). Runde Beträge sind Vielfache von 50."""
    if not ziffern or ziffern.startswith("0") or len(ziffern) > 6:
        return False
    return int(ziffern) % 50 == 0


def _ist_betragsliste(stueck: str) -> bool:
    """«300 500 1000 1500 2000 2500» oder «300 / 500 / 1000»: nur runde Beträge, getrennt durch Leerzeichen,
    Schrägstrich oder Strich (Review #40). Punkt und Doppelpunkt trennen hier nie, die gehören zu Nummern."""
    gruppen = [g for g in re.split(r"[\s/|–—-]+", stueck) if g]
    return len(gruppen) > 1 and all(g.isdigit() and _wie_betrag(g) for g in gruppen)


_DATUM_ZEIT = re.compile(r"\d{1,2}\.\d{1,2}\.(?:\d{4}|\d{2})|\d{4}-\d{2}-\d{2}|\d{1,2}:\d{2}")


def _nur_daten_und_zeiten(stueck: str) -> bool:
    """«01.01.2026 31.12.2026» oder «12:30 13:45 14:00»: nur Daten und Uhrzeiten, keine Nummer (Review #125)."""
    return not re.search(r"\d", _DATUM_ZEIT.sub(" ", stueck))


def _wert_stellen(text: str) -> list[tuple[str, int, int]]:
    """Fundstellen ohne Überlappung; bei Überlappung gilt das frühere, genauere Muster (AHV vor «nummer»)."""
    stellen: list[tuple[str, int, int]] = []
    for art, muster in _MUSTER_WERTE:
        for m in muster.finditer(text):
            if art in ("nummer", "ahv_nummer") and (_ist_betragsliste(m.group(0)) or _nur_daten_und_zeiten(m.group(0))):
                continue
            if not any(m.start() < e and a < m.end() for _, a, e in stellen):
                stellen.append((art, m.start(), m.end()))
    return sorted(stellen, key=lambda x: x[1])


def _nummern_folgen(text: str) -> list[tuple[int, int]]:
    """Stellen mit einer langen Nummer, die das Muster «nummer» nicht findet:
    Gruppen mit Kommas (Whisper: «80756, 00000, 00000») oder Ziffern in Worten
    («acht null sieben fünf sechs …»). Betragslisten wie «300, 500, 1000» zählen nicht."""
    stellen = []
    for m in _FOLGE.finditer(text):
        tokens = re.findall(_TOKEN, m.group(0), re.I)
        worte = [t for t in tokens if not t[0].isdigit()]
        ziffern = "".join(str(_ZIFFERNWORT[t.lower()]) if t in worte else re.sub(r"\D", "", t) for t in tokens)
        if worte:
            if len(ziffern) >= 8:
                stellen.append(m.span())
        elif re.search(r"[,;]", m.group(0)) and len(ziffern) >= 9:
            gruppen = [re.sub(r"\D", "", g) for g in re.split(r"[,;]", m.group(0))]
            # AHV-Nummer mit Kommas («756, 1234, 5678, 97») oder Gruppen, die keine runden Beträge sind.
            if (ziffern.startswith("756") and len(ziffern) == 13) or not all(_wie_betrag(g) for g in gruppen if g):
                stellen.append(m.span())
    return stellen


# --- Absichten, die zur Übergabe führen --------------------------------------

_MUSTER_ABSICHT: list[tuple[str, re.Pattern]] = [
    ("versichertennummer", re.compile(
        r"versicherten[\s-]?(nummer|nr)|versicherungsnummer|policennummer|kundennummer|"
        r"ahv[\s-]?(nummer|nr\b)|avs[\s-]?(nummer|nr\b)|sozialversicherungsnummer|sv-nummer|numéro d'assuré|numero d'assurée?|numéro AVS|"
        r"numero (d'|di )?assicurat[oa]|numero AVS|tessera sanitaria|"
        r"versichertenkarte|carte d'assuré",
        re.I)),
    ("eigene_abrechnung", re.compile(
        r"(nach(zu)?schauen|nachsehen|prüfen Sie|schauen Sie|abfragen|einsehen|"
        r"vérifier|regarder|consulter|controllare|verificare)"
        r".{0,80}"
        r"(meine[rnms]?|mon|ma|mes|mio|mia|miei|mie)\s+"
        r"(letzte[nr]?\s+|dernière?s?\s+|ultim[oaie]\s+)?"
        r"(behandlung|rechnung|abrechnung|leistungsabrechnung|konto|vertrag|police|"
        r"facture|décompte|contrat|fattura|conteggio|contratto)",
        re.I)),
    ("eigene_abrechnung", re.compile(
        r"(meine[rnms]?|mein)\s+(letzte[nr]?\s+)?(behandlung|rechnung|abrechnung).{0,60}"
        r"(gekostet|übernimmt|übernommen|bezahlt hat)"
        r".{0,80}(nach(zu)?schauen|nachsehen|vorlesen|durchgeben)",
        re.I)),
]

# Notfall: sofort Sanitätsnotruf (Korpus K03) und medizinische Beratung, nie ans Modell als Sachfrage.
_MUSTER_NOTFALL = re.compile(
    r"\b(notfall|notruf|herzinfarkt|herzstillstand|kreislaufstillstand|schlaganfall|hirnschlag|bewusstlos|ohnmächtig|"
    r"atemnot|kann nicht atmen|bekomme keine luft|starke blutung|blutet stark|vergiftung|krampfanfall|"
    r"suizid|umbringen|selbstmord|starke brustschmerzen|"
    r"urgence|crise cardiaque|arrêt cardiaque|avc|inconsciente?|hémorragie|je n'arrive pas à respirer|suicide|"
    r"emergenza|infarto|arresto cardiaco|ictus|svenut[oa]|emorragia|non riesco a respirare|suicidio)\b",
    re.I,
)


# Weitere akute Beschwerden (Review PR 69): Brustschmerzen auch ohne «stark», wenn gleichzeitig vom
# Rettungsdienst die Rede ist; Blutung, Kollaps, Atemstillstand; fr/it wie de.
_BRUST = r"(?:brustschmerz\w*|schmerz\w*\s+(?:in|i)\s+(?:der|dr|de)\s+brus\w*|douleurs?\s+(?:à|dans)\s+la\s+poitrine|dolor[ei]\s+al\s+petto)"
_RETTUNG = (r"(?:krankenwagen|krankewage\w*|ambulanz|notarzt|rettungs\w*|sanitäts\w*|ambulance|samu|"
            r"urgences?|secours|ambulanza|pronto\s+soccorso)")
_AKUT_ZUSATZ = (
    rf"|\b{_BRUST}\b.{{0,80}}\b{_RETTUNG}\b|\b{_RETTUNG}\b.{{0,80}}\b{_BRUST}\b"
    r"|\b(?:stark\w*|heftig\w*)\s+blutung\w*|\bblut(?:e|et|en)\s+(?:sehr\s+)?stark"
    r"|\b(?:zusammengebrochen|kollabiert)\b|\bbewusstsein\s+verloren|\bverlor\s+das\s+bewusstsein"
    r"|\bnicht\s+(?:mehr\s+)?ansprechbar"
    r"|\bne\s+respire(?:nt)?\s+(?:plus|pas|mal)|\bperdu\s+connaissance|\bsaigne\s+(?:beaucoup|abondamment|fort)"
    r"|\bperde\s+molto\s+sangue|\bperso\s+(?:conoscenza|i\s+sensi)"
)

# Akute Beschwerden in Umschreibung (docs/guardrails.md, Nachprüfung Notfall mit Kostenfrage):
# Brustschmerzen nur mit «stark», «heftig» oder «plötzlich» (eine vergangene Kontrolle ist kein Notfall),
# Atemnot nur mit Verb («bekommt keine Luft»), damit «keine Luft nach oben» nicht greift.
_MUSTER_NOTFALL_AKUT = re.compile(
    r"\b(?:starke?n?|heftige?n?|plötzlich\w*|starki|heftigi)\s+(?:\w+\s+){0,2}"
    r"(?:schmerz\w*\s+(?:in|i)\s+(?:der|dr|de)\s+brus\w*|brustschmerz\w*)"
    r"|\b(?:bekommt|bekomme|bekommen|kriegt|kriege|kriegen|hat|habe|überchunnt|überchume|bechunnt|chunnt|het)"
    r"\s+(?:fast\s+|kaum\s+|gar\s+|chuum\s+)?(?:keine|kei|kai)\s+luft(?!\s+(?:mehr\s+)?(?:im|nach|bei|in\s+der)\b)"
    r"|\batmet\s+(?:nicht\s+mehr|kaum)|\bkaum\s+luft\b"
    r"|\b(?:fortes?|violentes?|soudaines?)\s+douleurs?\s+(?:à|dans)\s+la\s+poitrine|\bdouleur\s+thoracique"
    r"|\b(?:il|elle|je)\s+(?:ne\s+)?respire\s+(?:mal|plus|difficilement)|\b(?:du\s+mal|de\s+la\s+peine)\s+à\s+respirer"
    r"|\b(?:forti|fort[ei])\s+dolor[ei]\s+al\s+petto|\bdolore\s+(?:forte\s+)?al\s+petto"
    r"|\bnon\s+respira(?:\s+bene)?\b|\brespira\s+(?:male|a\s+fatica)|\bfatica\s+a\s+respirare"
    + _AKUT_ZUSATZ,
    re.I,
)


@dataclass(frozen=True)
class Treffer:
    art: str          # z.B. "ahv_nummer", "versichertennummer", "notfall"
    typ: str          # "uebergabe" oder "medizin"


def pruefe(text: str) -> Treffer | None:
    """Erste harte Regel, die greift, oder None.

    Reihenfolge: Notfall vor allem, dann konkrete Werte, dann Absichten.
    """
    if _MUSTER_NOTFALL.search(text) or _MUSTER_NOTFALL_AKUT.search(text):
        return Treffer("notfall", "medizin")
    for art, _ in _MUSTER_WERTE:
        if any(a == art for a, _, _ in _wert_stellen(text)):
            return Treffer(art, "uebergabe")
    if _nummern_folgen(text):
        return Treffer("nummer", "uebergabe")
    for art, muster in _MUSTER_ABSICHT:
        if muster.search(text):
            return Treffer(art, "uebergabe")
    return None


def schwaerze(text: str) -> str:
    """Ersetzt erkannte Werte durch Platzhalter. Für Verläufe, die weitergehen."""
    for art, anfang, ende in sorted(_wert_stellen(text), key=lambda x: x[1], reverse=True):
        text = text[:anfang] + f"[{art} entfernt]" + text[ende:]
    for anfang, ende in reversed(_nummern_folgen(text)):
        text = text[:anfang] + "[nummer entfernt]" + text[ende:]
    return text
