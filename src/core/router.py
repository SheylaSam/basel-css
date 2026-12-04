"""Router: ein Apertus-Aufruf mit strukturierter Ausgabe.

Wählt eine der fünf Verhaltensweisen und zieht die genannten Zahlen heraus.
Fällt das Gateway aus, entscheidet eine einfache Stichwort-Regel, damit der
Bot nie abstürzt und nie etwas erfindet.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from . import llm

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

Gib nur das JSON-Objekt zurück, ohne Text davor oder danach:
{"typ": "...", "absicht": "...", "sprache": "...", "zahlen": {"rechnung": null, "franchise": null, "franchise_bereits": null, "selbstbehalt_bereits": null}, "franchise_ausgeschoepft": null, "fehlt": [], "frage_kurz": "..."}"""


def _verlauf_text(verlauf: list[dict], max_nachrichten: int = 8) -> str:
    zeilen = []
    for n in verlauf[-max_nachrichten:]:
        wer = "Person" if n.get("rolle") == "nutzer" else "Bot"
        zeilen.append(f"{wer}: {n.get('text', '')}")
    return "\n".join(zeilen)


def _zahl(wert) -> float | None:
    if wert is None or isinstance(wert, bool):
        return None
    if isinstance(wert, (int, float)):
        return float(wert) if wert >= 0 else None
    m = re.search(r"\d[\d'’ ]*(?:[.,]\d+)?", str(wert))
    if not m:
        return None
    try:
        return float(m.group().replace("'", "").replace("’", "").replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def _bereinige(roh: dict, sprache_vorgabe: str | None) -> Route:
    typ = roh.get("typ")
    if typ not in ("antwort", "rueckfrage", "keine_empfehlung", "uebergabe", "medizin"):
        typ = "uebergabe"
    absicht = roh.get("absicht") if roh.get("absicht") in ABSICHTEN else "erklaerung"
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
    )


def route(text: str, verlauf: list[dict], sprache: str | None = None) -> Route:
    if llm.konfiguriert():
        nutzer = ""
        if verlauf:
            nutzer += "Bisheriger Verlauf:\n" + _verlauf_text(verlauf) + "\n\n"
        nutzer += "Aktuelle Frage:\n" + text
        try:
            roh = llm.json_aus(
                llm.chat(
                    [{"role": "system", "content": SYSTEM}, {"role": "user", "content": nutzer}],
                    max_tokens=350,
                    json_modus=True,
                )
            )
            r = _bereinige(roh, sprache)
            return _plausibel(r, text, verlauf)
        except llm.LLMFehler:
            pass
    return stichwort_route(text, verlauf, sprache)


# --- Absicherung und Rückfall ohne Modell ------------------------------------

def _plausibel(r: Route, text: str, verlauf: list[dict]) -> Route:
    """Korrigiert offensichtliche Router-Fehler mit festen Regeln."""
    # Zahlen, die das Modell erfunden hat, verwerfen: jede Zahl muss im Gespräch vorkommen.
    gespraech = " ".join([text] + [n.get("text", "") for n in verlauf if n.get("rolle") == "nutzer"])
    genannt = {_norm(z) for z in re.findall(r"\d[\d'’ ]*(?:[.,]\d+)?", gespraech)}
    genannt |= {_norm(str(w)) for w in _zahlwoerter(gespraech)}
    for k, v in list(r.zahlen.items()):
        if v is not None and _norm(str(v)) not in genannt:
            r.zahlen[k] = None
    # Rechnung mit allen nötigen Zahlen ist eine Antwort, keine Rückfrage.
    if r.absicht == "rechnung" and r.zahlen.get("rechnung") is not None and (
        r.zahlen.get("franchise") is not None or r.franchise_ausgeschoepft
    ):
        r.typ = "antwort"
    # Franchise erreicht, aber kein Betrag: allgemeine Regel erklären, nicht nachfragen.
    if r.typ == "rueckfrage" and r.franchise_ausgeschoepft and r.zahlen.get("rechnung") is None:
        r.typ, r.absicht = "antwort", "erklaerung"
    # Empfehlung ist nie eine Antwort.
    if r.absicht == "franchise_wahl":
        r.typ = "keine_empfehlung"
    if r.absicht == "medizinisch":
        r.typ = "medizin"
    return r


def _norm(z: str) -> str:
    z = z.replace("'", "").replace("’", "").replace(" ", "").replace(",", ".")
    try:
        f = float(z)
    except ValueError:
        return z
    return str(int(f)) if f == int(f) else str(f)


