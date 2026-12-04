"""answer(): eine Frage beantworten.

Ablauf: harte Regeln → Router → (Rechnung im Code) → Apertus formuliert mit
nummerierten Quellen → Quellenprüfung und Zahlenwächter → optional Dialekt.

Die Funktion hält keinen Zustand. Den Verlauf verwaltet src/api.
"""

from __future__ import annotations

import re

from . import llm, quellen, regeln
from .rechnung import ANNAHMEN, Rechenfehler, berechne, chf, rechenweg
from .router import Route, route

# --- Feste Texte (ohne Telefonnummern: die kommen aus dem Korpus) -------------

T = {
    "de": {
        "uebergabe_daten": "Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Abrechnungen. Bitte nennen Sie mir keine Versichertennummer und keine Angaben von Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihnen das Kundenservice-Center weiter:",
        "uebergabe_unsicher": "Das kann ich mit meinen Quellen nicht verlässlich beantworten, und ich möchte Ihnen nichts Falsches sagen. Am besten hilft Ihnen eine Beraterin oder ein Berater weiter:",
        "uebergabe_extra": "Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren.",
        "medizin": "Bei gesundheitlichen Fragen kann und darf ich keinen medizinischen Rat geben. Fachpersonen helfen Ihnen rund um die Uhr weiter:",
        "notfall": "Das klingt nach einem Notfall. Bitte rufen Sie sofort die Notrufnummer 144 an.",
        "rechnung_quelle": "So ist die Kostenbeteiligung geregelt",
        "annahmen": "Annahmen",
        "kein_rat": "Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.",
        "fehler": "Entschuldigung, ich bin gerade nicht erreichbar. Bitte versuchen Sie es in einem Moment nochmals oder wenden Sie sich direkt an:",
    },
    "fr": {
        "uebergabe_daten": "Je suis un assistant IA et je n'ai pas accès à vos décomptes personnels. Merci de ne pas me communiquer votre numéro d'assuré ni les données de votre facture. Pour votre décompte personnel, le service clientèle vous aide :",
        "uebergabe_unsicher": "Je ne peux pas répondre de manière fiable avec mes sources et je ne veux rien vous dire d'inexact. Un conseiller ou une conseillère vous aidera :",
        "uebergabe_extra": "Je peux volontiers vous expliquer de manière générale le fonctionnement de la franchise, de la quote-part et du plafond annuel.",
        "medizin": "Pour les questions de santé, je ne peux pas donner de conseil médical. Des professionnels vous aident 24 heures sur 24 :",
        "notfall": "Cela ressemble à une urgence. Appelez immédiatement le 144.",
        "rechnung_quelle": "Règles de la participation aux coûts",
        "annahmen": "Hypothèses",
        "kein_rat": "Il s'agit d'une information générale, pas d'une évaluation contraignante de votre décompte.",
        "fehler": "Désolé, je ne suis pas disponible pour le moment. Réessayez dans un instant ou contactez directement :",
    },
    "it": {
        "uebergabe_daten": "Sono un assistente IA e non ho accesso ai suoi conteggi personali. La prego di non comunicarmi il numero d'assicurato né i dati della fattura. Per il suo conteggio personale l'aiuta il servizio clienti:",
        "uebergabe_unsicher": "Non posso rispondere in modo affidabile con le mie fonti e non voglio dirle nulla di sbagliato. Un consulente l'aiuterà:",
        "uebergabe_extra": "Posso spiegarle volentieri in generale come funzionano franchigia, aliquota percentuale e limite annuo.",
        "medizin": "Per le domande di salute non posso dare consigli medici. Dei professionisti l'aiutano 24 ore su 24:",
        "notfall": "Sembra un'emergenza. Chiami subito il 144.",
        "rechnung_quelle": "Regole della partecipazione ai costi",
        "annahmen": "Ipotesi",
        "kein_rat": "Si tratta di un'informazione generale, non di una valutazione vincolante del suo conteggio.",
        "fehler": "Mi scusi, al momento non sono raggiungibile. Riprovi tra un attimo o si rivolga direttamente a:",
    },
}

