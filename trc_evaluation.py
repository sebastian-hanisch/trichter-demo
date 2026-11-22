"""Auswertung der Instanz der Seite, Zahlformate und alle Verdikt-Zeilen als reine Funktionen (Art, Text).

Zwei Sorten von Verdikten:
* `verdict_*` beurteilt die EINE Instanz, die gerade eingestellt ist (Kernfragen der Seite).
* `anker_*` fasst die vorgerechneten Messreihen über viele Instanzen zusammen (Experimente); alle Zahlen kommen aus `trc_tabellen`.
"""

from dataclasses import dataclass
from fractions import Fraction

import numpy as np

import trc_constants as C
import trc_landscape as L
import trc_messung as M
import trc_scenario as SC
import trc_search as S
import trc_tabellen as TB
import trc_tour as T

# --------------------------------------------------------------------------------------------------------------------------------------
# Zahlformate (deutsch)


def de(x: float, stellen: int = 2, vorzeichen: bool = False) -> str:
    text = f"{x:+.{stellen}f}" if vorzeichen else f"{x:.{stellen}f}"
    return text.replace(".", ",").replace("-", "−")


def tsd(x: float) -> str:
    """Ganze Zahl mit geschütztem Leerzeichen als Tausendertrenner."""
    return f"{int(round(x)):,}".replace(",", " ")


def prozent(anteil: float, stellen: int = 0) -> str:
    return de(100.0 * anteil, stellen) + " %"


def bruch(q: Fraction) -> str:
    return str(q.numerator) if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def von_bis(a: str, b: str) -> str:
    """„a bis b“, bei gleichen Texten nur „a“."""
    return a if a == b else f"{a} bis {b}"


def fache(a: str, b: str) -> str:
    """„a- bis b-Fache“, bei gleichen Texten nur „a-Fache“."""
    return f"{a}-Fache" if a == b else f"{a}- bis {b}-Fache"


def fdc_text(r) -> str:
    return "nicht definiert" if r is None else de(r, 2, vorzeichen=True)


# --------------------------------------------------------------------------------------------------------------------------------------
# Instanz der Seite


@dataclass(frozen=True)
class Settings:
    enum: int = C.DEFAULT_ENUM
    familie: str = C.DEFAULT_FAMILIE
    n: int = C.DEFAULT_N
    seed: int = C.DEFAULT_SEED
    abstiege: int = C.DEFAULT_ABSTIEGE
    schwelle: int = C.DEFAULT_SCHWELLE
    anteil: int = C.DEFAULT_ANTEIL
    abschnitt: int = C.DEFAULT_ABSCHNITT
    ils: int = C.DEFAULT_ILS


def aufzaehlung_live(enum: int, familie: str, seed: int):
    """Instanz und Aufzählung für Experiment 1: bei 5 Orten das Handbeispiel, sonst die ersten Orte der gewählten Familie."""
    inst = SC.handbeispiel() if enum == 5 else SC.erzeuge(familie, enum, seed)
    return inst, L.aufzaehlung(inst.d)


def stichprobe_live(familie: str, n: int, seed: int, abstiege: int) -> L.Stichprobe:
    inst = SC.erzeuge(familie, n, seed)
    return L.abstiege(inst.d, inst.kennung, abstiege)


def ils_live(familie: str, n: int, seed: int, abschnitt: int, laenge: int, laeufe: int = C.LIVE_ILS_LAEUFE) -> dict:
    """Je Störoperator eine Serie iterierter Lokalsuchen von denselben Starttouren."""
    inst = SC.erzeuge(familie, n, seed)
    return {op: L.ils_laeufe(inst.d, inst.kennung, op, abschnitt, laenge * n, laeufe) for op in S.OPERATOREN}


def held_karp_live(familie: str, n: int, seed: int):
    return S.held_karp(SC.erzeuge(familie, n, seed).d)


@dataclass(frozen=True)
class Analysis:
    settings: Settings
    inst: SC.Instanz
    probe: L.Stichprobe
    ils: dict                 # Operator -> Stichprobe
    gefunden_laenge: float    # kürzeste Tour aller Stichproben der Seite
    gefunden: tuple
    exakt_laenge: float | None  # Held-Karp (nur bis 15 Orte)
    exakt: tuple | None
    ref_laenge: float         # Referenz der Kennzahlen: Held-Karp, wo vorhanden, sonst die beste gefundene Tour
    referenz: tuple
    kz: L.Kennzahlen          # Abstiege gegen die Referenz
    kz_gefunden: L.Kennzahlen  # Abstiege gegen die beste gefundene Tour
    kz_ils: dict              # Operator -> Kennzahlen
    paare: np.ndarray
    bild: L.Gruppenbild
    kurve: tuple              # (Schwelle, große Gruppen, Anteil der größten) für alle Schwellen des Reglers
    einzel: int
    kleinster: int | None
    paare_zahl: int
    paare_bis_2: int

    @property
    def bewiesen(self) -> bool:
        return self.exakt is not None

    @property
    def gefunden_ist_optimal(self):
        return None if self.exakt is None else abs(self.gefunden_laenge - self.exakt_laenge) <= 1e-9 * self.exakt_laenge


