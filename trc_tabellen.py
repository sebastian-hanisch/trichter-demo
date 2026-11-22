"""Zusammenfassungen der vorgerechneten Messreihen (`data/trc_messung.json`) über die Instanzen einer Zelle.

Zähleinheit ist überall die Instanz: Median, kleinster und größter Wert über die Instanzen einer Zelle (Familie, n).
Jede Zahl der Tabellen in App und README kommt aus diesen Funktionen; `tests/test_claims.py` hält sie gegen die README.
"""

import trc_landscape as L
import trc_messung as M

ZELLEN_TEXT = {"gleich": "gleichverteilt", "cluster": "geclustert"}


def zellname(familie: str, n: int) -> str:
    return f"{ZELLEN_TEXT.get(familie, familie)}, n = {n}"


def eintraege(daten: dict, feld: str, familie: str, n: int) -> list:
    return daten[feld]["daten"][f"{familie}:{n}"]


def spanne(werte) -> dict:
    werte = list(werte)
    return {"median": L.median(werte), "min": min(werte), "max": max(werte), "zahl": len(werte)}


def tal_zeile(liste: list) -> dict:
    """FDC, verschiedene Endpunkte, Lücke und Kosten der Abstiege über die Instanzen einer Zelle."""
    fdc = [e["abstiege"]["fdc"] for e in liste if e["abstiege"]["fdc"] is not None]
    return {
        "instanzen": len(liste), "definiert": len(fdc), "positiv": sum(1 for f in fdc if f > 0), "fdc": spanne(fdc) if fdc else None,
        "verschieden": spanne(e["abstiege"]["verschieden"] for e in liste), "luecke": spanne(e["abstiege"]["luecke"] for e in liste),
        "treffer": spanne(e["abstiege"]["treffer"] for e in liste), "auswertungen": spanne(e["abstiege"]["auswertungen"] for e in liste),
        "gem_kanten": spanne(e["abstiege"]["gem_kanten"] for e in liste),
    }


def gruppen_zeile(liste: list, schwelle: int) -> dict:
    """Zahl großer Gruppen und Anteil der größten Gruppe bei der Schwelle `schwelle` über die Instanzen einer Zelle."""
    return {"grosse": spanne(e["abstiege"]["gruppen"][str(schwelle)][0] for e in liste),
            "groesste": spanne(e["abstiege"]["gruppen"][str(schwelle)][1] for e in liste)}


def einzel_zeile(liste: list) -> dict:
    """Einzelne Endpunkte mit mindestens 10 % der Abstiege (keine Gruppierung)."""
    return spanne(e["abstiege"]["einzel10"] for e in liste)


def paare_summe(listen) -> dict:
    """Über alle Instanzen der Listen: Paare verschiedener Endpunkte, Paare mit Kantenabstand <= 2, kleinster Abstand."""
    alle = [e["abstiege"] for liste in listen for e in liste]
    return {"instanzen": len(alle), "paare": sum(a["paare"] for a in alle), "bis_2": sum(a["paare_bis_2"] for a in alle),
            "min_abstand": min(a["min_abstand"] for a in alle if a["min_abstand"] is not None)}


def eine_gruppe_ab(listen, schwellen=M.SCHWELLEN):
    """Kleinste Schwelle s, ab der (für alle gemessenen Schwellen >= s) JEDE Instanz genau eine große Gruppe hat; None, wenn es keine gibt."""
    alle = [e for liste in listen for e in liste]
    ergebnis = None
    for s in sorted(schwellen, reverse=True):
        if all(e["abstiege"]["gruppen"][str(s)][0] == 1 for e in alle):
            ergebnis = s
        else:
            break
    return ergebnis


