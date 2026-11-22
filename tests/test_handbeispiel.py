"""Das Handbeispiel des Plans (5 Orte, erfundene ganzzahlige Entfernungen) als exakte Tests: Ganzzahlen und Brüche, keine Toleranz.

Die Erwartungswerte stehen als Rechnung oder als von Hand aufgezählte Liste hier; der Code der Demo liefert sie über die
Matrizen-Aufzählung, die explizite Referenz aus `conftest.py` über Kantenmengen."""

import math
from fractions import Fraction as Fr

import pytest

import trc_landscape as L
import trc_tour as T

LAENGEN = [43, 46, 31, 39, 42, 47, 34, 45, 30, 33, 29, 37]   # von Hand: Summe der fünf Kanten jeder der 12 Touren


def test_zahl_der_touren_und_nachbarn():
    # (n-1)!/2 Touren und n(n-3)/2 Nachbarn
    assert [T.zahl_touren(n) for n in (5, 6, 8, 9, 10)] == [24 // 2, 120 // 2, 5040 // 2, 40320 // 2, 362880 // 2] == [12, 60, 2520, 20160, 181440]
    assert [T.zahl_nachbarn(n) for n in (5, 10, 30, 40)] == [5 * 2 // 2, 10 * 7 // 2, 30 * 27 // 2, 40 * 37 // 2] == [5, 35, 405, 740]
    assert len(T.alle_touren(5)) == 12 and len(T.zuege(5)) == 5


def test_die_zwoelf_laengen(hand_auf, hand_explizit):
    assert [int(x) for x in hand_auf.laengen] == LAENGEN
    assert hand_explizit.laenge == LAENGEN
    assert len(set(LAENGEN)) == 12   # keine Gleichstände


def test_abstandsverteilung_von_jeder_tour(hand_explizit):
    # 1 Tour im Abstand 0, 5 im Abstand 2 (die Nachbarn), 5 im Abstand 3, keine im Abstand 4, 1 im Abstand 5 (die Gegentour)
    for i in range(12):
        assert sorted(hand_explizit.abstand(i, j) for j in range(12)) == [0] + [2] * 5 + [3] * 5 + [5]
        assert sorted(hand_explizit.nachbarn(i)) == sorted(j for j in range(12) if hand_explizit.abstand(i, j) == 2)


def test_zwei_lokale_optima_mit_abstand_3(hand_auf):
    optima = hand_auf.optima
    assert sorted(int(hand_auf.laengen[o]) for o in optima) == [29, 30]
    assert int(hand_auf.laengen[hand_auf.global_index]) == 29
    anderes = [o for o in optima if o != hand_auf.global_index][0]
    assert int(hand_auf.abstand_global[anderes]) == 3
    assert T.kantenabstand(hand_auf.touren[anderes], hand_auf.touren[hand_auf.global_index]) == 3


def test_einzugsgebiete_10_und_2_und_erfolg_fuenf_sechstel(hand_auf):
    g = hand_auf.global_index
    anderes = [o for o in hand_auf.optima if o != g][0]
    assert hand_auf.einzugsgebiet(g) == 10 and hand_auf.einzugsgebiet(anderes) == 2
    assert hand_auf.erfolg == Fr(10, 12) == Fr(5, 6)


def test_fdc_ueber_alle_touren_ist_wurzel_aus_243_durch_590(hand_auf):
    # exakt in Brüchen aus den Handwerten: Abstände zur besten Tour und Längen
    d = [int(x) for x in hand_auf.abstand_global]
    md, ml = Fr(sum(d), 12), Fr(sum(LAENGEN), 12)
    sxy = sum((a - md) * (b - ml) for a, b in zip(d, LAENGEN))
    sxx = sum((a - md) ** 2 for a in d)
    syy = sum((b - ml) ** 2 for b in LAENGEN)
    assert sxy > 0 and sxy * sxy / (sxx * syy) == Fr(243, 590)
    assert hand_auf.fdc_alle == pytest.approx(math.sqrt(243 / 590), abs=1e-12)
    assert round(hand_auf.fdc_alle, 4) == 0.6418


def test_mittlere_laenge_je_abstand(hand_auf):
    d = [int(x) for x in hand_auf.abstand_global]
    mittel = {a: Fr(sum(l for l, x in zip(LAENGEN, d) if x == a), d.count(a)) for a in (0, 2, 3, 5)}
    assert mittel == {0: Fr(29), 2: Fr(181, 5), 3: Fr(199, 5), 5: Fr(47)}
    assert mittel[0] < mittel[2] < mittel[3] < mittel[5]


def test_gruppen_bei_schwelle_3_eine_und_schwelle_2_abgewiesen(hand_auf):
    g = hand_auf.global_index
    optima = [g] + [o for o in hand_auf.optima if o != g]
    haeufigkeit = [hand_auf.einzugsgebiet(o) for o in optima]            # 10 und 2 der 12 Abstiege
    paare = T.paarabstaende([hand_auf.touren[o] for o in optima], 5)
    assert paare.tolist() == [[0, 3], [3, 0]]
    bild = L.gruppenbild(paare, haeufigkeit, 3, 0.10)
    assert bild.grosse == 1 and bild.groesste == 1.0 and bild.marken == (0, 0)
    with pytest.raises(ValueError):                                       # Schwelle 2 gruppiert nichts und wird abgewiesen
        L.gruppenbild(paare, haeufigkeit, 2, 0.10)
    assert L.einzelne_optima_ab(haeufigkeit, 0.10) == 2                   # 10/12 und 2/12 liegen beide über 10 %
    assert L.einzelne_optima_ab(haeufigkeit, 0.20) == 1                   # 2/12 = 16,7 % liegt unter 20 %


def test_stoerung_exakt_uebergangswahrscheinlichkeiten(hand_auf):
    g = hand_auf.global_index
    anderes = [o for o in hand_auf.optima if o != g][0]
    q = {k: L.stoerung_exakt(hand_auf, anderes, k).get(g, Fr(0)) for k in (1, 2, 3)}
    zurueck = {k: L.stoerung_exakt(hand_auf, g, k).get(anderes, Fr(0)) for k in (1, 2, 3)}
    assert q == {1: Fr(4, 5), 2: Fr(4, 5), 3: Fr(104, 125)}
    assert zurueck == {1: Fr(0), 2: Fr(4, 25), 3: Fr(4, 25)}
    for k in (1, 2, 3):
        assert sum(L.stoerung_exakt(hand_auf, anderes, k).values()) == 1
    # Annahme „nicht schlechter“: nach j Störungen (k = 1) im kürzesten Optimum mit 1 - (1/5)^j
    assert [1 - (1 - q[1]) ** j for j in (1, 2, 3)] == [Fr(4, 5), Fr(24, 25), Fr(124, 125)]


def test_kosten_in_auswertungen(hand_auf, hand_explizit):
    # Zählweise voll: 1 für die Starttour und (Schritte + 1) · 5 für die Nachbarn; von Hand je Starttour (Schritte 2, 1, 1, 2, 2, 1, 1, 2, 0, 1, 0, 1)
    erwartet = [16, 11, 11, 16, 16, 11, 11, 16, 6, 11, 6, 11]
    assert hand_auf.auswertungen.tolist() == erwartet
    assert [1 + (hand_explizit.abstieg(i)[1] + 1) * 5 for i in range(12)] == erwartet
    assert sum(erwartet) == 130 + 12 == 142 and Fr(sum(erwartet), 12) == Fr(71, 6)
