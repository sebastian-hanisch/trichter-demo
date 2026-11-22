"""Einheiten der Suche an Mini-Instanzen: Züge, Abstieg, Zähltest, Störoperatoren, iterierte Lokalsuche, Stichproben."""

import numpy as np
import pytest

import trc_basis as B
import trc_landscape as L
import trc_scenario as SC
import trc_search as S
import trc_tour as T
from trc_rng import SplitMix64


def test_zugliste_hat_die_feste_reihenfolge():
    assert T.zuege(5) == ((0, 2), (0, 3), (1, 3), (1, 4), (2, 4))      # i aufsteigend, dann j; ohne (0, 4) und ohne Nachbarpositionen
    for n in range(4, 30):
        assert len(T.zuege(n)) == n * (n - 3) // 2


def test_kanonische_form_ist_eindeutig_fuer_drehung_und_spiegelung():
    assert T.kanonisch([2, 4, 0, 3, 1]) == (0, 3, 1, 2, 4)
    assert T.kanonisch([4, 2, 1, 3, 0]) == (0, 3, 1, 2, 4)             # dieselbe Tour, rückwärts gelesen
    assert T.kanonisch([0, 4, 2, 1, 3]) == (0, 3, 1, 2, 4)


def test_zug_ersetzt_genau_zwei_kanten_und_die_aenderung_stimmt(hand):
    t = np.array([0, 1, 2, 3, 4])
    m = S.aenderungen(t, hand.d, S.kontext(5))
    for i, j in T.zuege(5):
        u = T.wende_zug_an(t, i, j)
        assert T.kantenabstand(t, u) == 2
        assert m[i, j] == S.laenge(u, hand.d) - S.laenge(t, hand.d)       # ganzzahlige Entfernungen: exakt
    # von Hand: Zug (0, 2) auf 0-1-2-3-4 ersetzt (0,1) und (2,3) durch (0,2) und (1,3): 11 + 1 - 12 - 9 = -9
    assert m[0, 2] == 11 + 1 - 12 - 9 == -9
    assert np.isinf(m[0, 4]) and np.isinf(m[1, 2]) and np.isinf(m[2, 1])


def test_zaehltest_auswertungen_stimmen_mit_der_handzaehlung(hand):
    """Von jeder der 12 Touren des Handbeispiels: Schritte des Abstiegs und Auswertungen 1 + (Schritte + 1)·5 (Starttour und Nachbarn), von Hand gezählt."""
    von_hand = [16, 11, 11, 16, 16, 11, 11, 16, 6, 11, 6, 11]
    ctx = S.kontext(5)
    gezaehlt = []
    for tour in T.alle_touren(5):
        t = np.array(tour, dtype=np.int64)
        gezaehlt.append(S.auswertungen_abstieg(S.abstieg(t, hand.d, ctx), 5))
        assert S.laenge(t, hand.d) in (29.0, 30.0)
    assert gezaehlt == von_hand and sum(gezaehlt) == 142
    assert S.auswertungen_abstieg(0, 5) == 1 + 5 and S.auswertungen_abstieg(2, 5) == 1 + 3 * 5      # Optimum: Starttour und ein Durchgang


def test_zaehlung_der_stichprobe_ist_die_summe_ueber_die_laeufe(hand):
    probe = L.abstiege(hand.d, hand.kennung, 40)
    assert probe.laeufe == 40 and (probe.auswertungen - 40) % 5 == 0       # je Lauf 1 für die Starttour, der Rest in ganzen Durchgängen
    assert 40 * 6 <= probe.auswertungen <= 40 * 16                      # jeder Abstieg kostet 6, 11 oder 16 Auswertungen
    assert set(probe.laengen) <= {29.0, 30.0}


def test_abstieg_ist_strikt_monoton_und_endet_im_lokalen_optimum():
    inst = SC.erzeuge("gleich", 12, 0)
    ctx = S.kontext(12)
    for r in range(10):
        t = S.zufallstour(SplitMix64(r), 12)
        laengen = [S.laenge(t, inst.d)]
        while True:
            m = S.aenderungen(t, inst.d, ctx)
            k = int(m.argmin())
            if not m.flat[k] < -S.EPS:
                break
            i, j = divmod(k, 12)
            t[i + 1:j + 1] = t[i + 1:j + 1][::-1].copy()
            laengen.append(S.laenge(t, inst.d))
        assert all(b < a for a, b in zip(laengen, laengen[1:]))
        assert S.ist_lokales_optimum(t, inst.d)


