"""Orakel-Tests: jede Kernroutine gegen einen anderen Rechenweg.

* lokale Optima, Einzugsgebiete und Abstiegsschritte der Matrizen-Aufzählung gegen die explizite Aufzählung über Kantenmengen (alle Touren, n = 6 bis 8),
* der Abstieg der Stichprobe (`trc_search.abstieg`) gegen den expliziten Abstieg und gegen die Zählformel,
* Held-Karp gegen die Aufzählung aller Touren (n <= 9) und gegen OR-Tools (CP-SAT mit `AddCircuit`, ganzzahlige Entfernungen),
* Fitness-Distanz-Korrelation gegen `numpy.corrcoef`,
* Kantenabstand gegen explizite Kantenmengen,
* Gruppen gegen `scipy.sparse.csgraph.connected_components` und gegen `networkx`,
* „Kantenabstand 2 heißt 2-opt-Nachbar“ per Aufzählung für n = 5 bis 9,
* Vertrauensbereich des Medians gegen die Binomialverteilung aus scipy.
"""

import itertools

import numpy as np
import pytest
from conftest import Explizit

import trc_basis as B
import trc_landscape as L
import trc_scenario as SC
import trc_search as S
import trc_tour as T
from trc_rng import SplitMix64


def _ganzzahlig(n, seed, hoch=97):
    """Zufällige symmetrische ganzzahlige Entfernungen (keine Euklid-Instanz): Gleichstände sind möglich, die Tests unten wählen Instanzen ohne."""
    rng = SplitMix64(seed)
    d = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            d[i][j] = d[j][i] = 1 + rng.below(hoch)
    return d


