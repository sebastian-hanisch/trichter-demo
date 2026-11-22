"""Messreihen über viele Instanzen (vorgerechnet in `data/trc_messung.json`, erzeugt von `tools/trc_make_messung.py`).

Jede Zahl der Tabellen in App und README stammt aus dieser Datei; die Funktionen hier rechnen einen Datensatz je Instanz und die
Zusammenfassungen über die Instanzen einer Zelle (Familie, n). Zählweise voll, steilster Abstieg, Referenz = kürzeste Tour aller
Stichproben der Instanz (nicht bewiesen optimal).
"""

import json
from functools import lru_cache
from pathlib import Path

import trc_landscape as L
import trc_scenario as SC
import trc_tour as T

DATEI = Path(__file__).resolve().parent / "data" / "trc_messung.json"
STAND = "2026-11-21"

ABSTIEGE = 200                      # Abstiege je Instanz
ILS_LAEUFE = 60                     # ILS-Läufe je Instanz und Operator
KURZ, LANG = 2, 10                  # ILS-Länge in Vielfachen von n (Störungen je Lauf)
MINDESTANTEIL = 0.10                # große Gruppe: mindestens 10 % der Abstiege
SCHWELLEN = tuple(range(3, 13))     # Schwellen der Gruppierung in Kanten
ZELLEN = (("gleich", 30), ("cluster", 30), ("gleich", 40), ("cluster", 40))
INSTANZEN = 20                      # Instanzen 0..19 je Zelle
GEGENPROBE = (20, 30)               # zweiter Satz: Instanzen 20..29 (andere Instanzen, andere Zufalls-Seeds)
LEICHT = (("gleich", 20), ("cluster", 20), ("gleich", 60), ("cluster", 60))   # nur Abstiege und die kurze ILS mit db_global
ILS_KURZ = (("db_global", 5), ("db_lokal", 3), ("db_lokal", 5), ("db_lokal", 8), ("kick_2opt", 5), ("tausch_global", 5), ("tausch_lokal", 5))
ILS_LANG = (("db_global", 5), ("db_lokal", 5))
AUFZAEHLUNG = {8: 20, 9: 20, 10: 10}  # n -> Instanzen je Familie (alle vier Familien der Basis)
AUFZ_FAMILIEN = ("gleich", "cluster", "gitter", "netz")
HC_INSTANZEN = 5


def ils_schluessel(operator: str, w: int, laenge: int) -> str:
    return f"{operator}/{w}/{laenge}n"


def _kurz(kz: L.Kennzahlen) -> dict:
    return {"verschieden": kz.verschieden, "treffer": kz.treffer, "fdc": kz.fdc, "luecke": kz.luecke, "gem_kanten": kz.gemeinsame_kanten,
            "auswertungen": kz.auswertungen_je_lauf}


def instanz_datensatz(familie: str, n: int, nummer: int, ils_kurz=ILS_KURZ, ils_lang=ILS_LANG, abstiege: int = ABSTIEGE, laeufe: int = ILS_LAEUFE) -> dict:
    """Alle Kennzahlen einer Instanz: Abstiege, Gruppen je Schwelle, ILS je Operator und Länge."""
    inst = SC.erzeuge(familie, n, nummer)
    probe = L.abstiege(inst.d, inst.kennung, abstiege)
    ils = {}
    for operator, w in ils_kurz:
        ils[ils_schluessel(operator, w, KURZ)] = L.ils_laeufe(inst.d, inst.kennung, operator, w, KURZ * n, laeufe)
    for operator, w in ils_lang:
        ils[ils_schluessel(operator, w, LANG)] = L.ils_laeufe(inst.d, inst.kennung, operator, w, LANG * n, laeufe)
    ref_laenge, referenz = min([probe.beste()] + [p.beste() for p in ils.values()], key=lambda x: x[0])
    kz = L.kennzahlen(probe, referenz, ref_laenge)
    paare = T.paarabstaende(probe.touren, n)
    kleinster, zahl_paare, paare_bis_2 = L.kleinster_paarabstand(paare)
    eintrag = _kurz(kz)
    eintrag.update({
        "einzel10": L.einzelne_optima_ab(probe.haeufigkeit, MINDESTANTEIL), "min_abstand": kleinster, "paare": zahl_paare, "paare_bis_2": paare_bis_2,
        "gruppen": {str(s): [g.grosse, g.groesste] for s in SCHWELLEN for g in [L.gruppenbild(paare, probe.haeufigkeit, s, MINDESTANTEIL)]},
    })
    return {"idx": nummer, "ref_laenge": ref_laenge, "abstiege": eintrag,
            "ils": {k: _kurz(L.kennzahlen(p, referenz, ref_laenge)) for k, p in ils.items()}}