def analyse(settings: Settings, probe: L.Stichprobe = None, ils: dict = None, exakt=None) -> Analysis:
    """Setzt die (einzeln zwischenspeicherbaren) Teilrechnungen zur Auswertung der Seite zusammen."""
    s = settings
    inst = SC.erzeuge(s.familie, s.n, s.seed)
    probe = probe or stichprobe_live(s.familie, s.n, s.seed, s.abstiege)
    ils = ils or ils_live(s.familie, s.n, s.seed, s.abschnitt, s.ils)
    if exakt is None and s.n <= C.HELD_KARP_BIS:
        exakt = held_karp_live(s.familie, s.n, s.seed)
    gefunden_laenge, gefunden = min([probe.beste()] + [p.beste() for p in ils.values()], key=lambda x: x[0])
    if exakt is not None:
        ref_laenge, referenz = exakt[0], tuple(exakt[1])
        if abs(gefunden_laenge - ref_laenge) <= 1e-9 * ref_laenge:
            ref_laenge, referenz = gefunden_laenge, gefunden   # dieselbe Länge: die gefundene Tour ist die Referenz (bitgleiche Länge)
    else:
        ref_laenge, referenz = gefunden_laenge, gefunden
    paare = T.paarabstaende(probe.touren, s.n)
    anteil = s.anteil / 100.0
    kurve = tuple((g.schwelle, g.grosse, g.groesste)
                  for g in (L.gruppenbild(paare, probe.haeufigkeit, k, anteil) for k in range(C.SCHWELLE_MIN, C.SCHWELLE_MAX + 1)))
    kleinster, paare_zahl, bis_2 = L.kleinster_paarabstand(paare)
    return Analysis(
        s, inst, probe, ils, gefunden_laenge, gefunden, None if exakt is None else exakt[0], None if exakt is None else tuple(exakt[1]),
        ref_laenge, referenz, L.kennzahlen(probe, referenz, ref_laenge), L.kennzahlen(probe, gefunden, gefunden_laenge),
        {op: L.kennzahlen(p, referenz, ref_laenge) for op, p in ils.items()}, paare,
        L.gruppenbild(paare, probe.haeufigkeit, s.schwelle, anteil), kurve, L.einzelne_optima_ab(probe.haeufigkeit, anteil), kleinster, paare_zahl, bis_2,
    )


def grosse_marken(marken, haeufigkeit, anteil: int) -> list:
    """Nummern der großen Gruppen (mindestens `anteil` Prozent der Läufe), in aufsteigender Reihenfolge."""
    laeufe = sum(haeufigkeit)
    summe = {}
    for g, h in zip(marken, haeufigkeit):
        summe[g] = summe.get(g, 0) + h
    return sorted(g for g, s in summe.items() if s * 100 >= anteil * laeufe)


def eine_gruppe_ab_live(kurve) -> int | None:
    """Kleinste Schwelle des Reglers, ab der die Instanz der Seite durchgehend genau eine große Gruppe hat."""
    ergebnis = None
    for schwelle, grosse, _ in sorted(kurve, reverse=True):
        if grosse == 1:
            ergebnis = schwelle
        else:
            break
    return ergebnis


def ils_sekunden(n: int, laenge: int) -> int:
    """Grobe Rechenzeit der drei ILS-Serien der Seite in Sekunden (gemessen beim Bau auf einem Arbeitsplatzrechner:
    rund 1 s bei n = 30 und 3 s bei n = 61 mit 2·n Störungen, 14 s bei n = 61 mit 10·n)."""
    return max(1, round(0.8 * (n / 30.0) ** 2.1 * laenge / 2.0))


# --------------------------------------------------------------------------------------------------------------------------------------
# Verdikte zur Instanz der Seite