@pytest.mark.parametrize("n", [8, 11, 20, 61])
def test_db_global_ist_eine_echte_double_bridge_mit_vier_neuen_kanten(n):
    rng = SplitMix64(n)
    t = np.arange(n)
    abstaende = []
    for _ in range(200):
        u = S.db_global(t, rng)
        assert sorted(u.tolist()) == list(range(n))
        abstaende.append(T.kantenabstand(t, u))
    # vier Kanten neu; weniger nur, wenn zwei benachbarte Abschnitte je einen Ort haben (dann fällt eine neue Kante auf eine alte)
    assert set(abstaende) <= {2, 3, 4} and abstaende.count(4) > 100
    # von Hand an 8 Orten mit den Schnitten 2, 4, 6: A = 0 1, B = 2 3, C = 4 5, D = 6 7 -> A D C B = 0 1 6 7 4 5 2 3
    hand = np.concatenate([t[:2], t[6:8], t[4:6], t[2:4]]) if n == 8 else None
    if hand is not None:
        assert hand.tolist() == [0, 1, 6, 7, 4, 5, 2, 3] and T.kantenabstand(t, hand) == 4      # neu: 1-6, 7-4, 5-2, 3-0


@pytest.mark.parametrize("w", [3, 5, 8])
def test_db_lokal_ordnet_drei_kurze_abschnitte_um(w):
    n = 30
    rng = SplitMix64(w)
    t = np.arange(n)
    groesste, abstaende = 0, []
    for _ in range(400):
        u = S.db_lokal(t, rng, w)
        assert sorted(u.tolist()) == list(range(n)) and u[0] == 0
        geaendert = np.flatnonzero(u != t)
        assert len(geaendert) >= 2
        fenster = geaendert[-1] - geaendert[0] + 1
        assert fenster <= 3 * w                           # alles Geänderte liegt in einem Fenster von höchstens 3w Plätzen
        groesste = max(groesste, fenster)
        abstaende.append(T.kantenabstand(t, u))
    assert groesste > 2 * w                               # mehr als zwei Abschnitte breit: es sind wirklich drei
    assert set(abstaende) <= {2, 3, 4} and abstaende.count(4) > 200
    # von Hand: 0 | 1 2 | 3 | 4 5 | 6 ... wird zu 0 | 4 5 | 3 | 1 2 | 6 ...: neu sind 0-4, 5-3, 3-1, 2-6
    hand = np.concatenate([t[:1], t[4:6], t[3:4], t[1:3], t[6:]])
    assert T.kantenabstand(t, hand) == 4


def test_abschnittstausch_der_vormessung_hat_nur_drei_neue_kanten():
    """A B C D -> A C B D lässt den Übergang von D nach A stehen: höchstens drei neue Kanten, also keine Double-Bridge."""
    n = 30
    rng = SplitMix64(4)
    t = np.arange(n)
    for _ in range(300):
        assert T.kantenabstand(t, S.tausch_global(t, rng)) in (2, 3)
        u = S.tausch_lokal(t, rng, 5)
        geaendert = np.flatnonzero(u != t)
        assert T.kantenabstand(t, u) in (2, 3) and geaendert[-1] - geaendert[0] + 1 <= 10
    assert T.kantenabstand(t, np.concatenate([t[:2], t[4:6], t[2:4], t[6:]])) == 3        # von Hand: neu sind 1-4, 5-2, 3-6


