"""Randfälle: kleinste Instanzen, lauter gleiche Entfernungen, zu wenige Endpunkte, doppelte Orte, Schwellen am Rand."""

import numpy as np
import pytest

import trc_landscape as L
import trc_scenario as SC
import trc_search as S
import trc_tour as T


def test_vier_orte_drei_touren_zwei_nachbarn():
    assert T.zahl_touren(4) == 3 and T.zahl_nachbarn(4) == 2 and T.zuege(4) == ((0, 2), (1, 3))
    d = np.array([[0, 1, 5, 2], [1, 0, 2, 5], [5, 2, 0, 1], [2, 5, 1, 0]], dtype=float)
    auf = L.aufzaehlung(d)
    # von Hand: 0-1-2-3 hat 1+2+1+2 = 6, 0-1-3-2 hat 1+5+1+5 = 12, 0-2-1-3 hat 5+2+5+2 = 14
    assert sorted(auf.laengen.tolist()) == [6.0, 12.0, 14.0]
    assert auf.optima == [int(auf.laengen.argmin())] and auf.erfolg == 1
    assert S.held_karp(d)[0] == 6.0
    with pytest.raises(ValueError):
        T.zahl_nachbarn(3)
    with pytest.raises(ValueError):
        T.alle_touren(11)
    with pytest.raises(ValueError):
        S.held_karp(np.zeros((17, 17)))


def test_fuenf_orte_handbeispiel_als_kleinster_voller_fall(hand_auf):
    assert len(hand_auf.touren) == 12 and len(hand_auf.optima) == 2 and hand_auf.eindeutig


def test_lauter_gleiche_entfernungen_kein_abstieg_fdc_nicht_definiert():
    n = 6
    d = np.ones((n, n)) - np.eye(n)
    auf = L.aufzaehlung(d)
    assert auf.lokal.all() and (auf.schritte == 0).all() and not auf.eindeutig      # jede Tour ist ein (schwaches) lokales Optimum
    assert auf.fdc_alle is None                                                      # keine Streuung der Längen: nicht definiert, nicht 0
    t = np.arange(n)
    assert S.abstieg(t, d, S.kontext(n)) == 0 and t.tolist() == list(range(n))
    probe = L.abstiege(d, 1, 12)
    lang, tour = probe.beste()
    assert L.kennzahlen(probe, tour, lang).fdc is None


def test_weniger_als_vier_endpunkte_neben_der_referenz_fdc_nicht_definiert():
    assert L.fdc([10.0, 11.0, 12.0, 13.0], [0, 3, 4, 5]) is None                    # nur drei Punkte neben der Referenz
    assert L.fdc([10.0, 11.0, 12.0, 13.0, 14.0], [0, 3, 4, 5, 6]) == pytest.approx(1.0)
    assert L.fdc([11.0, 12.0, 13.0, 14.0], [3, 3, 3, 3]) is None                    # Abstände ohne Streuung
    assert L.fdc([11.0, 11.0, 11.0, 11.0], [3, 4, 5, 6]) is None                    # Längen ohne Streuung
    assert L.pearson([1.0], [2.0]) is None and L.pearson([1.0, 2.0], [1.0]) is None


def test_doppelte_orte_gleich_lange_nachbarn_werden_gemeldet_nicht_gruppiert():
    """Zwei Orte an derselben Stelle: Touren, die nur die beiden vertauschen, sind gleich lang und 2-opt-Nachbarn (Kantenabstand 2).
    Die Aufzählung meldet das über `eindeutig`; die Schwelle 2 bleibt abgewiesen."""
    punkte = [(0, 0), (10, 0), (10, 0), (10, 10), (0, 10), (5, 15)]
    d = np.array([[float(np.hypot(a[0] - b[0], a[1] - b[1])) for b in punkte] for a in punkte])
    auf = L.aufzaehlung(d)
    assert not auf.eindeutig
    optima = [auf.touren[o] for o in auf.optima]
    kleinster, zahl, bis_2 = L.kleinster_paarabstand(T.paarabstaende(optima, 6))
    assert len(optima) >= 2 and kleinster == 2 and bis_2 >= 1                         # hier gibt es Optima im Abstand 2
    with pytest.raises(ValueError):
        L.komponenten(T.paarabstaende(optima, 6), 2)


def test_schwelle_am_rand():
    paare = np.array([[0, 3, 7], [3, 0, 5], [7, 5, 0]])
    with pytest.raises(ValueError):
        L.komponenten(paare, 2)
    assert L.komponenten(paare, 3) == [0, 0, 1]                                        # genau an der Grenze: Abstand 3 zählt (inklusive)
    assert L.komponenten(paare, 4) == [0, 0, 1]
    assert L.komponenten(paare, 5) == [0, 0, 0]                                        # über die Kette 0-1-2 verbunden, obwohl 0 und 2 Abstand 7 haben
    assert L.komponenten(paare, 99) == [0, 0, 0]                                       # Schwelle größer als n: alles in einer Gruppe
    assert L.komponenten(np.zeros((1, 1), dtype=int), 3) == [0]
    assert L.komponenten(np.zeros((0, 0), dtype=int), 3) == []


def test_mindestanteil_gilt_inklusive():
    paare = np.array([[0, 9], [9, 0]])
    assert L.gruppenbild(paare, [9, 1], 3, 0.10).grosse == 2                           # genau 10 % zählt als groß
    assert L.gruppenbild(paare, [19, 1], 3, 0.10).grosse == 1                          # 5 % nicht
    assert L.gruppenbild(paare, [19, 1], 3, 0.05).grosse == 2
    assert L.einzelne_optima_ab([9, 1], 0.10) == 2 and L.einzelne_optima_ab([19, 1], 0.10) == 1


def test_ein_einziger_endpunkt():
    inst = SC.erzeuge("gleich", 4, 0)
    probe = L.abstiege(inst.d, inst.kennung, 10)
    assert probe.verschieden == 1                                                      # bei 4 Orten in allgemeiner Lage: ein Optimum
    lang, tour = probe.beste()
    kz = L.kennzahlen(probe, tour, lang)
    assert kz.treffer == 1.0 and kz.fdc is None and kz.luecke == 0.0 and kz.gemeinsame_kanten == 1.0
    assert L.kleinster_paarabstand(T.paarabstaende(probe.touren, 4)) == (None, 0, 0)
    assert L.mds_lage(T.paarabstaende(probe.touren, 4)).shape == (1, 2)


def test_median_und_bereich_am_rand():
    assert L.median([3]) == 3.0 and L.median([1, 2]) == 1.5 and L.median([5, 1, 3]) == 3.0
    with pytest.raises(ValueError):
        L.median([])
    assert L.median_bereich([1, 2, 3]) is None


def test_instanzen_am_rand():
    with pytest.raises(ValueError):
        SC.erzeuge("gleich", 3, 0)
    with pytest.raises(ValueError):
        SC.erzeuge("unbekannt", 10, 0)
    with pytest.raises(ValueError):
        SC.erzeuge("hc", 62, 0)
    voll = SC.erzeuge("hc", 61, 0)
    assert voll.punkte[0] == (50.0, 50.0) and voll.kennung == 100000 and len(voll.punkte) == 61
    assert SC.erzeuge("hc", 61, 5).kennung == 100000 and SC.erzeuge("hc", 61, 4).kennung == 100004    # Nummer modulo 5
    assert SC.erzeuge("hc", 20, 0).punkte == voll.punkte[:20]
