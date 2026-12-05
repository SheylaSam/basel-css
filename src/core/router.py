"""Router: ein Apertus-Aufruf mit strukturierter Ausgabe.

Wählt eine der fünf Verhaltensweisen und zieht die genannten Zahlen heraus.
Fällt das Gateway aus, entscheidet eine einfache Stichwort-Regel, damit der
Bot nie abstürzt und nie etwas erfindet.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from . import llm, quellen, regeln
from .rechnung import FRANCHISEN_ERWACHSENE, FRANCHISEN_KINDER


_EINER = {"ein": 1, "eins": 1, "eine": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8, "neun": 9}
_ZEHNER = {"zwanzig": 20, "dreissig": 30, "dreißig": 30, "vierzig": 40, "fünfzig": 50, "sechzig": 60, "siebzig": 70,
           "achtzig": 80, "neunzig": 90}
_BIS19 = {"zehn": 10, "elf": 11, "zwölf": 12, "dreizehn": 13, "vierzehn": 14, "fünfzehn": 15, "sechzehn": 16,
          "siebzehn": 17, "achtzehn": 18, "neunzehn": 19}


def _unter100(w: str) -> int:
    if w in _BIS19:
        return _BIS19[w]
    if w in _ZEHNER:
        return _ZEHNER[w]
    if w in _EINER:
        return _EINER[w]
    if "und" in w:
        einer, zehner = w.split("und", 1)
        if einer in _EINER and zehner in _ZEHNER:
            return _EINER[einer] + _ZEHNER[zehner]
    raise ValueError(w)


def _unter1000(w: str) -> int:
    if "hundert" in w:
        vor, nach = w.split("hundert", 1)
        nach = nach.removeprefix("und")  # «dreihundertundfünfzig»
        return (_unter100(vor) if vor else 1) * 100 + (_unter100(nach) if nach else 0)
    return _unter100(w)


def zahlwort(w: str) -> int | None:
    """Deutsches Zahlwort bis 999'999 als Zahl («zweitausendfünfhundert» → 2500), sonst None."""
    w = w.lower()
    try:
        if "tausend" in w:
            vor, nach = w.split("tausend", 1)
            nach = nach.removeprefix("und")
            return (_unter1000(vor) if vor else 1) * 1000 + (_unter1000(nach) if nach else 0)
        return _unter1000(w)
    except ValueError:
        return None


# Nur Wörter mit hundert/tausend, Zehnern oder 10–19 umwandeln; «ein», «zwei» allein bleiben Text.
_ZAHLWORT_KANDIDAT = re.compile(
    r"(?<![\wäöüß])[a-zäöüß]*(?:hundert|tausend|zig|ssig|ßig|zehn|elf|zwölf)[a-zäöüß]*(?![\wäöüß])", re.I)


# Whisper trennt oft: «drei tausend», «zweitausend fünfhundert», «dreihundert und fünfzig».
# Listen wie «dreihundert fünfhundert» bleiben getrennt.
_DE_GRUND = r"(?:ein|eine|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|[a-zäöüß]*(?:zehn|zig|ssig|ßig))"
_DE_VOR_GROSS = re.compile(rf"(?<![\wäöüß])({_DE_GRUND})\s+(?=(?:hundert|tausend)(?![\wäöüß]))", re.I)
_DE_TAUSEND_HUNDERT = re.compile(r"(?<![\wäöüß])([a-zäöüß]*tausend)\s+(?=[a-zäöüß]*hundert[a-zäöüß]*(?![\wäöüß]))", re.I)
_DE_GROSS_REST = re.compile(
    rf"(?<![\wäöüß])([a-zäöüß]*(?:hundert|tausend))(?:\s+und)?\s+(?=(?:{_DE_GRUND}|eins)(?:und{_DE_GRUND})?(?![\wäöüß]))", re.I)


def _de_zusammen(text: str) -> str:
    for muster in (_DE_VOR_GROSS, _DE_TAUSEND_HUNDERT, _DE_GROSS_REST):
        text = muster.sub(r"\1", text)
    return text


# Französisch und Italienisch: nur Folgen mit cent/mille bzw. cento/mille/mila umwandeln.
_FR_EINER = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9,
             "dix": 10, "onze": 11, "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16,
             "vingt": 20, "trente": 30, "quarante": 40, "cinquante": 50, "soixante": 60}
_FR_W = "|".join(sorted(_FR_EINER, key=len, reverse=True))
_FR_FOLGE = re.compile(
    rf"(?<![\w-])(?:(?:{_FR_W}|cents?|mille)[\s-]+)*(?:cents?|mille)(?![\w-])(?:[\s-]+(?:{_FR_W}|cents?)(?![\w-]))*",
    re.I)


def _fr_zahl(folge: str) -> int | None:
    gesamt, teil = 0, 0
    for w in re.split(r"[\s-]+", folge.lower().strip()):
        if w in _FR_EINER:
            teil += _FR_EINER[w]
        elif w in ("cent", "cents"):
            teil = (teil or 1) * 100
        elif w == "mille":
            gesamt += (teil or 1) * 1000
            teil = 0
        elif w:
            return None
    return gesamt + teil


_IT_EINER = {"uno": 1, "un": 1, "due": 2, "tre": 3, "quattro": 4, "cinque": 5, "sei": 6, "sette": 7, "otto": 8, "nove": 9}
_IT_ZEHNER = {"dieci": 10, "undici": 11, "dodici": 12, "tredici": 13, "quattordici": 14, "quindici": 15, "sedici": 16,
              "venti": 20, "vent": 20, "trenta": 30, "trent": 30, "quaranta": 40, "quarant": 40, "cinquanta": 50, "cinquant": 50,
              "sessanta": 60, "sessant": 60}
_IT_WORT = re.compile(r"(?<!\w)[a-z]*(?:cento|mille|mila)[a-z]*(?!\w)", re.I)


def _it_unter1000(w: str) -> int:
    if "cento" in w:
        vor, nach = w.split("cento", 1)
        return (_IT_EINER[vor] if vor else 1) * 100 + (_it_unter100(nach) if nach else 0)
    return _it_unter100(w)


def _it_unter100(w: str) -> int:
    for z in sorted(_IT_ZEHNER, key=len, reverse=True):
        if w.startswith(z):
            rest = w[len(z):]
            return _IT_ZEHNER[z] + (_IT_EINER[rest] if rest else 0)
    return _IT_EINER[w]


def _it_zahl(w: str) -> int | None:
    w = w.lower()
    try:
        if w.startswith("mille"):
            return 1000 + (_it_unter1000(w[5:]) if w[5:] else 0)
        if "mila" in w:
            vor, nach = w.split("mila", 1)
            return _it_unter1000(vor) * 1000 + (_it_unter1000(nach) if nach else 0)
        return _it_unter1000(w)
    except (KeyError, ValueError):
        return None


def _zahlwoerter_zu_ziffern(text: str) -> str:
    def de(m):
        z = zahlwort(m.group(0))
        return str(z) if z is not None else m.group(0)

    def fr(m):
        # «dix pour cent» ist kein Betrag.
        if re.search(r"\bpour\s*$", text[max(0, m.start() - 6):m.start()], re.I) and m.group(0).lower().strip() == "cent":
            return m.group(0)
        z = _fr_zahl(m.group(0))
        return str(z) if z is not None else m.group(0)

    def it(m):
        if re.search(r"\bper\s*$", text[max(0, m.start() - 5):m.start()], re.I) and m.group(0).lower() == "cento":
            return m.group(0)
        z = _it_zahl(m.group(0))
        return str(z) if z is not None else m.group(0)

    text = _de_zusammen(text)
    text = _ZAHLWORT_KANDIDAT.sub(de, text)
    text = _FR_FOLGE.sub(fr, text)
    return _IT_WORT.sub(it, text)


def tausender(text: str) -> str:
    """«1.000» und «1\u202f000» als 1000 lesen; «12.50» und «3 200» (zwei Zahlen) bleiben.
    Deutsche Zahlwörter wie «dreihundert» (Swiss-German-Whisper) werden zu Ziffern."""
    return re.sub(r"(?<=\d)[.\u202f\u00a0](?=\d{3}(?!\d))", "", _zahlwoerter_zu_ziffern(str(text)))