def test_abschnittslaenge_wird_bei_kleinen_n_begrenzt():
    assert [S.abschnitt_wirksam(8, n) for n in (4, 11, 24, 25, 30)] == [1, 10 // 3, 23 // 3, 8, 8] == [1, 3, 7, 8, 8]
    assert [S.abschnitt_wirksam(8, n, 2) for n in (4, 11, 17, 18)] == [1, 5, 8, 8]
    rng = SplitMix64(1)
    for _ in range(100):
        assert sorted(S.db_lokal(np.arange(4), rng, 8).tolist()) == [0, 1, 2, 3]
        assert sorted(S.tausch_lokal(np.arange(4), rng, 8).tolist()) == [0, 1, 2, 3]
        assert sorted(S.db_global(np.arange(4), rng).tolist()) == [0, 1, 2, 3]


def test_kick_2opt_macht_drei_zuege():
    n = 20
    rng = SplitMix64(5)
    t = np.arange(n)
    for _ in range(100):
        u = S.kick_2opt(t, rng, S.kontext(n))
        assert sorted(u.tolist()) == list(range(n)) and T.kantenabstand(t, u) <= 6
    with pytest.raises(ValueError):
        S.stoere(t, rng, "unbekannt", 5, S.kontext(n))


@pytest.mark.parametrize("operator", S.OPERATOREN_ALLE)
def test_ils_endet_im_lokalen_optimum_und_ist_nie_laenger_als_der_erste_abstieg(operator):
    inst = SC.erzeuge("cluster", 14, 1)
    ctx = S.kontext(14)
    for r in range(6):
        start = S.zufallstour(SplitMix64(r), 14)
        erster = start.copy()
        schritte = S.abstieg(erster, inst.d, ctx)
        tour, lang, kosten = S.ils(inst.d, start, SplitMix64(100 + r), operator, 5, 28)
        assert lang <= S.laenge(erster, inst.d) + 1e-9
        assert lang == S.laenge(tour, inst.d) and S.ist_lokales_optimum(tour, inst.d)
        assert (kosten - 29) % T.zahl_nachbarn(14) == 0                                      # 29 Starttouren: die Zufallstour und 28 gestörte Touren
        assert kosten >= S.auswertungen_abstieg(schritte, 14) + 28 * (1 + T.zahl_nachbarn(14))    # jede Störung kostet die Starttour und mindestens einen Durchgang
    assert (start == S.zufallstour(SplitMix64(5), 14)).all()                                 # der Start bleibt unverändert


def test_ils_ohne_stoerungen_ist_der_abstieg():
    inst = SC.erzeuge("gleich", 12, 2)
    start = S.zufallstour(SplitMix64(3), 12)
    t = start.copy()
    schritte = S.abstieg(t, inst.d, S.kontext(12))
    assert S.ils(inst.d, start, SplitMix64(9), "db_global", 5, 0) == (T.kanonisch(t), S.laenge(t, inst.d), S.auswertungen_abstieg(schritte, 12))


def test_ils_laeufe_starten_fuer_alle_operatoren_gleich_und_sind_wiederholbar():
    inst = SC.erzeuge("gleich", 12, 0)
    ohne = {op: L.ils_laeufe(inst.d, inst.kennung, op, 5, 0, 8) for op in S.OPERATOREN}
    assert ohne["db_global"] == ohne["db_lokal"] == ohne["kick_2opt"]             # ohne Störung: derselbe Start, derselbe Abstieg
    a = L.ils_laeufe(inst.d, inst.kennung, "db_lokal", 5, 24, 8)
    assert a == L.ils_laeufe(inst.d, inst.kennung, "db_lokal", 5, 24, 8)
    assert a.laeufe == 8 and min(a.laengen) <= min(ohne["db_lokal"].laengen) + 1e-9


def test_stichprobe_zaehlt_laeufe_und_verschiedene_endpunkte():
    inst = SC.erzeuge("gleich", 12, 0)
    probe = L.abstiege(inst.d, inst.kennung, 30)
    assert probe.laeufe == 30 and probe.verschieden == len(set(probe.touren)) == len(probe.touren)
    assert all(T.kanonisch(t) == t and S.ist_lokales_optimum(t, inst.d) for t in probe.touren)
    lang, tour = probe.beste()
    assert lang == min(probe.laengen) == pytest.approx(B.tourlaenge(inst.d.tolist(), list(tour)))
    kz = L.kennzahlen(probe, tour, lang)
    assert kz.treffer == probe.haeufigkeit[probe.touren.index(tour)] / 30
    assert kz.luecke >= 0 and 0 < kz.gemeinsame_kanten <= 1
    assert kz.auswertungen_je_lauf == probe.auswertungen / 30