def aufzaehlung_datensatz(familie: str, n: int, nummer: int) -> dict:
    inst = SC.erzeuge(familie, n, nummer)
    a = L.aufzaehlung(inst.d)
    optima = a.optima
    paare = T.paarabstaende([a.touren[o] for o in optima], n)
    kleinster, zahl_paare, _ = L.kleinster_paarabstand(paare)
    return {"familie": familie, "n": n, "idx": nummer, "optima": len(optima), "erfolg": float(a.erfolg), "fdc_alle": a.fdc_alle,
            "eindeutig": bool(a.eindeutig), "min_abstand_optima": kleinster, "paare_optima": zahl_paare,
            "auswertungen_mittel": float(a.auswertungen.mean())}


def teil(name: str) -> dict:
    """Rechnet einen Teil der Messung; `name` wie „zelle:gleich:30:0:10“, „gegen:cluster:40“, „leicht:gleich:60“, „aufz:9“, „hc“."""
    art, *rest = name.split(":")
    if art == "zelle":
        familie, n, von, bis = rest[0], int(rest[1]), int(rest[2]), int(rest[3])
        return {"art": art, "zelle": f"{familie}:{n}", "daten": [instanz_datensatz(familie, n, i) for i in range(von, bis)]}
    if art == "gegen":
        familie, n = rest[0], int(rest[1])
        return {"art": art, "zelle": f"{familie}:{n}", "daten": [instanz_datensatz(familie, n, i, ils_lang=()) for i in range(*GEGENPROBE)]}
    if art == "leicht":
        familie, n = rest[0], int(rest[1])
        return {"art": art, "zelle": f"{familie}:{n}",
                "daten": [instanz_datensatz(familie, n, i, ils_kurz=(("db_global", 5),), ils_lang=()) for i in range(INSTANZEN)]}
    if art == "aufz":
        n = int(rest[0])
        return {"art": art, "daten": [aufzaehlung_datensatz(f, n, i) for f in AUFZ_FAMILIEN for i in range(AUFZAEHLUNG[n])]}
    if art == "hc":
        return {"art": art, "zelle": "hc:61",
                "daten": [instanz_datensatz("hc", SC.HC_ORTE, i, ils_kurz=(("db_global", 5),), ils_lang=()) for i in range(HC_INSTANZEN)]}
    raise ValueError(f"unbekannter Teil: {name}")


def alle_teile() -> list:
    namen = [f"aufz:{n}" for n in AUFZAEHLUNG]
    for familie, n in ZELLEN:
        namen += [f"zelle:{familie}:{n}:0:10", f"zelle:{familie}:{n}:10:20"]
    namen += [f"gegen:{familie}:{n}" for familie, n in ZELLEN]
    namen += [f"leicht:{familie}:{n}" for familie, n in LEICHT]
    return namen + ["hc"]


def zusammen(teile: dict) -> dict:
    """Fügt die Teile (Name -> Ergebnis von `teil`) zur Datei zusammen; jedes Feld nennt Quelle und Stand."""
    quelle = "tools/trc_make_messung.py (eigene Messung dieser Demo; Zufall SplitMix64, Instanzen aus trc_basis.py)"
    voraus = (f"Zählweise voll, steilster Abstieg (Gleichstand: erster Zug in fester Reihenfolge), {ABSTIEGE} Abstiege je Instanz, "
              f"{ILS_LAEUFE} ILS-Läufe je Instanz und Operator, große Gruppe ab {round(MINDESTANTEIL * 100)} % der Abstiege, Referenz = kürzeste Tour aller Stichproben der Instanz")
    aus = {"hinweis": "Vorgerechnete Messreihen der trichter-demo. Alle Instanzen sind erfunden.",
           "aufzaehlung": {"quelle": quelle, "stand": STAND, "voraussetzung": "alle Touren aufgezählt, steilster Abstieg von jeder Tour", "daten": []},
           "zellen": {"quelle": quelle, "stand": STAND, "voraussetzung": voraus + f"; Instanzen 0 bis {INSTANZEN - 1}", "daten": {}},
           "gegenprobe": {"quelle": quelle, "stand": STAND, "voraussetzung": voraus + f"; Instanzen {GEGENPROBE[0]} bis {GEGENPROBE[1] - 1}, ohne lange ILS", "daten": {}},
           "leicht": {"quelle": quelle, "stand": STAND, "voraussetzung": voraus + f"; nur Abstiege und kurze ILS mit db_global; Instanzen 0 bis {INSTANZEN - 1}", "daten": {}},
           "hc": {"quelle": quelle + "; Koordinaten aus data/trc_hc_instanzen.json", "stand": STAND,
                  "voraussetzung": voraus + "; 61 Orte, nur Abstiege und kurze ILS mit db_global", "daten": []}}
    for name in alle_teile():
        t = teile[name]
        if t["art"] == "aufz":
            aus["aufzaehlung"]["daten"] += t["daten"]
        elif t["art"] == "hc":
            aus["hc"]["daten"] = t["daten"]
        else:
            feld = {"zelle": "zellen", "gegen": "gegenprobe", "leicht": "leicht"}[t["art"]]
            aus[feld]["daten"].setdefault(t["zelle"], [])
            aus[feld]["daten"][t["zelle"]] += t["daten"]
    return aus


@lru_cache(maxsize=1)
def lade() -> dict:
    return json.loads(DATEI.read_text(encoding="utf-8"))