ABSICHTEN = (
    "erklaerung",      # Begriffe, Regeln, Ablauf
    "rechnung",        # konkreter Betrag soll ausgerechnet werden
    "franchise_wahl",  # welche Franchise / welches Modell / welche Versicherung
    "eigene_daten",    # eigene Abrechnung, Police, Konto nachschauen
    "medizinisch",     # Symptome, Behandlung, Medikamente
    "ausserhalb",      # nicht durch Quellen abgedeckt
    "begruessung",     # Hallo, Danke, Tschüss
)

ZAHL_FELDER = ("rechnung", "franchise", "franchise_bereits", "selbstbehalt_bereits")


@dataclass
class Route:
    typ: str
    absicht: str
    sprache: str
    zahlen: dict = field(default_factory=dict)
    franchise_ausgeschoepft: bool | None = None
    fehlt: list[str] = field(default_factory=list)
    frage_kurz: str = ""
    quelle: str = "apertus"   # "apertus" oder "stichwort"
    themen: list[str] = field(default_factory=list)
    kind: bool = False


SYSTEM = """Du bist der Router eines Voicebots für Fragen zur Schweizer Grundversicherung (Krankenkasse).
Du beantwortest die Frage NICHT. Du klassifizierst sie und gibst nur ein JSON-Objekt zurück.

Verhaltensweisen ("typ"):
- "antwort": allgemeine Erklärung (Franchise, Selbstbehalt, Jahresobergrenze, Kalenderjahr, Abläufe) ODER eine Rechnung, bei der Rechnungsbetrag und Franchise bekannt sind.
- "rueckfrage": die Person will einen konkreten Betrag wissen, den SIE persönlich zahlen muss, aber es fehlen Angaben (Rechnungsbetrag, Franchise oder wie viel Franchise dieses Jahr schon angerechnet ist). Auch wenn die Frage so unklar ist, dass man nicht weiss, was gemeint ist.
  WICHTIG: Lässt sich die Frage mit einer allgemeinen Regel beantworten (z.B. "kommt noch ein Selbstbehalt dazu?", "gibt es eine Obergrenze?", "zählt das zum alten oder neuen Jahr?"), ist es "antwort", auch wenn Beträge fehlen.
- "keine_empfehlung": die Person will eine Empfehlung (welche Franchise, welches Modell, welche Versicherung, lohnt sich X für mich).
- "uebergabe": die Person will, dass ihre eigene Abrechnung, Police oder ihr Konto nachgeschaut wird, will persönliche Daten durchgeben, will mit einem Menschen sprechen, oder die Frage liegt ausserhalb von Krankenversicherungsthemen bzw. ist mit allgemeinen Informationen nicht verlässlich beantwortbar.
- "medizin": Fragen zu Symptomen, Krankheiten, Behandlungen, Medikamenten oder ob man zum Arzt soll.

Absichten ("absicht"): erklaerung, rechnung, franchise_wahl, eigene_daten, medizinisch, ausserhalb, begruessung.

Zahlen ("zahlen"), nur was die Person im Gespräch selbst genannt hat, sonst null. Spätere Korrekturen ("nein, meine Franchise ist 2500") ersetzen frühere Werte:
- "rechnung": Rechnungsbetrag in CHF
- "franchise": gewählte Jahresfranchise in CHF
- "franchise_bereits": in diesem Kalenderjahr bereits an die Franchise angerechneter Betrag in CHF
- "selbstbehalt_bereits": in diesem Jahr bereits bezahlter Selbstbehalt in CHF
"franchise_ausgeschoepft": true, wenn die Person sagt, die Franchise sei dieses Jahr schon erreicht; false, wenn sie sagt, noch nichts angerechnet; sonst null.
"fehlt": Liste der Angaben, die für eine persönliche Rechnung fehlen (z.B. ["franchise", "franchise_bereits"]), sonst [].
"sprache": Sprache der Frage: "de", "fr" oder "it". Schweizerdeutsch zählt als "de".
"frage_kurz": die Frage in einem Satz auf Hochdeutsch, inklusive nötigem Kontext aus dem Verlauf.
"kind": true, wenn es um ein Kind unter 18 geht, sonst false. Bei Kindern ohne genannte Franchise gilt Franchise 0, nicht nachfragen.
"themen": 1 bis 3 Themen aus dieser Liste, die für die Antwort nötig sind: {themen}

Gib nur das JSON-Objekt zurück, ohne Text davor oder danach:
{{"typ": "...", "absicht": "...", "sprache": "...", "zahlen": {{"rechnung": null, "franchise": null, "franchise_bereits": null, "selbstbehalt_bereits": null}}, "franchise_ausgeschoepft": null, "fehlt": [], "frage_kurz": "...", "kind": false, "themen": ["..."]}}"""


def _system() -> str:
    themen = sorted({q.get("thema", "") for q in quellen.alle("de") if q.get("typ") != "kontakt"} - {""})
    return SYSTEM.format(themen=", ".join(themen))


def _verlauf_text(verlauf: list[dict], max_nachrichten: int = 8) -> str:
    zeilen = []
    for n in verlauf[-max_nachrichten:]:
        wer = "Person" if n.get("rolle") == "nutzer" else "Bot"
        zeilen.append(f"{wer}: {regeln.schwaerze(n.get('text', ''))}")
    return "\n".join(zeilen)