@pytest.mark.parametrize("familie,n,nummer", [("gleich", 6, 0), ("gleich", 7, 1), ("cluster", 7, 0), ("gleich", 8, 0), ("cluster", 8, 3), ("gitter", 8, 1), ("netz", 8, 2)])
def test_aufzaehlung_gegen_explizite_kantenmengen(familie, n, nummer):
    inst = SC.erzeuge(familie, n, nummer)
    auf = L.aufzaehlung(inst.d)
    ex = Explizit(inst.d.tolist())
    assert [tuple(int(x) for x in t) for t in auf.touren] == ex.touren
    assert auf.laengen == pytest.approx(ex.laenge, rel=1e-12)
    assert auf.optima == [i for i in range(len(ex.touren)) if ex.ist_optimum(i)]
    g = int(np.argmin(ex.laenge))
    assert auf.global_index == g
    assert auf.abstand_global.tolist() == [ex.abstand(g, i) for i in range(len(ex.touren))]
    stichprobe = range(0, len(ex.touren), max(1, len(ex.touren) // 150))     # jede Tour bei n <= 7, rund 150 bei n = 8
    for i in stichprobe:
        ziel, schritte = ex.abstieg(i)
        assert (int(auf.ziel[i]), int(auf.schritte[i])) == (ziel, schritte)


def test_lokale_optima_vektoriell_gleich_explizit_auf_allen_touren_n9():
    inst = SC.erzeuge("gleich", 9, 0)
    auf = L.aufzaehlung(inst.d)
    d = inst.d
    n = 9
    optima = []
    for i, t in enumerate(auf.touren.tolist()):
        lang = sum(d[t[k], t[(k + 1) % n]] for k in range(n))
        if all(sum(d[u[k], u[(k + 1) % n]] for k in range(n)) >= lang - 1e-9 for u in (T.wende_zug_an(t, a, b) for a, b in T.zuege(n))):
            optima.append(i)
    assert auf.optima == optima


@pytest.mark.parametrize("seed", range(12))
def test_abstieg_der_stichprobe_gegen_expliziten_abstieg_und_zaehlformel(seed):
    """Derselbe Start: der Matrizen-Abstieg endet in derselben Tour nach derselben Zahl von Schritten wie der explizite Abstieg."""
    n = 7
    inst = SC.erzeuge("gleich" if seed % 2 else "cluster", n, seed)
    ex = Explizit(inst.d.tolist())
    assert len(set(ex.laenge)) == len(ex.laenge)       # ohne gleich lange Touren ist der steilste Abstieg eindeutig
    ctx = S.kontext(n)
    for r in range(25):
        t = S.zufallstour(SplitMix64(1000 * seed + r), n)
        start = ex.index[ex._kanten(T.kanonisch(t))]
        schritte = S.abstieg(t, inst.d, ctx)
        ziel, erwartet = ex.abstieg(start)
        assert T.kanonisch(t) == ex.touren[ziel] and schritte == erwartet
        assert S.auswertungen_abstieg(schritte, n) == 1 + (erwartet + 1) * (n * (n - 3) // 2)
        assert S.ist_lokales_optimum(t, inst.d)


@pytest.mark.parametrize("n", [4, 5, 6, 7, 8, 9])
def test_held_karp_gegen_aufzaehlung(n):
    for nummer in range(4):
        for familie in ("gleich", "cluster"):
            inst = SC.erzeuge(familie, n, nummer)
            lang, tour = S.held_karp(inst.d)
            beste = min(B.tourlaenge(inst.d.tolist(), [0] + list(p)) for p in itertools.permutations(range(1, n)))
            assert lang == pytest.approx(beste, rel=1e-9)
            assert sorted(tour) == list(range(n)) and B.tourlaenge(inst.d.tolist(), list(tour)) == pytest.approx(beste, rel=1e-9)


def test_held_karp_am_handbeispiel(hand):
    lang, tour = S.held_karp(hand.d)
    assert lang == 29 and sorted(tour) == [0, 1, 2, 3, 4]


@pytest.mark.parametrize("n,seed", [(8, 1), (11, 2), (13, 3)])
def test_held_karp_gegen_ortools(n, seed):
    cp_model = pytest.importorskip("ortools.sat.python.cp_model")
    d = _ganzzahlig(n, seed)
    modell = cp_model.CpModel()
    boegen, x = [], {}
    for i in range(n):
        for j in range(n):
            if i != j:
                x[i, j] = modell.NewBoolVar(f"x{i}_{j}")
                boegen.append((i, j, x[i, j]))
    modell.AddCircuit(boegen)
    modell.Minimize(sum(d[i][j] * v for (i, j), v in x.items()))
    loeser = cp_model.CpSolver()
    loeser.parameters.max_time_in_seconds = 30.0
    loeser.parameters.num_search_workers = 1
    assert loeser.Solve(modell) == cp_model.OPTIMAL
    lang, tour = S.held_karp(np.array(d, dtype=float))
    assert lang == loeser.ObjectiveValue()
    assert B.tourlaenge(d, list(tour)) == lang


def test_fdc_gegen_numpy_corrcoef():
    rng = SplitMix64(7)
    for _ in range(40):
        m = 4 + rng.below(30)
        abst = [1 + rng.below(20) for _ in range(m)]
        lang = [100.0 + 5.0 * a + 30.0 * rng.normal() for a in abst]
        if len(set(abst)) < 2:
            continue
        assert L.fdc(lang, abst) == pytest.approx(np.corrcoef(abst, lang)[0, 1], abs=1e-12)
        # die Referenz (Abstand 0) zählt nicht mit
        assert L.fdc([1.0] + lang, [0] + abst) == pytest.approx(np.corrcoef(abst, lang)[0, 1], abs=1e-12)


def test_kantenabstand_gegen_explizite_kantenmenge():
    rng = SplitMix64(11)
    for _ in range(200):
        n = 5 + rng.below(40)
        a, b = list(range(n)), list(range(n))
        rng.shuffle(a)
        rng.shuffle(b)
        ka = {frozenset((a[i], a[(i + 1) % n])) for i in range(n)}
        kb = {frozenset((b[i], b[(i + 1) % n])) for i in range(n)}
        assert T.kantenabstand(a, b) == n - len(ka & kb)
        paare = T.paarabstaende([a, b, a[::-1]], n)
        assert paare[0, 1] == paare[1, 0] == n - len(ka & kb) and paare[0, 2] == 0
        assert T.abstaende_zu([a, b], b, n).tolist() == [n - len(ka & kb), 0]


def _zufalls_paare(rng, m, hoch):
    p = np.zeros((m, m), dtype=np.int64)
    for i in range(m):
        for j in range(i + 1, m):
            p[i, j] = p[j, i] = 3 + rng.below(hoch)
    return p


def test_gruppen_gegen_scipy_und_networkx():
    csgraph = pytest.importorskip("scipy.sparse.csgraph")
    nx = pytest.importorskip("networkx")
    rng = SplitMix64(23)
    for _ in range(60):
        m = 1 + rng.below(40)
        paare = _zufalls_paare(rng, m, 12)
        haeufigkeit = [1 + rng.below(9) for _ in range(m)]
        schwelle = 3 + rng.below(9)
        bild = L.gruppenbild(paare, haeufigkeit, schwelle, 0.10)
        nachbar = (paare <= schwelle) & ~np.eye(m, dtype=bool)
        zahl, marken = csgraph.connected_components(nachbar, directed=False)
        assert len(set(bild.marken)) == zahl
        assert {frozenset(np.flatnonzero(marken == k).tolist()) for k in range(zahl)} == {frozenset(i for i in range(m) if bild.marken[i] == g) for g in set(bild.marken)}
        graph = nx.from_numpy_array(nachbar.astype(int))
        teile = [sum(haeufigkeit[i] for i in c) for c in nx.connected_components(graph)]
        gesamt = sum(haeufigkeit)
        assert bild.grosse == sum(1 for s in teile if 10 * s >= gesamt)
        assert bild.groesste == pytest.approx(max(teile) / gesamt)
        assert sum(bild.anteile) == pytest.approx(1.0)


@pytest.mark.parametrize("n,zahl", [(5, 5), (6, 9), (7, 14), (8, 20), (9, 27)])
def test_touren_im_kantenabstand_2_sind_genau_die_2opt_nachbarn(n, zahl):
    basis = tuple(range(n))
    kb = {frozenset((basis[i], basis[(i + 1) % n])) for i in range(n)}
    nachbarn = {T.kanonisch(T.wende_zug_an(basis, i, j)) for i, j in T.zuege(n)}
    abstand_2, abstand_1 = set(), 0
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            t = (0,) + p
            gemeinsam = len(kb & {frozenset((t[i], t[(i + 1) % n])) for i in range(n)})
            abstand_1 += gemeinsam == n - 1
            if gemeinsam == n - 2:
                abstand_2.add(t)
    assert abstand_2 == nachbarn and len(abstand_2) == zahl == n * (n - 3) // 2 and abstand_1 == 0


def test_median_bereich_gegen_binomialverteilung():
    stats = pytest.importorskip("scipy.stats")
    for m in (5, 6, 10, 20, 30):
        werte = [((7 * i) % m) + 0.5 for i in range(m)]
        bereich = L.median_bereich(werte)
        s = sorted(werte)
        if m < 6:
            assert bereich is None        # mit 5 Werten erreicht auch [Minimum, Maximum] nur 1 - 2/32 = 93,75 %
            continue
        unten, oben, deckung = bereich
        k = s.index(unten) + 1
        assert oben == s[m - k]
        assert deckung == pytest.approx(1 - 2 * stats.binom.cdf(k - 1, m, 0.5)) and deckung >= 0.95
        assert 1 - 2 * stats.binom.cdf(k, m, 0.5) < 0.95      # das nächstengere Paar reicht nicht mehr
    assert L.median_bereich(list(range(1, 21)))[:2] == (6.0, 15.0)   # 20 Werte: x(6) bis x(15), Überdeckung 95,9 %