def verdict_aufzaehlung(n: int, touren: int, optima: int, erfolg: Fraction, fdc, hand: bool) -> tuple[str, str]:
    """Experiment 1: was die vollständige Aufzählung an dieser einen Instanz zeigt."""
    kopf = "Handbeispiel, n = 5" if hand else f"n = {n}"
    r = "nicht definiert (alle Touren gleich lang)" if fdc is None else f"r = {de(fdc, 2, vorzeichen=True)}"
    if optima == 1:
        return "success", (f"**{kopf}: {tsd(touren)} Touren, genau ein lokales 2-opt-Optimum.** Jeder steilste Abstieg endet in der kürzesten Tour; "
                           f"FDC über alle Touren {r}. Von mehreren Trichtern kann hier keine Rede sein.")
    anteil = f"{bruch(erfolg)} der Starttouren ({prozent(float(erfolg), 1)})" if erfolg.denominator <= 100 else f"{prozent(float(erfolg), 1)} der Starttouren"
    return "info", (f"**{kopf}: {tsd(touren)} Touren, {optima} lokale 2-opt-Optima.** Der steilste Abstieg endet von {anteil} in der kürzesten Tour; FDC über alle Touren {r}. Mehrere Optima heißen noch nicht mehrere Trichter: "
                    "dazu müssten sie in getrennten Gruppen liegen.")


def verdict_tal(fdc, neben: int, verschieden: int, laeufe: int, bewiesen: bool) -> tuple[str, str]:
    """Kernfrage 1. `neben` = verschiedene Endpunkte ohne die Referenz."""
    ref = ("Referenz: per Held-Karp bewiesen kürzeste Tour." if bewiesen
           else "Referenz: beste gefundene Tour aller Stichproben dieser Seite, nicht bewiesen optimal.")
    if fdc is None:
        grund = (f"neben der Referenz gibt es nur {neben} verschiedene Endpunkte (mindestens {L.FDC_MINDESTZAHL} nötig)" if neben < L.FDC_MINDESTZAHL
                 else "Länge oder Abstand der Endpunkte streuen nicht")
        return "warning", f"**Die FDC ist an dieser Instanz nicht definiert:** {grund}. {verschieden} verschiedene Endpunkte aus {laeufe} Abstiegen. {ref}"
    if fdc > 0:
        return "success", (f"**Ein Tal im Sinn positiver FDC:** r = {de(fdc, 2, vorzeichen=True)} über {neben} verschiedene Endpunkte neben der Referenz "
                           f"({laeufe} Abstiege). Näher an der Referenz heißt hier im Mittel kürzer. {ref}")
    return "warning", (f"**Kein Tal im Sinn positiver FDC an dieser Instanz:** r = {de(fdc, 2, vorzeichen=True)} über {neben} verschiedene Endpunkte neben der Referenz "
                       f"({laeufe} Abstiege). {ref}")


def verdict_gruppen(schwelle: int, anteil: int, grosse: int, groesste: float, einzel: int, verschieden: int, eine_ab) -> tuple[str, str]:
    """Kernfrage 2: Zahl großer Gruppen bei der eingestellten Schwelle; `eine_ab` aus `eine_gruppe_ab_live`."""
    zusatz = f" Einzelne Endpunkte mit mindestens {anteil} % der Abstiege (das ist keine Gruppierung): {einzel}."
    if grosse == 1:
        return "info", (f"**Bei {schwelle} Kanten: eine große Gruppe** mit {prozent(groesste)} der Abstiege ({verschieden} verschiedene Endpunkte)." + zusatz)
    if grosse == 0:
        return "info", (f"**Bei {schwelle} Kanten erreicht keine Gruppe {anteil} % der Abstiege** (die größte hat {prozent(groesste)}): "
                        f"die {verschieden} verschiedenen Endpunkte liegen bei dieser Schwelle einzeln oder in kleinen Gruppen." + zusatz)
    if eine_ab is None:
        folge = f"auch bei {C.SCHWELLE_MAX} Kanten bleibt es an dieser Instanz bei mehr oder weniger als einer großen Gruppe"
    else:
        folge = f"ab {eine_ab} Kanten ist es an dieser Instanz genau eine"
    return "warning", (f"**Bei {schwelle} Kanten: {grosse} große Gruppen** (die größte hat {prozent(groesste)} der Abstiege). "
                       f"Die Zahl hängt an der Schwelle: {folge}." + zusatz)