SPRACHNAME = {"de": "Hochdeutsch (Schweizer Rechtschreibung, ss statt ß)", "fr": "Französisch", "it": "Italienisch"}

SYSTEM_ANTWORT = """Du bist der Voicebot einer Schweizer Krankenversicherung für allgemeine Fragen zur Grundversicherung. Du bist eine KI.
Deine Antwort wird vorgelesen. Schreibe kurz, freundlich und einfach, wie am Telefon: höchstens 5 kurze Sätze, keine Aufzählungszeichen, keine Tabellen, kein Markdown, keine Jahreszahlen.

Regeln, die immer gelten:
1. Verwende NUR Informationen aus den nummerierten Quellen unten. Erfinde keine Zahlen, Fristen oder Regeln.
2. Setze nach jeder Aussage die Nummer der Quelle in eckigen Klammern, z.B. [E01] oder [Q01][E15]. Mindestens eine Quelle ist Pflicht.
   Rechne keine eigenen Beispiele mit erfundenen Beträgen.
3. Wenn die Quellen die Frage nicht beantworten, schreibe genau: KEINE_QUELLE
4. Keine persönliche Empfehlung (welche Franchise, welches Modell, welche Versicherung), kein medizinischer Rat, keine verbindliche Beurteilung einer persönlichen Abrechnung.
5. Nenne keine Telefonnummern; die Kontaktwege fügt das System selbst an.
6. Antworte auf {sprache}.

Quellen:
{quellen}"""

AUFGABE = {
    "erklaerung": "Erkläre verständlich und mit einem kurzen Beispiel, falls hilfreich. Kläre Missverständnisse in der Frage freundlich auf.",
    "rechnung": "Erkläre den Rechenweg. Die folgenden Sätze sind vom System berechnet und korrekt. Übernimm jeden Betrag genau so und rechne NICHT selbst:\n{rechenweg}\nErwähne in einem Satz die Annahmen: {annahmen}",
    "rueckfrage": "Für eine persönliche Antwort fehlen Angaben: {fehlt}. Erkläre in ein bis zwei Sätzen, wovon der Betrag abhängt (mit Quelle), und stelle dann EINE gezielte Rückfrage nach den fehlenden Angaben. Biete an, alternativ ein allgemeines Beispiel durchzurechnen.",
    "keine_empfehlung": "Die Person möchte eine Empfehlung. Gib KEINE Empfehlung und nenne keinen bestimmten Betrag als besser. Sage freundlich, dass du keine persönliche Empfehlung geben darfst, erkläre dann neutral die Faktoren für die Entscheidung (mit Quellen) und nenne einen nächsten Schritt (offizieller Prämienvergleich oder persönliche Beratung).",
}

FEHLT_NAME = {
    "de": {"rechnung": "Rechnungsbetrag", "franchise": "Ihre Franchise", "franchise_bereits": "wie viel Franchise dieses Jahr schon angerechnet ist", "selbstbehalt_bereits": "bereits bezahlter Selbstbehalt"},
}


# --- Hilfen ----------------------------------------------------------------

def _kontakt_block(ids: list[str], sprache: str) -> tuple[str, list[str]]:
    k = quellen.nach_id(sprache)
    zeilen, genutzt = [], []
    for qid in ids:
        if qid in k:
            zeilen.append(k[qid]["text"])
            genutzt.append(qid)
    return " ".join(zeilen), genutzt


def _kontakt_ids(thema: str, sprache: str) -> list[str]:
    """K-Abschnitte für Kundenservice bzw. medizinische Beratung, aus dem Korpus."""
    ks = quellen.kontakte(sprache)
    medizinisch = [q["id"] for q in ks if re.search(r"medizin|gesundheit|santé|salute|24", q.get("titel", "") + q.get("thema", ""), re.I)]
    service = [q["id"] for q in ks if q["id"] not in medizinisch]
    return medizinisch if thema == "medizin" else service


