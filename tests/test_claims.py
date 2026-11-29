"""Claims: jede Zahl der README wird hier nachgerechnet oder gegen die Messdatei gehalten.

* Der Befund-Block (Tabellen 1 bis 6 und die Verdikt-Sätze) wird aus `data/trc_messung.json` neu erzeugt und mit der README verglichen (exakt:
  es wird nur die Datei gelesen und formatiert, nichts neu gerechnet).
* Die Sätze im Abschnitt Kernfrage und die Spalte „Neumessung“ werden aus derselben Datei als Textbausteine gebaut und in der README gesucht.
* Das Handbeispiel und die Zählformeln werden exakt gerechnet (Brüche, Ganzzahlen).
* Dass die Messdatei selbst zur Rechnung passt, prüft `tests/test_messung.py` (Neurechnung einzelner Datensätze als Band).
"""

import importlib.util
import math
import re
from fractions import Fraction as Fr
from pathlib import Path

import pytest

import trc_evaluation as EV
import trc_landscape as L
import trc_messung as M
import trc_tabellen as TB
import trc_tour as T

WURZEL = Path(__file__).resolve().parent.parent
README = (WURZEL / "README.md").read_text(encoding="utf-8")
DATEN = M.lade()


def _block_modul():
    spec = importlib.util.spec_from_file_location("trc_readme_block", WURZEL / "tools" / "trc_readme_block.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _abschnitt(titel: str) -> str:
    m = re.search(r"^## " + re.escape(titel) + r"\n(.*?)(?=^## |\Z)", README, re.S | re.M)
    assert m, f"Abschnitt fehlt: {titel}"
    return m.group(1)


def _zeilen(feld="zellen"):
    return {(f, n): TB.eintraege(DATEN, feld, f, n) for f, n in M.ZELLEN}


def test_befund_block_stimmt_zeile_fuer_zeile_mit_der_messdatei():
    b = _block_modul()
    neu = b.block(DATEN)
    assert b.in_readme(README, neu) == README
    assert neu.count("\n### ") + 1 == 6 and len(neu) > 5000
    assert "@@" not in README and README.count("TODO") == 0      # kein Platzhalter mehr: der Live-Link steht seit dem Deploy


def test_die_verdikt_saetze_der_app_stehen_woertlich_in_der_readme():
    """Zwei Fassungen desselben Textes (App und README) kommen aus denselben Funktionen."""
    saetze = [
        EV.anker_aufzaehlung(TB.aufzaehlung_zeile(DATEN), TB.aufzaehlung_zeile(DATEN, familien=("gleich", "cluster")))[1],
        EV.anker_tal({TB.zellname(f, n): TB.tal_zeile(liste) for (f, n), liste in _zeilen().items()})[1],
        EV.anker_gruppen(*EV.gruppen_stufen(DATEN))[1],
        EV.anker_laenge({TB.zellname(f, n): TB.laenge_zeile(liste, "db_global", 5) for (f, n), liste in _zeilen().items()}, "db_global")[1],
    ] + [EV.anker_operator(w, {TB.zellname(f, n): TB.operator_zeile(liste, w) for (f, n), liste in _zeilen().items()})[1] for w in (3, 5, 8)]
    for satz in saetze:
        assert satz in README, satz[:90]


def test_handbeispiel_tabelle(hand_auf):
    h = _abschnitt("Befunde (gemessen, keine Behauptungen)")
    g = hand_auf.global_index
    anderes = [o for o in hand_auf.optima if o != g][0]
    assert "| Touren, Nachbarn je Tour | 12, 5 |" in h and (T.zahl_touren(5), T.zahl_nachbarn(5)) == (12, 5)
    assert "| Längen der 12 Touren | " + ", ".join(str(int(x)) for x in hand_auf.laengen) + " |" in h
    assert f"Länge {int(hand_auf.laengen[g])} (kürzeste Tour) und Länge {int(hand_auf.laengen[anderes])}, Kantenabstand {int(hand_auf.abstand_global[anderes])}" in h
    assert f"| {hand_auf.einzugsgebiet(g)} und {hand_auf.einzugsgebiet(anderes)} Starttouren, Erfolg {EV.bruch(hand_auf.erfolg)} |" in h
    assert "r² = 243/590, r = +0,6418" in h and round(math.sqrt(243 / 590), 4) == 0.6418 and hand_auf.fdc_alle == pytest.approx(math.sqrt(243 / 590), abs=1e-12)
    q = [L.stoerung_exakt(hand_auf, anderes, k).get(g, Fr(0)) for k in (1, 2, 3)]
    r = [L.stoerung_exakt(hand_auf, g, k).get(anderes, Fr(0)) for k in (1, 2, 3)]
    assert "| " + " / ".join(EV.bruch(x) for x in q) + " |" in h and "| 4/5 / 4/5 / 104/125 |" in h
    assert "| " + " / ".join(EV.bruch(x) for x in r) + " |" in h and "| 0 / 4/25 / 4/25 |" in h
    assert "| " + " / ".join(EV.bruch(1 - (1 - q[0]) ** j) for j in (1, 2, 3)) + " |" in h and "4/5 / 24/25 / 124/125" in h
    kosten = hand_auf.auswertungen.tolist()
    assert "| " + ", ".join(str(k) for k in kosten) + f"; zusammen {sum(kosten)}, im Mittel {EV.bruch(Fr(sum(kosten), 12))} |" in h and sum(kosten) == 142
    d = [int(x) for x in hand_auf.abstand_global]
    mittel = [Fr(sum(int(l) for l, x in zip(hand_auf.laengen, d) if x == a), d.count(a)) for a in (0, 2, 3, 5)]
    assert "| " + " / ".join(EV.bruch(m) for m in mittel) + " |" in h and "29 / 181/5 / 199/5 / 47" in h
    assert "| 1 / 5 / 5 / 0 / 1 |" in h and [d.count(a) for a in (0, 2, 3, 4, 5)] == [1, 5, 5, 0, 1]
    assert "10/12 und 2/12 der Abstiege" in h


def test_zaehlformeln_und_umfang_im_modell_und_in_der_methodik():
    modell, methodik = _abschnitt("Modell"), _abschnitt("Methodik")
    assert "(n = 5: 5, n = 30: 405, n = 40: 740)" in modell and [T.zahl_nachbarn(n) for n in (5, 30, 40)] == [5, 405, 740]
    assert "bis 15 Orte" in modell and EV.C.HELD_KARP_BIS == 15
    assert "weniger als 4" in modell and L.FDC_MINDESTZAHL == 4 and "s mindestens 3" in modell and L.SCHWELLE_MIN == 3
    assert "mindestens 10 % der Abstiege" in modell and M.MINDESTANTEIL == 0.10 and (EV.C.ANTEIL_MIN, EV.C.ANTEIL_MAX) == (5, 20)
    assert "w = 3, 5 oder 8" in modell and EV.C.ABSCHNITTE == (3, 5, 8) and "drei zufällige 2-opt-Züge" in modell
    assert "L = 2·n (kurz) oder 10·n (lang)" in modell and (M.KURZ, M.LANG) == (2, 10)
    assert "80 Instanzen in vier Zellen" in methodik and len(M.ZELLEN) * M.INSTANZEN == 80
    assert "200 Abstiegen, sieben kurzen und zwei langen ILS-Serien zu je 60 Läufen" in methodik
    assert (M.ABSTIEGE, len(M.ILS_KURZ), len(M.ILS_LANG), M.ILS_LAEUFE) == (200, 7, 2, 60)
    assert "40 weiteren Instanzen (Nummern 20 bis 29" in methodik and len(M.ZELLEN) * (M.GEGENPROBE[1] - M.GEGENPROBE[0]) == 40 and M.GEGENPROBE == (20, 30)
    assert "80 Instanzen mit n = 20 und 60" in methodik and len(M.LEICHT) * M.INSTANZEN == 80 and {n for _, n in M.LEICHT} == {20, 60}
    assert "200 aufgezählte Instanzen mit n = 8 bis 10" in methodik and len(DATEN["aufzaehlung"]["daten"]) == 200
    assert "bei 20 Instanzen der 6. bis 15. Wert" in methodik and L.median_bereich(list(range(1, 21)))[:2] == (6.0, 15.0)
    assert "je 20 ILS-Läufe für drei Operatoren" in methodik and EV.C.LIVE_ILS_LAEUFE == 20


def _fa(x, stellen=2):
    return EV.de(x, stellen)


def _ohne_nbsp(text: str) -> str:
    return text.replace(" ", " ")


def test_kernbefund_und_neumessung_stehen_mit_den_zahlen_der_messdatei_in_der_readme():
    kern = _abschnitt("Kernfrage")
    neu = _abschnitt("Befunde und Korrekturen gegenüber der Vormessung")
    zellen, gegen = _zeilen(), _zeilen("gegenprobe")
    tal = [TB.tal_zeile(l) for l in zellen.values()]
    # 1. Tal
    assert sum(t["positiv"] for t in tal) == sum(t["instanzen"] for t in tal) == 80 and "in 80 von 80 Instanzen positiv" in kern
    mediane = [t["fdc"]["median"] for t in tal]
    bereich = f"Median je Zelle {_fa(min(mediane))} bis {_fa(max(mediane))}, einzelne Instanzen {_fa(min(t['fdc']['min'] for t in tal))} bis {_fa(max(t['fdc']['max'] for t in tal))}"
    assert bereich in kern and bereich in neu
    tg = [TB.tal_zeile(l) for l in gegen.values()]
    assert sum(t["positiv"] for t in tg) == sum(t["instanzen"] for t in tg) == 40 and "in 40 von 40" in kern
    leicht = {(f, n): TB.tal_zeile(TB.eintraege(DATEN, "leicht", f, n)) for f, n in M.LEICHT}
    assert sum(leicht[k]["positiv"] for k in leicht if k[1] == 60) == sum(leicht[k]["instanzen"] for k in leicht if k[1] == 60) == 40
    assert (sum(leicht[k]["positiv"] for k in leicht if k[1] == 20), sum(leicht[k]["definiert"] for k in leicht if k[1] == 20)) == (38, 39) and "in 38 von 39 Instanzen" in kern
    negativ = [e["abstiege"]["fdc"] for e in TB.eintraege(DATEN, "leicht", "gleich", 20) if e["abstiege"]["fdc"] is not None and e["abstiege"]["fdc"] <= 0]
    assert len(negativ) == 1 and f"eine gleichverteilte Instanz hat {_fa(negativ[0])}" in kern
    # 2. Gruppen
    drei, vier, weit, ab, instanzen, paare = EV.gruppen_stufen(DATEN)
    assert f"hat eine Instanz {drei['grosse'][0]} bis {drei['grosse'][1]} große Gruppen, bei 4 Kanten {vier['grosse'][0]} bis {vier['grosse'][1]}, ab {ab} Kanten hat jede der {instanzen} Instanzen genau eine" in kern
    ab_gegen = TB.eine_gruppe_ab(TB.alle_zellen(DATEN, "gegenprobe"))
    assert f"(Gegenprobe: ab {ab_gegen} Kanten)" in kern and f"(Gegenprobe: ab {ab_gegen})" in neu
    assert _ohne_nbsp(f"unter {EV.tsd(paare['paare'])} Paaren") in kern and paare["bis_2"] == 0 and paare["min_abstand"] == 3
    pg = TB.paare_summe(TB.alle_zellen(DATEN, "gegenprobe"))
    assert _ohne_nbsp(f"0 von {EV.tsd(paare['paare'])} (Gegenprobe: 0 von {EV.tsd(pg['paare'])})") in neu and pg["bis_2"] == 0
    bei4 = [e["abstiege"]["gruppen"]["4"][0] for l in zellen.values() for e in l]
    assert (bei4.count(0), bei4.count(3)) == (1, 1) and "eine Instanz ohne große Gruppe, eine mit drei" in neu
    gegen3 = [e["abstiege"]["gruppen"]["3"][0] for l in gegen.values() for e in l]
    assert f"je Instanz {drei['grosse'][0]} bis {drei['grosse'][1]} (Gegenprobe: {min(gegen3)} bis {max(gegen3)})" in neu
    assert _ohne_nbsp(f"Median {EV.prozent(weit['groesste'][0])} bis {EV.prozent(weit['groesste'][1])}") in neu
    # 3. Operator
    for w in (3, 5, 8):
        z = [TB.operator_zeile(l, w) for l in zellen.values()]
        m = [x["verhaeltnis"]["median"] for x in z]
        assert f"{_fa(min(m))}- bis {_fa(max(m))}-Fache" in kern, w
        if w == 3:
            assert f"mehr in {sum(x['mehr'] for x in z)} von 80 Instanzen" in kern and sum(1 for x in z if x["bereich"][0] > 1) == 3 and "in 3 von 4 Zellen ganz über 1" in kern
        if w == 5:
            assert f"mehr in {sum(x['mehr'] for x in z)} von 80" in kern and sum(1 for x in z if x["bereich"][0] > 1) == 0 and "in keiner der 4 Zellen ganz über 1" in kern
            assert f"{_fa(min(m))}- bis {_fa(max(m))}-Faches bei Abschnitten höchstens 5, mehr in {sum(x['mehr'] for x in z)} von 80 Instanzen" in neu
            assert (sum(x["fdc_definiert"] for x in z), sum(x["fdc_hoeher"] for x in z)) == (69, 36) and "in 69 Instanzen für beide Operatoren definiert und in 36 davon" in neu
            assert " und ".join(f"{EV.de(100 * x['treffer_global']['median'], 0)} %" for x in (z[0], z[2])) in neu
    gl30 = zellen[("gleich", 30)]
    assert " / ".join(_fa(TB.operator_zeile(gl30, w)["verhaeltnis"]["median"]) for w in (3, 5, 8)) + " mit der echten Double-Bridge" in neu
    kick = [TB.operator_zeile(l, 5, gegen="kick_2opt")["verhaeltnis"]["median"] for l in zellen.values()]
    assert f"Median des Verhältnisses {_fa(min(kick))} bis {_fa(max(kick))} je Zelle" in kern and " / ".join(_fa(k) for k in kick) + " (weniger)" in neu
    # 4. Länge
    lg = [TB.laenge_zeile(l, "db_global", 5) for l in zellen.values()]
    ll = [TB.laenge_zeile(l, "db_lokal", 5) for l in zellen.values()]
    assert (sum(x["weniger"] for x in lg), sum(x["weniger"] for x in ll)) == (80, 79) and "in 80 von 80 Instanzen (`db_global`) und in 79 von 80" in kern
    faktoren = [x["kostenfaktor"]["median"] for x in lg + ll]
    assert f"das {_fa(min(faktoren), 1)}- bis {_fa(max(faktoren), 1)}-Fache" in kern and f"das {_fa(min(faktoren), 1)}- bis {_fa(max(faktoren), 1)}-Fache" in neu
    assert "weniger in 159 von 160 Fällen (80 und 79 von je 80)" in neu

    # 5. Abschnittstausch der Vormessung
    def schl(o):
        return M.ils_schluessel(o, 5, M.KURZ)

    tausch, mehr, kick_t = [], 0, []
    for l in zellen.values():
        a = [e["ils"][schl("tausch_global")]["verschieden"] for e in l]
        b = [e["ils"][schl("tausch_lokal")]["verschieden"] for e in l]
        k = [e["ils"][schl("kick_2opt")]["verschieden"] for e in l]
        tausch.append(L.median([y / x for x, y in zip(a, b)]))
        kick_t.append(L.median([y / x for x, y in zip(a, k)]))
        mehr += sum(1 for x, y in zip(a, b) if y > x)
    assert f"{_fa(min(tausch))} bis {_fa(max(tausch))} je Zelle (mehr in {mehr} von 80 Instanzen)" in kern
    assert f"{_fa(min(tausch))} bis {_fa(max(tausch))} (mehr in {mehr} von 80)" in neu
    assert " / ".join(_fa(k) for k in kick_t) + " (wie geplant)" in neu

    # Tabelle der Neumessung: Mediane je Zelle
    def med(feldname, f, n, stellen):
        return _fa(TB.tal_zeile(zellen[(f, n)])[feldname]["median"], stellen)

    assert f"{med('verschieden', 'gleich', 30, 0)} / {med('verschieden', 'gleich', 40, 0)} gleichverteilt, {med('verschieden', 'cluster', 30, 0)} / {med('verschieden', 'cluster', 40, 0)} geclustert" in neu
    assert f"{med('luecke', 'gleich', 30, 2)} / {med('luecke', 'gleich', 40, 2)} % gleichverteilt, {med('luecke', 'cluster', 30, 2)} / {med('luecke', 'cluster', 40, 2)} % geclustert" in neu
    aus = {k: _ohne_nbsp(EV.tsd(TB.tal_zeile(l)["auswertungen"]["median"])) for k, l in zellen.items()}
    assert f"{aus[('gleich', 30)]} / {aus[('cluster', 30)]} (n = 30), {aus[('gleich', 40)]} / {aus[('cluster', 40)]} (n = 40), hier mit der Starttour gezählt" in neu
    zwei, alle = TB.aufzaehlung_zeile(DATEN, familien=("gleich", "cluster")), TB.aufzaehlung_zeile(DATEN)
    assert f"1 bis {int(zwei['optima']['max'])} ({zwei['instanzen']} Instanzen, zwei Familien), 1 bis {int(alle['optima']['max'])} ({alle['instanzen']} Instanzen, vier Familien)" in neu
    hc = TB.tal_zeile(DATEN["hc"]["daten"])
    g, v = hc["gem_kanten"], hc["verschieden"]
    assert f"{_fa(100 * g['median'], 0)} % [{_fa(100 * g['min'], 0)}; {_fa(100 * g['max'], 0)}] gemeinsame Kanten, {_fa(v['median'], 0)} [{_fa(v['min'], 0)}; {_fa(v['max'], 0)}] von 200" in neu


def test_zahl_zu_test_tabelle_nennt_nur_vorhandene_tests():
    tests = _abschnitt("Tests")
    namen = set(re.findall(r"`(tests/test_[a-z_0-9]+\.py)`", tests))
    assert len(namen) >= 10
    for name in namen:
        assert (WURZEL / name).is_file(), name
    vorhanden = {f"tests/{p.name}" for p in (WURZEL / "tests").glob("test_*.py")}
    assert vorhanden <= namen, sorted(vorhanden - namen)