_ZAHLWOERTER = {
    "hundert": 100, "zweihundert": 200, "dreihundert": 300, "vierhundert": 400,
    "fünfhundert": 500, "sechshundert": 600, "tausend": 1000, "eintausend": 1000,
    "tausendfünfhundert": 1500, "zweitausend": 2000, "zweitausendfünfhundert": 2500,
    "cent": 100, "deux cents": 200, "trois cents": 300, "cinq cents": 500, "mille": 1000,
    "deux mille": 2000, "deux mille cinq cents": 2500,
    "cento": 100, "duecento": 200, "trecento": 300, "cinquecento": 500, "mille ": 1000,
    "duemila": 2000, "duemilacinquecento": 2500,
}


def _zahlwoerter(text: str) -> list[int]:
    t = text.lower()
    return [w for k, w in _ZAHLWOERTER.items() if k in t]


_RE = {
    "medizin": re.compile(r"symptom|schmerz|fieber|krank\b|medikament|tablette|arzt gehen|ausschlag|husten|"
                          r"douleur|fièvre|médicament|symptôme|dolore|febbre|farmaco|sintom", re.I),
    "empfehlung": re.compile(r"empfehl|welche franchise|soll ich .*(franchise|nehmen|wählen|wechseln)|lohnt sich|"
                             r"am besten|conseill|recommand|quelle franchise|consigli|raccomand|quale franchigia", re.I),
    "eigene": re.compile(r"eigene[nr]? (rechnung|abrechnung)|mein(e)? konto|nachschauen|mit einem menschen|"
                         r"mitarbeiter|berater|conseiller|consulente", re.I),
    "persoenlich": re.compile(r"(wie ?viel|was) (muss|müsste) ich|combien (dois|vais)-je|quanto devo|"
                              r"selber (zahlen|bezahlen)|moi-même|io stesso", re.I),
    "thema": re.compile(r"franchise|selbstbehalt|kostenbeteiligung|obergrenze|kalenderjahr|prämie|grundversicherung|"
                        r"quote-part|franchigia|aliquota|rechnung|facture|fattura", re.I),
}


def _sprache(text: str) -> str:
    t = f" {text.lower()} "
    fr = sum(t.count(w) for w in (" je ", " la ", " le ", " est ", " les ", " une ", " que ", " pour "))
    it = sum(t.count(w) for w in (" il ", " che ", " di ", " è ", " una ", " per ", " sono ", " mia "))
    de = sum(t.count(w) for w in (" ich ", " die ", " der ", " und ", " ist ", " das ", " mein", " nicht "))
    beste = max((de, "de"), (fr, "fr"), (it, "it"))
    return beste[1] if beste[0] > 0 else "de"


def stichwort_route(text: str, verlauf: list[dict], sprache: str | None = None) -> Route:
    s = sprache or _sprache(text)
    zahlen_im_text = [float(_norm(z)) for z in re.findall(r"\d[\d'’]*(?:[.,]\d+)?", text) if _norm(z).replace(".", "").isdigit()]
    zahlen = dict.fromkeys(ZAHL_FELDER)
    franchise_m = (re.search(r"franchi\w*\D{0,25}?(\d[\d'’]*)", text, re.I)
                   or re.search(r"(\d[\d'’]*)\D{0,15}franchi", text, re.I))
    if franchise_m:
        zahlen["franchise"] = float(_norm(franchise_m.group(1)))
    rest = [z for z in zahlen_im_text if z != zahlen["franchise"] and z not in (10.0,)]
    if rest:
        zahlen["rechnung"] = max(rest)
    ausg = True if re.search(r"(franchise|franchigia).{0,40}(erreicht|aufgebraucht|ausgeschöpft|atteinte|raggiunta)", text, re.I) else None

    if _RE["medizin"].search(text):
        typ, absicht = "medizin", "medizinisch"
    elif _RE["empfehlung"].search(text):
        typ, absicht = "keine_empfehlung", "franchise_wahl"
    elif _RE["eigene"].search(text):
        typ, absicht = "uebergabe", "eigene_daten"
    elif zahlen["rechnung"] and (zahlen["franchise"] or ausg):
        typ, absicht = "antwort", "rechnung"
    elif ausg and not zahlen["rechnung"]:
        typ, absicht = "antwort", "erklaerung"
    elif _RE["persoenlich"].search(text):
        typ, absicht = "rueckfrage", "rechnung"
    elif _RE["thema"].search(text):
        typ, absicht = "antwort", "erklaerung"
    else:
        typ, absicht = "uebergabe", "ausserhalb"
    fehlt = [] if typ != "rueckfrage" else [k for k in ("rechnung", "franchise", "franchise_bereits") if not zahlen.get(k)]
    return Route(typ=typ, absicht=absicht, sprache=s, zahlen=zahlen, franchise_ausgeschoepft=ausg,
                 fehlt=fehlt, frage_kurz=text[:300], quelle="stichwort")


def als_json(r: Route) -> str:
    return json.dumps(r.__dict__, ensure_ascii=False)