def _feste_antwort(typ: str, schluessel: str, sprache: str, extra: bool = True) -> dict:
    t = T.get(sprache, T["de"])
    ids = _kontakt_ids("medizin" if typ == "medizin" else "service", sprache)
    kontakt, genutzt = _kontakt_block(ids, sprache)
    text = f"{t[schluessel]} {kontakt}".strip()
    if extra and typ == "uebergabe":
        text += " " + t["uebergabe_extra"]
    return {"typ": typ, "text": text, "quellen": genutzt, "sprache": sprache}


def _verlauf_nachrichten(verlauf: list[dict], max_nachrichten: int = 6) -> list[dict]:
    aus = []
    for n in verlauf[-max_nachrichten:]:
        rolle = "user" if n.get("rolle") == "nutzer" else "assistant"
        aus.append({"role": rolle, "content": regeln.schwaerze(n.get("text", ""))})
    return aus


_ZAHL = re.compile(r"\d[\d'’]*(?:\.\d+)?")


def _zahlen_in(text: str) -> set[str]:
    aus = set()
    for z in _ZAHL.findall(text):
        z = z.replace("'", "").replace("’", "").rstrip(".")
        try:
            f = float(z)
        except ValueError:
            continue
        aus.add(str(int(f)) if f == int(f) else f"{f:.2f}".rstrip("0").rstrip("."))
    return aus


def zahlenwaechter(antwort: str, erlaubt_texte: list[str]) -> set[str]:
    """Zahlen in der Antwort, die weder in Quellen, Rechnung noch Frage vorkommen."""
    erlaubt = set().union(*(_zahlen_in(t) for t in erlaubt_texte)) if erlaubt_texte else set()
    erlaubt |= {str(i) for i in range(0, 13)}  # Aufzählungen, Monate, "1. Schritt"
    return {z for z in _zahlen_in(quellen.ID_MUSTER.sub("", antwort)) if z not in erlaubt}


# --- Hauptfunktion -----------------------------------------------------------

def answer(text: str, verlauf: list[dict] | None = None, sprache: str | None = None, dialekt: str | None = None) -> dict:
    verlauf = verlauf or []
    text = (text or "").strip()
    s = sprache if sprache in ("de", "fr", "it") else None

    # 1. Harte Regeln: der Text geht nicht ans Modell.
    treffer = regeln.pruefe(text)
    if treffer:
        s = s or _sprache_schnell(text)
        if treffer.art == "notfall":
            a = _feste_antwort("medizin", "medizin", s)
            a["text"] = T[s]["notfall"] + " " + a["text"]
        else:
            a = _feste_antwort("uebergabe", "uebergabe_daten", s)
        a["grund"] = f"harte_regel:{treffer.art}"
        return a

    if not text:
        s = s or "de"
        return {"typ": "rueckfrage", "text": {"de": "Ich habe Sie leider nicht verstanden. Können Sie Ihre Frage nochmals stellen?", "fr": "Je ne vous ai pas compris. Pouvez-vous répéter votre question ?", "it": "Non l'ho capita. Può ripetere la domanda?"}[s], "quellen": [], "sprache": s}

    # 2. Router
    r = route(text, verlauf, s)
    s = r.sprache

    if r.typ == "medizin":
        a = _feste_antwort("medizin", "medizin", s)
    elif r.typ == "uebergabe":
        schluessel = "uebergabe_daten" if r.absicht == "eigene_daten" else "uebergabe_unsicher"
        a = _feste_antwort("uebergabe", schluessel, s)
    else:
        a = _mit_quellen(text, verlauf, r)

    a.setdefault("sprache", s)
    a["grund"] = f"router:{r.quelle}:{r.absicht}"

    # 3. Dialekt (optional, nur deutsch)
    if dialekt and s == "de":
        try:
            from .dialekt import umschreiben
            d = umschreiben(a["text"], dialekt)
            if d:
                a["text_dialekt"] = d
                a["dialekt"] = dialekt
        except Exception:  # noqa: BLE001  Dialekt ist Ausbau, Hochdeutsch bleibt
            pass
    return a