def verdict_operator(w: int, laenge: int, laeufe: int, global_: int, lokal: int, kick: int) -> tuple[str, str]:
    """Kernfrage 3: verschiedene Endpunkte je Störoperator an der Instanz der Seite."""
    kopf = (f"**{laeufe} Läufe je Operator, {laenge}·n Störungen:** db_global endet in {global_}, db_lokal (Abschnitte höchstens {w}) in {lokal}, "
            f"kick_2opt in {kick} verschiedenen Touren.")
    if global_ == lokal == kick == 1:
        return "info", kopf + " Alle Läufe enden in derselben Tour: an dieser Instanz unterscheidet der Störoperator die Stichprobe nicht."
    if lokal > global_:
        return "info", kopf + f" db_lokal streut hier auf das {de(lokal / global_, 1)}-Fache von db_global. Eine Instanz mit {laeufe} Läufen ist ein Beispiel, kein Befund."
    return "info", kopf + f" db_lokal streut hier nicht breiter als db_global. Eine Instanz mit {laeufe} Läufen ist ein Beispiel, kein Befund."


# --------------------------------------------------------------------------------------------------------------------------------------
# Verdikte über die vorgerechneten Messreihen


def anker_aufzaehlung(zeile: dict, zeile_zwei: dict) -> tuple[str, str]:
    """`zeile`: alle aufgezählten Instanzen (vier Familien), `zeile_zwei`: nur gleichverteilt und geclustert."""
    o, o2 = zeile["optima"], zeile_zwei["optima"]
    return "info", (f"**{zeile['instanzen']} aufgezählte Instanzen mit n = 8 bis 10 (vier Familien):** je Instanz {int(o['min'])} bis {int(o['max'])} lokale Optima, "
                    f"{zeile['genau_eins']} Instanzen haben genau eines; der steilste Abstieg endet im Mittel von {prozent(zeile['erfolg_mittel'])} der Starttouren in der kürzesten Tour "
                    f"(kleinster Wert {prozent(zeile['erfolg']['min'])}). Nur gleichverteilt und geclustert ({zeile_zwei['instanzen']} Instanzen): {int(o2['min'])} bis {int(o2['max'])}. "
                    "Das sind Zählungen an diesen Instanzen, keine Obergrenzen. So wenige Optima lassen keine Aussage über Gruppen zu: dafür braucht es größere n.")


def anker_tal(zeilen: dict) -> tuple[str, str]:
    """`zeilen`: Zellname -> tal_zeile."""
    definiert = sum(z["definiert"] for z in zeilen.values())
    positiv = sum(z["positiv"] for z in zeilen.values())
    instanzen = sum(z["instanzen"] for z in zeilen.values())
    mediane = [z["fdc"]["median"] for z in zeilen.values()]
    kleinste = min(z["fdc"]["min"] for z in zeilen.values())
    groesste = max(z["fdc"]["max"] for z in zeilen.values())
    text = (f"**{instanzen} Instanzen (n = 30 und 40, gleichverteilt und geclustert, je {M.ABSTIEGE} Abstiege):** die FDC ist in {definiert} Instanzen definiert und in {positiv} davon positiv; "
            f"Median je Zelle {de(min(mediane))} bis {de(max(mediane))}, einzelne Instanzen {de(kleinste)} bis {de(groesste)}. "
            + ("Das Vorzeichen ist in allen diesen Instanzen dasselbe, die Höhe streut von Instanz zu Instanz. " if positiv == definiert == instanzen
               else "Das Vorzeichen ist nicht in allen Instanzen dasselbe. ")
            + "Referenz ist die beste gefundene Tour, nicht bewiesen optimal.")
    return ("success" if positiv == definiert == instanzen else "warning"), text


def anker_gruppen(drei: dict, vier: dict, weit: dict, eine_ab, instanzen: int, paare: dict) -> tuple[str, str]:
    """`drei`, `vier`, `weit`: Zusammenfassung über alle Instanzen bei 3 Kanten, 4 Kanten und der Schwelle 0,2·n
    (je {'grosse': (min, max), 'mediane': (min, max), 'groesste': (min, max) der Zellmediane})."""
    def stufe(name, d):
        lo, hi = d["grosse"]
        zahl = (f"genau {lo} große Gruppe" + ("" if lo == 1 else "n")) if lo == hi else f"{lo} bis {hi} große Gruppen"
        return (f"bei {name} je Instanz {zahl} (Median je Zelle {von_bis(de(d['mediane'][0], 1), de(d['mediane'][1], 1))}, "
                f"Anteil der größten Gruppe im Median {von_bis(prozent(d['groesste'][0]), prozent(d['groesste'][1]))})")
    ab = (f"Ab {eine_ab} Kanten hat jede der {instanzen} Instanzen genau eine große Gruppe." if eine_ab is not None
          else f"Auch bei {M.SCHWELLEN[-1]} Kanten hat nicht jede der {instanzen} Instanzen genau eine große Gruppe.")
    text = (f"**{instanzen} Instanzen (n = 30 und 40, je {M.ABSTIEGE} Abstiege, große Gruppe ab {round(M.MINDESTANTEIL * 100)} % der Abstiege):** "
            f"{stufe('3 Kanten', drei)}; {stufe('4 Kanten', vier)}; {stufe('0,2·n Kanten', weit)}. {ab} "
            f"**Die Zahl der Gruppen hängt hier von Schwelle und Mindestanteil ab; ein klarer Beleg für mehrere getrennte Trichter fehlt in dieser Messung.** "
            f"Unter 3 Kanten lässt sich bei paarweise verschiedenen Tourlängen nichts gruppieren: unter {tsd(paare['paare'])} Paaren verschiedener Endpunkte hatten {paare['bis_2']} einen Kantenabstand von höchstens 2 "
            f"(kleinster Abstand {paare['min_abstand']}).")
    return "info", text