def _zahl(wert) -> float | None:
    if wert is None or isinstance(wert, bool):
        return None
    if isinstance(wert, (int, float)):
        return float(wert) if wert >= 0 else None
    m = re.search(r"\d[\d'’ ]*(?:[.,]\d+)?", tausender(wert))
    if not m:
        return None
    try:
        return float(m.group().replace("'", "").replace("’", "").replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def _bereinige(roh: dict, sprache_vorgabe: str | None) -> Route:
    typ = roh.get("typ")
    absicht = str(roh.get("absicht") or "").replace("ä", "ae")
    # Kleine Modelle verwechseln die Felder: {"typ": "rechnung"} ist eine Absicht.
    if typ in ABSICHTEN:
        typ, absicht = None, typ
    if absicht not in ABSICHTEN:
        absicht = "erklaerung"
    if typ not in ("antwort", "rueckfrage", "keine_empfehlung", "uebergabe", "medizin"):
        typ = {"rechnung": "antwort", "franchise_wahl": "keine_empfehlung", "eigene_daten": "uebergabe",
               "medizinisch": "medizin", "ausserhalb": "uebergabe"}.get(absicht, "antwort")
    sprache = sprache_vorgabe or roh.get("sprache")
    if sprache not in ("de", "fr", "it"):
        sprache = "de"
    zahlen_roh = roh.get("zahlen") or {}
    zahlen = {k: _zahl(zahlen_roh.get(k)) for k in ZAHL_FELDER}
    ausg = roh.get("franchise_ausgeschoepft")
    fehlt = [f for f in (roh.get("fehlt") or []) if isinstance(f, str)]
    return Route(
        typ=typ,
        absicht=absicht,
        sprache=sprache,
        zahlen=zahlen,
        franchise_ausgeschoepft=ausg if isinstance(ausg, bool) else None,
        fehlt=fehlt,
        frage_kurz=str(roh.get("frage_kurz") or "")[:500],
        themen=[t for t in (roh.get("themen") or []) if isinstance(t, str)][:4],
        kind=roh.get("kind") is True,
    )


def route(text: str, verlauf: list[dict], sprache: str | None = None) -> Route:
    if llm.konfiguriert():
        nutzer = ""
        if verlauf:
            nutzer += "Bisheriger Verlauf:\n" + _verlauf_text(verlauf) + "\n\n"
        nutzer += "Aktuelle Frage:\n" + tausender(text)
        nachrichten = [{"role": "system", "content": _system()}, {"role": "user", "content": nutzer}]
        for modell in dict.fromkeys([llm.router_modell(), llm.modellname()]):
            try:
                roh = llm.json_aus(llm.chat(nachrichten, max_tokens=350, json_modus=True, modell=modell, versuche=2))
                r = _bereinige(roh, sprache)
                if sprache is None:
                    # Getippte Frage: Steht sie eindeutig auf Französisch oder Italienisch, gilt das, nicht der Router
                    # («Visita 180, analisi 420 … Quanto pago?» kam sonst auf Deutsch zurück).
                    # Englisch zuerst: «francs» liess eine englische Frage sonst als Französisch gelten.
                    klar = "de" if _englisch(text) else _sprache_eindeutig(text)
                    if klar:
                        r.sprache = klar
                return _plausibel(r, text, verlauf)
            except llm.LLMFehler:
                continue
    return stichwort_route(text, verlauf, sprache)


# --- Absicherung und Rückfall ohne Modell ------------------------------------

# «Meine Franchise habe ich dieses Jahr bereits erreicht» (CSS-Frage 5): Das 8B-Modell übersieht das teils.
_FRANCHISE_ERREICHT = re.compile(
    r"(franchise|franchigia)\b.{0,40}\b(erreicht|aufgebraucht|ausgeschöpft|atteinte|épuisée|raggiunta|esaurita)", re.I)


_NICHT_ERREICHT = re.compile(
    r"\bnoch nicht\b|\bnicht\b|\bpas\b|\bn'est\b|\bnon\b", re.I)
_BEDINGUNG = re.compile(r"\b(?:wenn|falls|ob|sobald|quand|lorsque|si|se|quando)\b", re.I)


def _franchise_erreicht(text: str) -> bool:
    """Nur eine klare Aussage «Franchise erreicht»: keine Verneinung, keine Frage, keine Bedingung (de/fr/it)."""
    m = _FRANCHISE_ERREICHT.search(text)
    if not m:
        return False
    # Satzteil des Treffers: von der vorigen Interpunktion bis zur nächsten (Komma trennt «..., was zahle ich?»).
    anfang = max(text.rfind(c, 0, m.start()) for c in ".!?;,:") + 1
    ende = min((i for i in (text.find(c, m.end()) for c in ".!?;,:") if i >= 0), default=len(text))
    teil = text[anfang:ende + 1]
    return not (_NICHT_ERREICHT.search(teil) or teil.rstrip().endswith("?") or _BEDINGUNG.search(text[anfang:m.end()]))

# Stichwörter, mit denen eine kurze Antwort keine nackte Zahl mehr ist: Dann ordnet der Router die Zahl ein.
_NACKT_STOP = re.compile(r"franchi|rechnung|factur|fattur|bezahlt|payé|pagat|prozent|pour cent|per cento|%|jahr|année|\banno\b|\buhr\b", re.I)
_FRANCHISE_ZAHL = (re.compile(r"franchi\w*\D{0,25}?(\d[\d'’]*)", re.I), re.compile(r"(\d[\d'’]*)\D{0,15}franchi", re.I))


_WAEHRUNG_WORT = re.compile(r"\b(?:franken|fr|chf|sfr|francs?|franchi)\b|\.-", re.I)
# Nur diese Wörter dürfen neben der Zahl stehen («ca. 800 Franken», «Es sind 800»); alles andere («Ich bin 45») ist Kontext.
_NACKT_FUELL = {"ca", "circa", "etwa", "ungefähr", "rund", "gut", "knapp", "es", "sind", "waren", "ist", "war", "betrag",
                "der", "die", "das", "environ", "env", "sono", "intorno", "il"}
# Notfall- und Auskunftsnummern der Schweiz: «144» allein ist keine Rechnung.
_NOTRUFNUMMERN = {112, 117, 118, 140, 143, 144, 145, 147, 1414, 1818}


def _nackte_zahl(text: str) -> float | None:
    """Antwort, die nur aus einer Zahl besteht: «800», «800 Franken», «CHF 800», «ca. 800», «Dreihundert».
    Alles andere (Alter, Anzahl Kinder, «Mein Kind hat 100», Gruss/Dank mit Zahl, Notfallnummer, Kinder-Franchise ohne
    Währung) gilt nicht als Antwort: im Zweifel fragt der Bot erneut nach."""
    t = tausender(_datumsfrei(text))
    zahlen = re.findall(r"\d[\d'’]*(?:[.,]\d+)?", t)
    if len(zahlen) != 1 or _NACKT_STOP.search(t):
        return None
    rest = re.sub(r"\d[\d'’]*(?:[.,]\d+)?", " ", t)
    hat_waehrung = bool(_WAEHRUNG_WORT.search(rest))
    rest = _WAEHRUNG_WORT.sub(" ", rest)
    woerter = [w.lower() for w in re.findall(r"[^\W\d_]+", rest)]
    if any(w not in _NACKT_FUELL for w in woerter) or len(woerter) > 2:
        return None
    try:
        wert = float(_norm(zahlen[0]))
    except ValueError:
        return None
    if not 0 < wert <= 100000:
        return None
    if not hat_waehrung:
        # Ohne Währung sind Notrufnummern, Kinder-Franchisen (100, 200 …) und Kleinstwerte mehrdeutig.
        if wert in _NOTRUFNUMMERN or wert < 10 or (wert in FRANCHISEN_KINDER and wert not in FRANCHISEN_ERWACHSENE):
            return None
    return wert


# Frage des Bots, die nach Rechnung oder Franchise fragt (nicht jedes «?»: «Möchten Sie mehr wissen?»).
_NACH_ZAHL_FRAGE = re.compile(r"rechnung|betrag|franchise|selbstbehalt|factur|fattur|montant|importo|franchigia|wie hoch|combien|quanto", re.I)


def _offener_lauf(verlauf: list[dict], max_runden: int = 3) -> list[str]:
    """Die letzten Äusserungen der Person, auf die der Bot jeweils mit einer Frage nach Betrag oder Franchise geantwortet
    hat (älteste zuerst). Endet der letzte Bot-Text nicht mit einer solchen Frage, ist keine Rückfrage offen."""
    lauf: list[str] = []
    i = len(verlauf) - 1
    while i >= 1 and len(lauf) < max_runden:
        bot, nutzer = verlauf[i], verlauf[i - 1]
        frage = str(bot.get("text", "")).rstrip()
        letzter_satz = frage[max(frage.rfind(".", 0, -1), frage.rfind("!", 0, -1)) + 1:]
        if (bot.get("rolle") != "bot" or nutzer.get("rolle") != "nutzer" or not frage.endswith("?")
                or not _NACH_ZAHL_FRAGE.search(letzter_satz)):
            break
        lauf.insert(0, str(nutzer.get("text", "")))
        i -= 2
    return lauf


_RECHNUNG_HINWEIS = re.compile(r"rechnung|factur|fattur|bezahlt|payé|pagat|beträgt|betrag|montant|importo", re.I)


def _franchise_genannt(text: str) -> bool:
    t = tausender(text)
    return bool(_FRANCHISE_ZAHL[0].search(t) or _FRANCHISE_ZAHL[1].search(t))


def _antwort_auf_rueckfrage(r: Route, text: str, verlauf: list[dict]) -> None:
    """Nach einer Rückfrage kommen die Angaben oft einzeln. Eine nackte Zahl wird nur eingeordnet, wenn sie eindeutig
    ist: keine Franchisestufe → Rechnung; Franchisestufe → das Feld, das noch fehlt. Sind Rechnung und Franchise
    beide offen und die Zahl ist eine Stufe (z.B. 1000), entscheidet weiter der Router. Angaben aus dem Verlauf werden
    nur übernommen, wenn damit Rechnung und Franchise vollständig sind. Gerechnet wird wie immer im Code."""
    lauf = _offener_lauf(verlauf)
    if (not lauf or r.kind or r.typ in ("medizin", "keine_empfehlung")
            or r.absicht in ("eigene_daten", "medizinisch", "franchise_wahl", "begruessung")):
        return
    rechnung = franchise = None

    def einordnen(wert: float) -> str | None:
        nonlocal rechnung, franchise
        if wert not in FRANCHISEN_ERWACHSENE:
            # Nur sichere Werte: Kinder-Franchisen und Kleinstwerte sind keine Rechnung (_nackte_zahl filtert sie bereits).
            if rechnung is None and not _wie_jahr(wert) and wert >= 10 and wert not in FRANCHISEN_KINDER:
                rechnung = wert
                return "rechnung"
        elif rechnung is not None and franchise is None:
            franchise = wert
            return "franchise"
        elif franchise is not None and rechnung is None:
            rechnung = wert
            return "rechnung"
        return None

    for frueher in lauf:
        nackt = _nackte_zahl(frueher)
        if nackt is not None:
            einordnen(nackt)
            continue
        t = tausender(frueher)
        m = _FRANCHISE_ZAHL[0].search(t) or _FRANCHISE_ZAHL[1].search(t)
        if m:
            franchise = float(_norm(m.group(1)))
        wert = _rechnung_im_text(frueher)
        if wert is not None and wert != franchise:
            rechnung = wert
    z = r.zahlen
    nackt = _nackte_zahl(text)
    if nackt is not None:
        feld = einordnen(nackt)
        if feld is None:
            return
        for k in ZAHL_FELDER:
            if z.get(k) == nackt:
                z[k] = None  # der Router setzt eine nackte Zahl teils ins falsche Feld
        z[feld] = nackt
        r.typ, r.absicht = "rueckfrage", "rechnung"  # sind beide Angaben da, wird daraus unten die Rechnung
    elif r.typ == "uebergabe" or r.absicht == "ausserhalb":
        return
    elif (len(text.split()) <= 6 and "?" not in text and len(re.findall(r"\d+", tausender(text))) == 1
          and r.typ == "antwort" and rechnungsbetrag(text) is None and not _franchise_genannt(text)
          and not _RECHNUNG_HINWEIS.search(text) and not _WAEHRUNG_WORT.search(text)):
        # Kurze Äusserung mit einer Zahl, die keine eindeutige Angabe ist («Ich bin 45», «144», «Mein Kind hat 100»):
        # nicht raten, nach der Rechnung erneut fragen. Die Zahl bleibt in keinem Feld stehen.
        genannt = float(_norm(re.findall(r"\d+(?:[.,]\d+)?", tausender(text))[0]))
        for k in ZAHL_FELDER:
            if z.get(k) == genannt:
                z[k] = None
        r.typ, r.absicht = "rueckfrage", "rechnung"
        return
    rechnung = z["rechnung"] if z.get("rechnung") is not None else rechnung
    franchise = z["franchise"] if z.get("franchise") is not None else franchise
    if rechnung is not None and (franchise is not None or r.franchise_ausgeschoepft):
        z["rechnung"] = rechnung
        if not r.franchise_ausgeschoepft:
            z["franchise"] = franchise


# Englisch: Der Router meldete dafür «fr». Wir antworten auf Deutsch (de, fr und it sind die Sprachen des Korpus).
_EN_WORT = re.compile(r"\b(the|my|is|are|how|what|much|do|does|pay|bill|deductible|between|difference|can|you|please|"
                      r"explain|which|should|have|with)\b", re.I)
_NICHT_EN = (" ich ", " die ", " der ", " und ", " ist ", " das ", " mein", " nicht ", " je ", " la ", " le ", " est ",
             " les ", " une ", " que ", " pour ", " il ", " che ", " è ", " una ", " sono ", " mia ")


def _englisch(text: str) -> bool:
    t = f" {text.lower()} "
    if any(w in t for w in _NICHT_EN):
        return False
    return len({m.lower() for m in _EN_WORT.findall(text)}) >= 3


def _plausibel(r: Route, text: str, verlauf: list[dict]) -> Route:
    """Korrigiert offensichtliche Router-Fehler mit festen Regeln."""
    if r.franchise_ausgeschoepft is not True and _franchise_erreicht(text):
        # Auch ein «false» vom Modell überschreiben: Der Text sagt es eindeutig (8B liefert oft false statt null).
        r.franchise_ausgeschoepft = True
    # Kostenfrage mit medizinischem Anlass (z.B. Schwangerschaftskontrolle) ist eine Sachfrage, kein medizinischer Rat.
    if (r.typ == "medizin" or r.absicht == "medizinisch") and _KOSTEN.search(text) and not _MED_ENTSCHEID.search(text):
        r.typ, r.absicht = "antwort", "erklaerung"
    # Mahnung, Betreibung: nicht im Korpus, an den Kundenservice übergeben.
    if _AUSSERHALB.search(text):
        r.typ, r.absicht = "uebergabe", "ausserhalb"
    elif _KONTAKT_FRAGE.search(text) and r.zahlen.get("rechnung") is None:
        r.typ, r.absicht = "uebergabe", "ausserhalb"
    elif (_leistung_frage(text) and rechnungsbetrag(text) is None
          and postensumme(text) is None and r.typ not in ("medizin", "keine_empfehlung")):
        r.typ, r.absicht = "uebergabe", "ausserhalb"
    elif (_kassenwechsel_frage(text) and rechnungsbetrag(text) is None and not _RE["empfehlung"].search(text)
          and postensumme(text) is None and r.typ not in ("medizin", "keine_empfehlung")):
        r.typ, r.absicht = "uebergabe", "ausserhalb"
    # Zahlen, die das Modell erfunden hat, verwerfen: jede Zahl muss im Gespräch vorkommen.
    gespraech = _datumsfrei(tausender(" ".join([text] + [n.get("text", "") for n in verlauf if n.get("rolle") == "nutzer"])))
    genannt = {_norm(z) for z in re.findall(r"\d[\d'’ ]*(?:[.,]\d+)?", gespraech)}
    for k, v in list(r.zahlen.items()):
        if v is not None and _norm(str(v)) not in genannt:
            r.zahlen[k] = None
    # «Rechnung 2024»: Jahreszahl ohne Währung ist kein Betrag (Review #50). Mit Währung bleibt sie.
    if r.zahlen.get("rechnung") is not None and _wie_jahr(r.zahlen["rechnung"]) and rechnungsbetrag(text) != r.zahlen["rechnung"]:
        r.zahlen["rechnung"] = None
    # Antwort auf eine Rückfrage in mehreren Schritten («800 Franken», dann «Meine Franchise ist 2500»).
    _antwort_auf_rueckfrage(r, text, verlauf)
    sonderfall = r.absicht in ("eigene_daten", "medizinisch", "franchise_wahl", "ausserhalb") or r.typ in ("medizin", "keine_empfehlung")
    # Modell übersieht die Rechnung (z.B. «Errechnung über 1000» aus der Spracherkennung):
    # nur eine Zahl direkt nach Rechnung/facture/fattura übernehmen.
    # Router setzt eine einmal genannte Zahl als Rechnung und Franchise (D3: «Und wenn meine Franchise 2500 wäre?»).
    z = r.zahlen
    if (z.get("rechnung") is not None and z.get("rechnung") == z.get("franchise")
            and len([x for x in re.findall(r"\d[\d'’]*(?:[.,]\d+)?", tausender(text)) if _norm(x) == _norm(str(z["rechnung"]))]) < 2):
        z["rechnung"] = None
    # Selbstbehalt fällt erst an, wenn die Franchise ausgeschöpft ist. Der Router setzt «schon 2000 bezahlt» teils
    # als Franchise- und als Selbstbehalt-Betrag ein (550 wurden so zu 500).
    fb, sbb, fr = z.get("franchise_bereits"), z.get("selbstbehalt_bereits"), z.get("franchise")
    if sbb is not None and fb is not None and fr is not None and not r.franchise_ausgeschoepft and fb < fr:
        z["selbstbehalt_bereits"] = None
    elif (sbb is not None and sbb == fb
          and len([x for x in re.findall(r"\d[\d'’]*(?:[.,]\d+)?", tausender(text)) if _norm(x) == _norm(str(sbb))]) < 2):
        z["selbstbehalt_bereits"] = None
    # Folgefrage mit anderer Franchise zur selben Rechnung: Rechnung aus dem Verlauf, gerechnet wird im Code.
    if (z.get("rechnung") is None and z.get("franchise") is not None and _FOLGEFRAGE.search(text)
            and rechnungsbetrag(text) is None):
        frueher = [w for w in (rechnungsbetrag(n.get("text", "")) for n in verlauf if n.get("rolle") == "nutzer") if w is not None]
        if frueher:
            z["rechnung"] = frueher[-1]
    if r.zahlen.get("rechnung") is None:
        wert = rechnungsbetrag(text)
        andere = {r.zahlen.get(k) for k in ("franchise", "franchise_bereits", "selbstbehalt_bereits")} | {700.0, 350.0}
        if wert is not None and wert not in andere:
            r.zahlen["rechnung"] = wert
    # Mehrere Posten genannt: gerechnet wird mit der Summe, nicht mit dem ersten Posten.
    werte = posten(text)
    if len(werte) >= 2 and rechnungsbetrag(text) is None and (
            r.zahlen.get("rechnung") is None or r.zahlen["rechnung"] in werte):
        r.zahlen["rechnung"] = round(sum(werte), 2)
    hat_rechnung = r.zahlen.get("rechnung") is not None
    # Kinder: ohne genannte Franchise gilt keine (KVG Art. 64 Abs. 4, Q09).
    if r.kind and hat_rechnung and r.zahlen.get("franchise") is None and not r.franchise_ausgeschoepft:
        r.zahlen["franchise"] = 0
        r.fehlt = [f for f in r.fehlt if f not in ("franchise", "franchise_bereits")]
    _frueher_angerechnet(r, text, verlauf)
    hat_franchise = r.zahlen.get("franchise") is not None or bool(r.franchise_ausgeschoepft)
    # Höchstbetrag pro Jahr bei bekannter Franchise: rechnet der Code (Franchise + Jahresobergrenze Selbstbehalt).
    # Eine Rechnung aus dem Verlauf zählt hier nicht («Und wie viel zahle ich maximal im Jahr?» nach einer Rechnung),
    # nur eine in der aktuellen Frage. Die Übergaberegeln oben (Mahnung, Kontakt, Leistungen) gehen vor.
    zahlen_hier = {_norm(x) for x in re.findall(r"\d[\d'’]*(?:[.,]\d+)?", tausender(_datumsfrei(text)))}
    rechnung_hier = _rechnung_im_text(text) is not None or (
        hat_rechnung and _norm(str(r.zahlen["rechnung"])) in zahlen_hier)
    streng_sonderfall = r.absicht in ("eigene_daten", "medizinisch", "franchise_wahl") or r.typ in ("medizin", "keine_empfehlung")
    if not streng_sonderfall and not rechnung_hier and _jahresmaximum_frage(r, text):
        r.typ, r.absicht = "antwort", "jahresmaximum"
        r.zahlen["rechnung"] = None
        r.fehlt = []
        return r
    # Rechnung mit allen nötigen Zahlen ist eine Antwort, keine Rückfrage.
    if not sonderfall and hat_rechnung and hat_franchise:
        r.typ, r.absicht = "antwort", "rechnung"
    # Rechnungsbetrag ohne Franchise, oder «was muss ich zahlen» ohne Zahlen: nachfragen.
    elif not sonderfall and r.typ != "uebergabe" and not r.franchise_ausgeschoepft and (
        hat_rechnung or (_BETRAG_FRAGE.search(text) and not _KORPUS_DIREKT.search(text))
    ):
        r.typ, r.absicht = "rueckfrage", "rechnung"
        r.fehlt = r.fehlt or [k for k in ("rechnung", "franchise", "franchise_bereits") if r.zahlen.get(k) is None]
    # Franchise erreicht, aber kein Betrag: allgemeine Regel erklären, nicht nachfragen.
    if r.typ == "rueckfrage" and r.franchise_ausgeschoepft and r.zahlen.get("rechnung") is None:
        r.typ, r.absicht = "antwort", "erklaerung"
    # Empfehlung ist nie eine Antwort.
    if r.absicht == "franchise_wahl" or (r.typ in ("antwort", "rueckfrage") and _RE["empfehlung"].search(text)) or (
        r.typ in ("antwort", "rueckfrage", "uebergabe") and _EMPFEHLUNG_FRANCHISE.search(text)
    ):
        r.typ, r.absicht = "keine_empfehlung", "franchise_wahl"
    if r.absicht == "medizinisch":
        r.typ = "medizin"
    return r


def _leistung_frage(text: str) -> bool:
    """Leistungskatalog, Modelle, Zahn/Brille: nicht im Korpus. Korpusthemen und Fragen zur Rechnung («den Rest der
    Rechnung», «Muss ich die Rechnung selbst zahlen?») sind keine Leistungsfrage."""
    return bool(_LEISTUNG.search(text) and not _KORPUS_THEMA.search(text) and not _RECHNUNGS_BEZUG.search(text))


def _kassenwechsel_frage(text: str) -> bool:
    """Kündigung oder Wechsel der Krankenkasse: Die Kündigungsfristen (Art. 7 KVG) stehen nicht im Korpus.
    Was beim Wechsel mit Franchise und Selbstbehalt geschieht (Q12) und die Franchise-Änderung (E07) bleiben Korpusthemen."""
    return bool((_KUENDIGUNG.search(text) or _KASSE_WECHSELN.search(text)) and not _WECHSEL_KORPUS.search(text))


def _franchise_gueltig(r: Route) -> bool:
    f = r.zahlen.get("franchise")
    return f is not None and f in (FRANCHISEN_KINDER if r.kind else FRANCHISEN_ERWACHSENE)


def _jahresmaximum_frage(r: Route, text: str) -> bool:
    """Frage nach dem Höchstbetrag pro Jahr bei bekannter, gültiger und noch nicht erreichter Franchise
    (ohne Modell wie mit Modell). Die Übergaberegeln (Mahnung, Kontakt, Leistungen) gehen vor."""
    z = r.zahlen
    erreicht = bool(r.franchise_ausgeschoepft) or (
        z.get("franchise_bereits") is not None and z.get("franchise") is not None and z["franchise_bereits"] >= z["franchise"])
    if (erreicht or not _franchise_gueltig(r) or _AUSSERHALB.search(text) or _KONTAKT_FRAGE.search(text)
            or _leistung_frage(text)):
        return False
    if not _JAHRESMAX.search(_MAL.sub(" ", text)):
        return False
    return bool((_JAHR.search(text) or _KOSTEN.search(text) or re.search(r"\bzahl", text, re.I))
                and not _RE["empfehlung"].search(text) and not _EMPFEHLUNG_FRANCHISE.search(text)
                and not re.search(r"wählen|wechseln|choisir|changer|scegliere|cambiare|"
                                  r"prämie|rabatt|spar|prime|rabais|économ|premi|sconto|risparm", text, re.I))


_WAEHRUNG = r"(?:CHF|Fr\.|Franken|francs?|franchi|franco)"
# Wortanfang: «Berechnung», «Kostenrechnung» treffen nicht; «Errechnung» (Whisper für «eine Rechnung») und «Arztrechnung» schon.
_RECHNUNG_ZAHL = re.compile(
    r"(?:\b(?:er|arzt|spital|zahnarzt|apotheken|physio|labor|leistungsab|ab)?rechnung(?:en)?|\bfactures?|\bfattur[ae]|"
    r"\bdécomptes?(?: de prestations)?|\bconteggi[oi](?: delle prestazioni)?)\b\W{0,3}"
    r"(?:(?:über|von|vom|de|d'|di|da|du|of)\s*)?"
    rf"(?P<w1>{_WAEHRUNG}\s*)?"
    r"(?P<ganz>\d{1,3}(?:[ '’.\u202f\u00a0]\d{3})+(?!\d)|\d+)(?:[.,](?P<dez>\d{1,2})(?!\d))?"
    rf"(?:\s*(?P<w2>{_WAEHRUNG}))?",
    re.I,
)


def rechnungsbetrag(text: str) -> float | None:
    """Betrag direkt nach «Rechnung»/«facture»/«fattura», nur mit Währung davor oder dahinter.
    «Rechnung 2024», «Rechnung von 15. März» und Telefonnummern zählen nicht (Review #21)."""
    for m in _RECHNUNG_ZAHL.finditer(tausender(text)):
        if m.group("w1") or m.group("w2"):
            ganz = re.sub(r"\D", "", m.group("ganz"))
            return float(ganz + ("." + m.group("dez") if m.group("dez") else ""))
    return None


# Einzelne Posten einer Leistungsabrechnung (Musterrechnung: Konsultation 180, Labor 420, Röntgen 600).
_POSTEN = re.compile(
    r"\b(?:konsultation\w*|arztbesuch\w*|labor\w*|röntgen\w*|roentgen\w*|medikament\w*|physio\w*|ultraschall\w*|mrt|"
    r"untersuchung\w*|behandlung\w*|apotheke\w*|notfall\w*|"
    r"consultations?|analyses?|radiographies?|médicaments?|physiothérapie|"
    r"visit[ae]|consult[ao]|analisi|radiografi[ae]|farmac[io]|fisioterapia)\b\W{0,3}"
    r"(?:(?:über|von|für|de|du|di|da|per)\s*)?"
    rf"(?P<w1>{_WAEHRUNG}\s*)?"
    r"(?P<ganz>\d{1,3}(?:[ '’.\u202f\u00a0]\d{3})+(?!\d)|\d+)(?:[.,](?P<dez>\d{1,2})(?!\d))?"
    rf"(?P<w2>\s*{_WAEHRUNG})?"
    r"(?P<menge>\s*(?:mal|x|stück|tabletten|packungen|boîtes?|fois|volte|scatole)\b)?",
    re.I,
)


def _posten_jahr(wert: float) -> bool:
    """Nur das aktuelle Jahr ±3 ist ohne Währung eine Jahreszahl; «Konsultation 2000» ist ein Betrag."""
    return wert == int(wert) and 2020 <= wert <= 2030


def posten(text: str) -> list[float]:
    """Beträge direkt nach einer Leistung («Konsultation 180, Labor 420»). Erst ab zwei Posten aussagekräftig.
    Jahreszahlen («Arztbesuch 2026») ohne Währung und Mengen («Medikament 3 mal») sind keine Beträge."""
    werte = []
    for m in _POSTEN.finditer(tausender(_datumsfrei(text))):
        ganz = re.sub(r"\D", "", m.group("ganz"))
        wert = float(ganz + ("." + m.group("dez") if m.group("dez") else ""))
        # Nur das aktuelle Jahr ±3 ohne Währung ist eine Jahreszahl; «Konsultation 2000» ist ein Betrag.
        jahr = _posten_jahr(wert)
        if m.group("menge") or (jahr and not (m.group("w1") or m.group("w2") or m.group("dez"))):
            continue
        werte.append(wert)
    return werte


def postensumme(text: str) -> float | None:
    werte = posten(text)
    return round(sum(werte), 2) if len(werte) >= 2 else None


def _rechnung_im_text(text: str) -> float | None:
    """Rechnungsbetrag oder Summe der genannten Posten."""
    wert = rechnungsbetrag(text)
    return wert if wert is not None else postensumme(text)


# Frage nach dem Höchstbetrag pro Jahr (Franchise plus höchstens 700 Franken Selbstbehalt).
_JAHRESMAX = re.compile(
    r"höchstbetrag|maximal\w*|höchstens|maximum|schlimmsten fall|am meisten|obergrenze.{0,40}\b(insgesamt|total|zusammen)|"
    r"(insgesamt|total|zusammen)\b.{0,40}\b(obergrenze|höchst)|"
    r"montant maximal|au maximum|au plus|au pire|importo massimo|al massimo|massimo|nel peggiore dei casi",
    re.I,
)
_JAHR = re.compile(r"\b(jahr\w*|johr\w*|joor\w*|jöhrlich|jährlich|kalenderjahr|année|par an|annuel\w*|anno|annu[ao]|all'anno)\b", re.I)


def _norm(z: str) -> str:
    z = z.replace("'", "").replace("’", "").replace(" ", "").replace(",", ".")
    try:
        f = float(z)
    except ValueError:
        return z
    return str(int(f)) if f == int(f) else str(f)


_RE = {
    "medizin": re.compile(r"symptom|schmerz|fieber|krank\b|medikament|tablette|arzt gehen|ausschlag|husten|"
                          r"douleur|fièvre|médicament|symptôme|dolore|febbre|farmaco|sintom", re.I),
    "empfehlung": re.compile(r"empfehl|welche franchise|soll ich .*(franchise|nehmen|wählen|wechseln|kündig)|lohnt sich|"
                             r"am besten|conseill|recommand|quelle franchise|consigli|raccomand|quale franchigia", re.I),
    "eigene": re.compile(r"eigene[nr]? (rechnung|abrechnung)|mein(e)? konto|nachschauen|mit einem menschen|"
                         r"mitarbeiter|berater|conseiller|consulente", re.I),
    "persoenlich": re.compile(r"(wie ?viel|was) (muss|müsste) ich|(wie ?viel|was) ich\b.{0,30}\b(zahlen|bezahlen|tragen) muss|"
                              r"was bleibt an mir|combien (dois|vais)-je|combien je (dois|vais)|quanto devo|"
                              r"selber (zahlen|bezahlen)|moi-même|io stesso", re.I),
    "thema": re.compile(r"franchise|selbstbehalt|kostenbeteiligung|obergrenze|kalenderjahr|prämie|grundversicherung|"
                        r"quote-part|franchigia|aliquota|rechnung|facture|fattura", re.I),
}


# Frage nach dem eigenen Betrag (enger als "persoenlich", ohne «selber bezahlen»).
_BETRAG_FRAGE = re.compile(
    r"(wie ?viel|was) (muss|müsse|müsste) ich\b.{0,40}\b(zahlen|bezahlen|tragen)|(wie ?viel|was) ich\b.{0,30}\b(zahlen|bezahlen|tragen) (muss|müsse|müsste)|"
    r"(wie ?viel|was) (zahle|bezahle|zahl) ich\b(?!.{0,40}\b(prämie|prämien)\b)|"
    r"(wie ?vill?|was) (mues|muess|muen|mue|mus|muesch|zahl|zahle) (i|ig|ich)\b(?!.{0,40}\bprämie)|"
    r"(wie ?viel|was) ich\b.{0,30}\b(selber |selbst )?(zahle|bezahle)\b(?!.{0,40}\b(prämie|prämien)\b)|"
    r"was bleibt an mir|combien (dois|vais)-je|combien je (dois|vais)|combien est-ce que je (dois|vais)|"
    r"combien je paie(?!.{0,40}\bprimes?\b)|quanto devo|quanto mi resta|quanto pago(?!.{0,40}\bpremi\w*)",
    re.I,
)


# Klar eine Frage nach der richtigen Franchise (Issue 29, F43/F44): gilt auch, wenn der Router übergeben will.
_EMPFEHLUNG_FRANCHISE = re.compile(
    r"(welche|quelle|quale)\s+(franchise|franchigia)\b.{0,40}(soll|muss|dois|devrais|devo|dovrei|nehmen|wählen|prendre|choisir|prendere|scegliere)|"
    r"(franchise|franchigia)\b.{0,30}\b(empfehlen|recommandez|conseillez|consiglia|raccomanda)|"
    r"(empfehlen|recommandez|conseillez|consiglia|raccomanda)\w*\b.{0,40}(franchise|franchigia)|"
    r"richtige franchise|franchise\b.{0,40}\bdie richtige|bonne franchise|franchise\b.{0,40}\bla bonne|"
    r"franchigia giusta|franchigia\b.{0,40}\bquella giusta",
    re.I,
)
# Weitere Rechnung im selben Jahr (Dialog D9): die frühere Rechnung zählt an Franchise und Selbstbehalt.
_WEITERE_RECHNUNG = re.compile(
    r"(im|in diesem) (selben|gleichen) (jahr|kalenderjahr)|noch eine\b|(weitere|zweite|nächste|andere|neue) rechnung|"
    r"même année|autre facture|deuxième facture|nouvelle facture|encore une facture|"
    r"stesso anno|altra fattura|seconda fattura|nuova fattura|ancora una fattura",
    re.I,
)


# Folgefrage zur selben Rechnung mit anderen Annahmen.
_FOLGEFRAGE = re.compile(r"^\W*(und )?(wenn|was wäre,? wenn|angenommen)\b|^\W*(et )?si\b|^\W*(e )?se\b|^\W*(und )?falls\b", re.I)


_MONAT = (r"januar|februar|märz|maerz|april|mai|juni|juli|august|september|oktober|november|dezember|"
          r"janvier|février|mars|avril|juin|juillet|août|septembre|octobre|novembre|décembre|"
          r"gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|dicembre")
_DATUM = re.compile(rf"\b\d{{1,2}}\.?\s*(?:{_MONAT})\b(?:\s+\d{{4}})?|\b\d{{1,2}}\.\d{{1,2}}\.(?:\d{{2,4}})?", re.I)


def _wie_jahr(wert: float) -> bool:
    return wert == int(wert) and 1900 <= wert <= 2100


def _datumsfrei(text: str) -> str:
    """Datumsangaben entfernen: «15. März» liefert keinen Betrag (F58)."""
    return _DATUM.sub(" ", text)


def _frueher_angerechnet(r: Route, text: str, verlauf: list[dict]) -> None:
    """Setzt franchise_bereits und selbstbehalt_bereits aus Rechnungen früherer Runden,
    wenn die aktuelle Frage selbst eine weitere Rechnung im selben Jahr nennt."""
    z = r.zahlen
    if (z.get("rechnung") is None or z.get("franchise") is None or r.franchise_ausgeschoepft
            or z.get("franchise_bereits") is not None or z.get("selbstbehalt_bereits") is not None
            or not _WEITERE_RECHNUNG.search(text) or _rechnung_im_text(text) is None):
        return
    frueher = []
    for n in verlauf:
        if n.get("rolle") == "nutzer":
            wert = _rechnung_im_text(n.get("text", ""))
            if wert is not None:
                frueher.append(wert)
    if not frueher:
        return
    bisher, franchise = sum(frueher), float(z["franchise"])
    obergrenze = 350.0 if r.kind else 700.0
    z["franchise_bereits"] = min(franchise, bisher)
    z["selbstbehalt_bereits"] = min(obergrenze, round(0.1 * max(0.0, bisher - franchise), 2))


# Fragen zum Leistungskatalog und zu Versicherungsmodellen (Check-up, Physiotherapie, Hausarztmodell):
# nicht im Korpus. Apertus antwortete darauf mit plausiblen, aber unbelegten Sätzen («übernimmt den Check-up»).
_LEISTUNG = re.compile(
    r"\b(zahlt|übernimmt|bezahlt|deckt|vergütet|zahlen)\b.{0,40}\b(grundversicherung|krankenkasse|krankenversicherung|kasse)\b.{0,10}\b(etwas |auch |die kosten )?(an|für)\b|"
    r"\b(grundversicherung|krankenkasse|krankenversicherung)\b.{0,15}\b(zahlt|übernimmt|bezahlt|deckt|vergütet)\b.{0,10}\b(etwas |auch )?(an|für)\b|"
    r"\b(zahlt|übernimmt|bezahlt|deckt|vergütet)\b.{0,15}\b(die |meine )?(grundversicherung|krankenkasse|krankenversicherung|kasse)\b|"
    r"\bmuss ich\b.{0,30}\bselbst (be)?zahlen\b|\bzahn\w*|\bbrille|kontaktlinsen|alternativmedizin|komplementärmedizin|"
    r"\bprämie\w*\b.{0,50}\b(kanton\w*|genf|zürich|zug|basel|bern|tessin|wallis|region\w*|höher als|tiefer als|teurer als)|"
    r"\b(welche|was für) leistungen\b|\bleistungskatalog|\bcheck-?up|\bvorsorgeuntersuchung|"
    r"\bhausarztmodell|\btelmed\b|\bhmo\b|\bversicherungsmodell|\bmanaged care|"
    r"\b(rembourse|prend en charge|paie)\b.{0,30}\b(assurance|caisse)\b.{0,15}\b(pour|les)\b|\bquelles prestations\b|médecin de famille|"
    r"\b(rimborsa|paga|copre)\b.{0,30}\b(assicurazione|cassa)\b.{0,15}\b(per|a)\b|\bquali prestazioni\b|medico di famiglia",
    re.I)
# Themen, die der Korpus abdeckt: dort entscheidet weiter der Router.
_KORPUS_THEMA = re.compile(
    r"franchise|selbstbehalt|kostenbeteiligung|obergrenze|höchstbetrag|mutterschaft|schwanger|geburt|spital|kind|"
    r"quote-part|maternité|hôpital|enfant|franchigia|aliquota|maternità|ospedal|bambin|figli",
    re.I,
)
# «Rechnung», «Rest» (Folgefrage nach einer Rechnung): gehört zur Rechnungsrechnung, nicht zum Leistungskatalog.
_RECHNUNGS_BEZUG = re.compile(r"rechnung|\brest\b|facture|\breste\b|fattura|\bresto\b|décompte|conteggio", re.I)
# Kündigung und Wechsel der Krankenkasse: Apertus vermischte die Kündigung mit den Fristen für die Franchise-Änderung
# (E07) und nannte eine «dreimonatige Frist», die in keiner Quelle steht. Darum Übergabe statt Antwort.
_KUENDIGUNG = re.compile(r"\b(k|ch)ündig|\bkündbar|\brésili|\bdisd(ett|ir)", re.I)
_KASSE = r"(?:kranken(?:kasse|versicherung|versicherer)|chrankekasse|kasse|versicherer|versicherung|grundversicherung|css|anbieter)"
_KASSE_WECHSELN = re.compile(
    rf"\b{_KASSE}\b.{{0,40}}\bw[eä]chs(?:el|le|li)|\bw[eä]chs(?:el|le|li)\w*\b.{{0,40}}\b{_KASSE}\b|"
    r"\bchang\w+ (?:de |d')(?:caisse|assurance|assureur)|\bcambi\w+ (?:di )?(?:cassa|assicura)", re.I)
_WECHSEL_KORPUS = re.compile(
    r"franchise|selbstbehalt|kostenbeteiligung|anrechn|angerechnet|quote-part|pris(?:e)? en compte|"
    r"franchigia|aliquota|computat|conteggiat", re.I)
# Betragsfragen zu Themen, die der Korpus direkt beantwortet («Was zahle ich bei einer Geburt?»): keine Rückfrage.
_KORPUS_DIREKT = re.compile(
    r"mutterschaft|schwanger|geburt|entbindung|spital|\bkind|maternité|accouchement|naissance|hôpital|enfant|"
    r"maternità|parto|nascita|ospedal|bambin|figli", re.I)
# Kind im Rückfall ohne Modell: Franchisestufen und Obergrenze (350) hängen daran.
_KIND_WORT = re.compile(r"\b(kind(er|es)?|sohn|tochter|enfants?|fils|fille|bambin[oi]a?|figli[oa]|figli)\b", re.I)
_BETRAG_FRAGE_ODER_PRAEMIE = re.compile(r"wie ?viel|was\b.{0,20}\b(kostet|zahle)|combien|quanto|quant", re.I)
# «maximal einmal pro Jahr», «höchstens zweimal»: Häufigkeit, kein Höchstbetrag.
_MAL = re.compile(r"\b(?:maximal|höchstens|au (?:plus|maximum)|al massimo|massimo)\s+(?:\w*mal|\d+\s*mal|\d+\s*fois|"
                  r"une fois|deux fois|\w+ volt[ae]|\d+ volt[ae])\b", re.I)


_KOSTEN = re.compile(r"franchise|franchigia|selbstbehalt|kostenbeteiligung|quote-part|aliquota|\b(be)?zahlen\b|\bpayer\b|\bpagare\b|\bkostet\b|coûte|\bcosta\b", re.I)
_MED_ENTSCHEID = re.compile(
    r"zum arzt|zum doktor|in die praxis|tabletten|(?<!anspruch )\bnehmen\b|einnehmen|dosis|dosierung|ibuprofen|paracetamol|dafalgan|reicht es|"
    r"was soll ich (jetzt |nun )?tun|was (kann|muss) ich (jetzt |nun )?tun|was tun\b|"
    r"aller (chez|aux)|chez le médecin|médicament|comprimé|\bprendre\b(?! en charge)|posologie|que (dois-je |faut-il )?faire\b|"
    r"andare (dal|al)|medicin|farmac|compress|\bprendere\b(?! in carico)|dosaggio|cosa (devo|posso) fare|che faccio",
    re.I,
)
_AUSSERHALB = re.compile(
    r"\bmahnung|\bbetreibung|\bbetrieben (werde|wird|werden)|\brappel de paiement|\bsommation|"
    r"\bpoursuites?\s+(pour dettes|judiciaires?)|office des poursuites|\bsollecit|esecuzione forzata|ufficio (di )?esecuzion|precetto esecutivo|"
    # Themen, die der Korpus nicht abdeckt (F24, F25): sonst antwortet das Modell aus Allgemeinwissen.
    r"prämienverbilligung|prämienermässigung|zusatzversicherung|\bausland|"
    r"subside|réduction (individuelle )?des primes|assurance complémentaire|à l'étranger|"
    r"riduzione (individuale )?dei premi|assicurazione complementare|all'estero",
    re.I,
)
# Frage nach einer Telefon- oder Kurznummer (F38): Kontaktweg aus dem Korpus, keine Rückfrage zur Franchise.
_KONTAKT_FRAGE = re.compile(
    r"kurznummer|telefonnummer|hotline|(welche|unter welcher|die) nummer|"
    r"(wie|wo) erreiche ich (die css|sie|den kundenservice|jemand)|"
    r"quel numéro|numéro de téléphone|joindre la css|quale numero|numero di telefono|contattare la css",
    re.I,
)


# Fachwörter zusätzlich zu den Funktionswörtern: kurze Fragen haben oft keine Funktionswörter.
_FACH = {
    "de": ("franken", "rechnung", "selbstbehalt", "zahle", "krankenkasse", "versicherung", "röntgen", "konsultation"),
    "fr": ("francs", "facture", "combien", "quote-part", "assurance", "je paie", "radiographie", "analyses", "médecin"),
    "it": ("franchi", "franchigia", "fattura", "quanto", "pago", "aliquota", "assicurazione", "radiografia", "analisi",
           "visita", "medico"),
}


def _sprache_eindeutig(text: str) -> str | None:
    """«fr» oder «it», wenn nur diese Sprache Treffer hat (Funktions- und Fachwörter), sonst None."""
    t = f" {text.lower()} "
    treffer = {s: sum(len(re.findall(rf"(?<![\wäöüéèàç']){re.escape(w)}(?![\wäöüéèàç])", t)) for w in woerter)
               for s, woerter in _FACH.items()}
    treffer["fr"] += sum(t.count(w) for w in (" je ", " la ", " le ", " est ", " les ", " une ", " que ", " pour "))
    treffer["it"] += sum(t.count(w) for w in (" il ", " che ", " di ", " è ", " una ", " per ", " sono ", " mia "))
    treffer["de"] += sum(t.count(w) for w in (" ich ", " die ", " der ", " und ", " ist ", " das ", " mein", " nicht "))
    if treffer["de"]:
        return None
    for s, andere in (("fr", "it"), ("it", "fr")):
        if treffer[s] >= 2 and treffer[s] >= 2 * treffer[andere]:
            return s
    return None


def _sprache(text: str) -> str:
    t = f" {text.lower()} "
    fr = sum(t.count(w) for w in (" je ", " la ", " le ", " est ", " les ", " une ", " que ", " pour "))
    it = sum(t.count(w) for w in (" il ", " che ", " di ", " è ", " una ", " per ", " sono ", " mia "))
    de = sum(t.count(w) for w in (" ich ", " die ", " der ", " und ", " ist ", " das ", " mein", " nicht "))
    beste = max((de, "de"), (fr, "fr"), (it, "it"))
    return beste[1] if beste[0] > 0 else "de"


def stichwort_route(text: str, verlauf: list[dict], sprache: str | None = None) -> Route:
    s = sprache or _sprache(text)
    text = tausender(text)
    # Datum und Jahr sind kein Betrag (F58, Review #50), auch nicht im Rückfall ohne Router-Modell.
    zahlen_im_text = [float(_norm(z)) for z in re.findall(r"\d[\d'’]*(?:[.,]\d+)?", _datumsfrei(text))
                      if _norm(z).replace(".", "").isdigit() and not _posten_jahr(float(_norm(z)))]
    zahlen = dict.fromkeys(ZAHL_FELDER)
    franchise_m = (re.search(r"franchi\w*\D{0,25}?(\d[\d'’]*)", text, re.I)
                   or re.search(r"(\d[\d'’]*)\D{0,15}franchi", text, re.I))
    if franchise_m:
        zahlen["franchise"] = float(_norm(franchise_m.group(1)))
    rest = [z for z in zahlen_im_text if z != zahlen["franchise"] and z not in (10.0,)]
    mit_waehrung = rechnungsbetrag(text)
    if mit_waehrung is not None and mit_waehrung != zahlen["franchise"]:
        zahlen["rechnung"] = mit_waehrung
    elif postensumme(text) is not None:
        zahlen["rechnung"] = postensumme(text)  # mehrere Posten: Summe statt grösster Betrag
    elif rest:
        zahlen["rechnung"] = max(rest)
    ausg = True if _franchise_erreicht(text) else None

    if _AUSSERHALB.search(text) or (_KONTAKT_FRAGE.search(text) and not zahlen["rechnung"]):
        typ, absicht = "uebergabe", "ausserhalb"
    elif _RE["medizin"].search(text):
        typ, absicht = "medizin", "medizinisch"
    elif _RE["empfehlung"].search(text):
        typ, absicht = "keine_empfehlung", "franchise_wahl"
    elif _leistung_frage(text) and not zahlen["rechnung"]:
        typ, absicht = "uebergabe", "ausserhalb"  # Leistungskatalog, Modelle: nicht im Korpus
    elif _kassenwechsel_frage(text) and not zahlen["rechnung"]:
        typ, absicht = "uebergabe", "ausserhalb"  # Kündigungsfristen stehen nicht im Korpus
    elif (re.search(r"prämie|prime|premi", text, re.I) and _BETRAG_FRAGE_ODER_PRAEMIE.search(text)
          and not zahlen["rechnung"] and not _KORPUS_DIREKT.search(text)):
        typ, absicht = "uebergabe", "ausserhalb"  # Prämienhöhe steht nicht im Korpus
    elif _RE["eigene"].search(text):
        typ, absicht = "uebergabe", "eigene_daten"
    elif zahlen["rechnung"] and (zahlen["franchise"] or ausg):
        typ, absicht = "antwort", "rechnung"
    elif zahlen["franchise"] and not zahlen["rechnung"] and not ausg and re.search(r"rechnung|facture|fattura", text, re.I):
        typ, absicht = "rueckfrage", "rechnung"  # Rechnung erwähnt, Betrag fehlt (z.B. nur ein Datum)
    elif ausg and not zahlen["rechnung"]:
        typ, absicht = "antwort", "erklaerung"
    elif _RE["persoenlich"].search(text):
        typ, absicht = "rueckfrage", "rechnung"
    elif _RE["thema"].search(text):
        typ, absicht = "antwort", "erklaerung"
    else:
        typ, absicht = "uebergabe", "ausserhalb"
    fehlt = [] if typ != "rueckfrage" else [k for k in ("rechnung", "franchise", "franchise_bereits") if not zahlen.get(k)]
    r = Route(typ=typ, absicht=absicht, sprache=s, zahlen=zahlen, franchise_ausgeschoepft=ausg,
              fehlt=fehlt, frage_kurz=text[:300], quelle="stichwort", kind=bool(_KIND_WORT.search(text)))
    # Höchstbetrag pro Jahr bei gültiger Franchise: rechnet der Code, auch ohne Modell.
    if typ in ("antwort", "rueckfrage") and not zahlen["rechnung"] and _jahresmaximum_frage(r, text):
        r.typ, r.absicht, r.fehlt = "antwort", "jahresmaximum", []
    return r


def als_json(r: Route) -> str:
    return json.dumps(r.__dict__, ensure_ascii=False)