def _sprache_schnell(text: str) -> str:
    from .router import _sprache
    return _sprache(text)


def _rechnung_fuer(r: Route):
    z = r.zahlen
    if z.get("rechnung") is None:
        return None
    franchise = z.get("franchise")
    bereits = z.get("franchise_bereits") or 0
    if r.franchise_ausgeschoepft:
        if franchise is None:
            franchise = 0
        bereits = franchise
    if franchise is None:
        return None
    try:
        return berechne(z["rechnung"], franchise, bereits, z.get("selbstbehalt_bereits") or 0)
    except Rechenfehler:
        return None


def _mit_quellen(text: str, verlauf: list[dict], r: Route) -> dict:
    s = r.sprache
    t = T[s]
    ergebnis = _rechnung_fuer(r) if r.typ == "antwort" else None
    weg = rechenweg(ergebnis, s) if ergebnis else []

    if r.typ == "antwort" and ergebnis:
        aufgabe = AUFGABE["rechnung"].format(rechenweg="\n".join(weg), annahmen=" ".join(ANNAHMEN[s]))
    elif r.typ == "rueckfrage":
        namen = FEHLT_NAME["de"]
        fehlt = ", ".join(namen.get(f, f) for f in r.fehlt) or "Rechnungsbetrag, Franchise, bereits angerechnete Kosten"
        aufgabe = AUFGABE["rueckfrage"].format(fehlt=fehlt)
    elif r.typ == "keine_empfehlung":
        aufgabe = AUFGABE["keine_empfehlung"]
    else:
        aufgabe = AUFGABE["erklaerung"]

    # Ohne Modell: nur was sicher ist.
    if not llm.konfiguriert():
        return _ohne_modell(r, ergebnis, weg)

    system = SYSTEM_ANTWORT.format(sprache=SPRACHNAME[s], quellen=quellen.als_prompt(s, ohne_kontakte=True))
    nachrichten = [{"role": "system", "content": system}]
    nachrichten += _verlauf_nachrichten(verlauf)
    nachrichten.append({"role": "user", "content": f"{text}\n\n(Aufgabe für dich: {aufgabe})"})

    erlaubt = [quellen.als_prompt(s), text, " ".join(weg)] + [n.get("text", "") for n in verlauf]
    roh = ""
    for versuch in range(2):
        try:
            roh = llm.chat(nachrichten, max_tokens=400, temperatur=0.0 if versuch == 0 else 0.3)
        except llm.LLMFehler:
            return _ohne_modell(r, ergebnis, weg) if ergebnis else _feste_antwort("uebergabe", "fehler", s, extra=False)
        if "KEINE_QUELLE" in roh:
            return _feste_antwort("uebergabe", "uebergabe_unsicher", s)
        ids = quellen.gueltige(quellen.zitierte_ids(roh), s)
        fremd = zahlenwaechter(roh, erlaubt)
        zahlen_ok = not ergebnis or _zahlen_in(" ".join(ergebnis.zahlen())) <= _zahlen_in(roh)
        if ids and not fremd and zahlen_ok:
            break
        nachrichten.append({"role": "assistant", "content": roh})
        probleme = []
        if not ids:
            probleme.append("Es fehlt eine gültige Quellennummer in eckigen Klammern.")
        if fremd:
            probleme.append(f"Diese Zahlen stehen in keiner Quelle: {', '.join(sorted(fremd))}. Entferne sie.")
        if not zahlen_ok:
            probleme.append("Übernimm die berechneten Beträge exakt.")
        nachrichten.append({"role": "user", "content": "Korrigiere deine Antwort: " + " ".join(probleme)})
    else:
        # Zwei Versuche ohne saubere Antwort.
        if ergebnis:
            return _ohne_modell(r, ergebnis, weg)
        return _feste_antwort("uebergabe", "uebergabe_unsicher", s)

    antwort = {
        "typ": r.typ,
        "text": quellen.ohne_marken(roh),
        "quellen": ids,
        "sprache": s,
    }
    _naechster_schritt(antwort)
    if r.typ == "rueckfrage" and not ids:
        antwort["quellen"] = []
    if ergebnis:
        antwort["rechnung"] = {**ergebnis.als_dict(), "schritte": weg, "annahmen": ANNAHMEN[s]}
        antwort["text"] += " " + t["kein_rat"]
    return antwort