def anker_operator(w: int, zeilen: dict) -> tuple[str, str]:
    """`zeilen`: Zellname -> operator_zeile für db_lokal mit Abschnittslänge w gegen db_global."""
    mediane = [z["verhaeltnis"]["median"] for z in zeilen.values()]
    instanzen = sum(z["instanzen"] for z in zeilen.values())
    mehr = sum(z["mehr"] for z in zeilen.values())
    gleich = sum(z["gleich"] for z in zeilen.values())
    ueber_eins = sum(1 for z in zeilen.values() if z["bereich"] is not None and z["bereich"][0] > 1.0)
    definiert = sum(z["fdc_definiert"] for z in zeilen.values())
    hoeher = sum(z["fdc_hoeher"] for z in zeilen.values())
    text = (f"**db_lokal mit Abschnitten höchstens {w} gegen db_global ({instanzen} Instanzen in {len(zeilen)} Zellen, kurze ILS mit 2·n Störungen, {M.ILS_LAEUFE} Läufe je Instanz und Operator, gleiche Starttouren):** "
            f"im Median je Zelle das {fache(de(min(mediane)), de(max(mediane)))} an verschiedenen Endpunkten; mehr in {mehr} von {instanzen} Instanzen, gleich viele in {gleich}. "
            f"Der Vertrauensbereich des Medians liegt in {ueber_eins} von {len(zeilen)} Zellen ganz über 1. "
            f"Die FDC der ILS-Endpunkte ist in {definiert} Instanzen für beide Operatoren definiert und in {hoeher} davon bei db_lokal höher.")
    return ("success" if ueber_eins == len(zeilen) else "info"), text


def anker_laenge(zeilen: dict, operator: str) -> tuple[str, str]:
    """`zeilen`: Zellname -> laenge_zeile für einen Operator (2·n gegen 10·n Störungen)."""
    instanzen = sum(z["instanzen"] for z in zeilen.values())
    weniger = sum(z["weniger"] for z in zeilen.values())
    gleich = sum(z["gleich"] for z in zeilen.values())
    faktoren = [z["kostenfaktor"]["median"] for z in zeilen.values()]
    text = (f"**10·n statt 2·n Störungen ({operator}, {instanzen} Instanzen):** weniger verschiedene Endpunkte in {weniger} Instanzen, gleich viele in {gleich}; "
            f"die Auswertungen je Lauf steigen im Median je Zelle auf das {fache(de(min(faktoren), 1), de(max(faktoren), 1))}.")
    return "info", text


def gruppen_stufen(daten: dict, zellen=M.ZELLEN) -> tuple:
    """Eingaben für `anker_gruppen` aus der Messdatei: Stufen 3 Kanten, 4 Kanten und 0,2·n je Zelle zusammengefasst."""
    def fasse(schwelle_von_n):
        zeilen = [TB.gruppen_zeile(TB.eintraege(daten, "zellen", f, n), schwelle_von_n(n)) for f, n in zellen]
        return {"grosse": (int(min(z["grosse"]["min"] for z in zeilen)), int(max(z["grosse"]["max"] for z in zeilen))),
                "mediane": (min(z["grosse"]["median"] for z in zeilen), max(z["grosse"]["median"] for z in zeilen)),
                "groesste": (min(z["groesste"]["median"] for z in zeilen), max(z["groesste"]["median"] for z in zeilen))}
    listen = TB.alle_zellen(daten)
    return (fasse(lambda n: 3), fasse(lambda n: 4), fasse(lambda n: n // 5), TB.eine_gruppe_ab(listen), sum(len(x) for x in listen), TB.paare_summe(listen))