def operator_zeile(liste: list, w: int = 5, gegen: str = "db_lokal") -> dict:
    """Gepaarter Vergleich je Instanz: verschiedene Endpunkte von `gegen` geteilt durch die von db_global (kurze ILS)."""
    basis = M.ils_schluessel("db_global", 5, M.KURZ)
    anderer = M.ils_schluessel(gegen, w if gegen == "db_lokal" else 5, M.KURZ)
    a = [e["ils"][anderer]["verschieden"] for e in liste]
    b = [e["ils"][basis]["verschieden"] for e in liste]
    verhaeltnis = [x / y for x, y in zip(a, b)]
    fdc_paare = [(e["ils"][anderer]["fdc"], e["ils"][basis]["fdc"]) for e in liste]
    differenzen = [x - y for x, y in fdc_paare if x is not None and y is not None]
    return {
        "instanzen": len(liste), "verhaeltnis": spanne(verhaeltnis), "bereich": L.median_bereich(verhaeltnis),
        "mehr": sum(1 for x, y in zip(a, b) if x > y), "gleich": sum(1 for x, y in zip(a, b) if x == y), "weniger": sum(1 for x, y in zip(a, b) if x < y),
        "verschieden": spanne(a), "verschieden_global": spanne(b),
        "treffer": spanne(e["ils"][anderer]["treffer"] for e in liste), "treffer_global": spanne(e["ils"][basis]["treffer"] for e in liste),
        "fdc_definiert": len(differenzen), "fdc_hoeher": sum(1 for x in differenzen if x > 0), "fdc_differenz": spanne(differenzen) if differenzen else None,
        "fdc_min": min([x for paar in fdc_paare for x in paar if x is not None], default=None),
        "auswertungen": spanne(e["ils"][anderer]["auswertungen"] for e in liste),
    }


def laenge_zeile(liste: list, operator: str = "db_global", w: int = 5) -> dict:
    """Kurze gegen lange ILS desselben Operators je Instanz: verschiedene Endpunkte, Trefferanteil, Kostenfaktor."""
    kurz, lang = M.ils_schluessel(operator, w, M.KURZ), M.ils_schluessel(operator, w, M.LANG)
    a = [e["ils"][kurz] for e in liste]
    b = [e["ils"][lang] for e in liste]
    return {
        "instanzen": len(liste),
        "weniger": sum(1 for x, y in zip(a, b) if y["verschieden"] < x["verschieden"]),
        "gleich": sum(1 for x, y in zip(a, b) if y["verschieden"] == x["verschieden"]),
        "mehr": sum(1 for x, y in zip(a, b) if y["verschieden"] > x["verschieden"]),
        "verschieden_kurz": spanne(x["verschieden"] for x in a), "verschieden_lang": spanne(y["verschieden"] for y in b),
        "treffer_kurz": spanne(x["treffer"] for x in a), "treffer_lang": spanne(y["treffer"] for y in b),
        "kosten_kurz": spanne(x["auswertungen"] for x in a), "kosten_lang": spanne(y["auswertungen"] for y in b),
        "kostenfaktor": spanne(y["auswertungen"] / x["auswertungen"] for x, y in zip(a, b)),
    }


def aufzaehlung_zeile(daten: dict, n=None, familien=None) -> dict:
    """Lokale Optima, Erfolg und FDC der aufgezählten Instanzen (wahlweise nur ein n oder nur einige Familien)."""
    liste = [d for d in daten["aufzaehlung"]["daten"] if (n is None or d["n"] == n) and (familien is None or d["familie"] in familien)]
    abst = [d["min_abstand_optima"] for d in liste if d["min_abstand_optima"] is not None]
    return {
        "instanzen": len(liste), "optima": spanne(d["optima"] for d in liste), "optima_mittel": sum(d["optima"] for d in liste) / len(liste),
        "genau_eins": sum(1 for d in liste if d["optima"] == 1), "erfolg": spanne(d["erfolg"] for d in liste),
        "erfolg_mittel": sum(d["erfolg"] for d in liste) / len(liste), "fdc": spanne(d["fdc_alle"] for d in liste),
        "min_abstand_optima": min(abst) if abst else None, "paare_optima": sum(d["paare_optima"] for d in liste),
        "eindeutig": sum(1 for d in liste if d["eindeutig"]),
    }


def alle_zellen(daten: dict, feld: str = "zellen") -> list:
    return [eintraege(daten, feld, familie, n) for familie, n in M.ZELLEN]


def naechste_zelle(familie: str, n: int) -> tuple:
    """Die vorgerechnete Zelle, die zur Instanz der Seite am nächsten liegt (Familie geclustert oder nicht, n = 30 oder 40)."""
    return ("cluster" if familie == "cluster" else "gleich", 40 if n >= 35 else 30)