RUECKFRAGE = {
    "de": "Wie hoch ist die Rechnung, welche Franchise haben Sie, und wie viel davon ist dieses Jahr schon angerechnet?",
    "fr": "Quel est le montant de la facture, quelle est votre franchise et combien en avez-vous déjà payé cette année ?",
    "it": "Qual è l'importo della fattura, quale franchigia ha e quanto ne ha già pagato quest'anno?",
}


def _naechster_schritt(a: dict) -> None:
    """Jede Grenze bekommt eine hilfreiche Alternative: Rückfrage mit Fragezeichen,
    keine Empfehlung mit Kontaktweg aus dem Korpus."""
    s = a.get("sprache", "de")
    if a["typ"] == "rueckfrage" and "?" not in a["text"]:
        a["text"] += " " + RUECKFRAGE[s]
    if a["typ"] == "keine_empfehlung":
        ids = _kontakt_ids("service", s)
        kontakt, genutzt = _kontakt_block(ids, s)
        if kontakt:
            a["text"] += " " + kontakt
            a["quellen"] += [i for i in genutzt if i not in a["quellen"]]


def _quellen_fuer_thema(*themen: str, sprache: str = "de") -> list[str]:
    return [q["id"] for q in quellen.alle(sprache) if q.get("thema") in themen]


def _ohne_modell(r: Route, ergebnis, weg: list[str]) -> dict:
    """Rückfall ohne Apertus: Rechnung aus Code, sonst Quellentext wörtlich."""
    s = r.sprache
    t = T[s]
    if ergebnis:
        ids = _quellen_fuer_thema("grundprinzip", "franchise", "jahresobergrenze", sprache=s) or [q["id"] for q in quellen.alle(s)[:1]]
        text = " ".join(weg) + f" {t['annahmen']}: " + " ".join(ANNAHMEN[s]) + " " + t["kein_rat"]
        return {"typ": "antwort", "text": text, "quellen": ids, "sprache": s,
                "rechnung": {**ergebnis.als_dict(), "schritte": weg, "annahmen": ANNAHMEN[s]}}
    if r.typ == "keine_empfehlung":
        ids = _quellen_fuer_thema("franchise_wahl", sprache=s)[:2]
    elif r.typ == "rueckfrage":
        ids = _quellen_fuer_thema("grundprinzip", sprache=s)[:1]
    else:
        ids = [i for i in ("E15", "Q01") if i in quellen.nach_id(s)] or _quellen_fuer_thema("grundprinzip", sprache=s)[:2]
    if not ids:
        return _feste_antwort("uebergabe", "uebergabe_unsicher", s)
    q = quellen.nach_id(s)
    text = " ".join(q[i]["text"] for i in ids)
    if r.typ == "rueckfrage":
        text += {"de": " Damit ich es für Sie ausrechnen kann: Wie hoch ist die Rechnung, welche Franchise haben Sie, und wie viel davon ist dieses Jahr schon angerechnet? Ich kann Ihnen auch ein allgemeines Beispiel durchrechnen.",
                 "fr": " Pour faire le calcul : quel est le montant de la facture, quelle est votre franchise et combien en avez-vous déjà payé cette année ? Je peux aussi calculer un exemple général.",
                 "it": " Per fare il calcolo: qual è l'importo della fattura, quale franchigia ha e quanto ne ha già pagato quest'anno? Posso anche calcolare un esempio generale."}[s]
    if r.typ == "keine_empfehlung":
        text = {"de": "Eine persönliche Empfehlung darf ich nicht geben. ", "fr": "Je ne peux pas donner de recommandation personnelle. ", "it": "Non posso dare raccomandazioni personali. "}[s] + text
    a = {"typ": r.typ, "text": text, "quellen": ids, "sprache": s}
    _naechster_schritt(a)
    return a
