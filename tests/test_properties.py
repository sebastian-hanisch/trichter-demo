"""Eigenschaften über viele Zufallsinstanzen: Invarianzen von Länge, Kantenabstand und FDC, Monotonie, Mindestabstand der Endpunkte."""

import numpy as np
import pytest

import trc_landscape as L
import trc_scenario as SC
import trc_search as S
import trc_tour as T
from trc_rng import SplitMix64

FAELLE = [(familie, n, nummer) for nummer in range(12) for familie, n in (("gleich", 11), ("cluster", 14))]   # 24 Instanzen


@pytest.mark.parametrize("seed", range(30))
def test_umnummerieren_drehen_und_spiegeln_aendern_weder_laenge_noch_kantenabstand(seed):
    rng = SplitMix64(seed)
    n = 6 + rng.below(20)
    inst = SC.erzeuge("gleich", n, seed)
    a, b = list(range(n)), list(range(n))
    rng.shuffle(a)
    rng.shuffle(b)
    k = rng.below(n)
    gedreht = a[k:] + a[:k]
    assert S.laenge(gedreht, inst.d) == S.laenge(a, inst.d) == S.laenge(a[::-1], inst.d)       # bitgleich: kanonische Summationsreihenfolge
    assert T.kantenabstand(gedreht, b) == T.kantenabstand(a, b) == T.kantenabstand(a[::-1], b) == T.kantenabstand(b, a)
    # Umnummerieren der Orte mit einer Permutation p: Entfernungen und Touren gemeinsam umbenannt
    p = list(range(n))
    rng.shuffle(p)
    d2 = np.zeros_like(inst.d)
    for i in range(n):
        for j in range(n):
            d2[p[i], p[j]] = inst.d[i, j]
    assert S.laenge([p[x] for x in a], d2) == pytest.approx(S.laenge(a, inst.d), rel=1e-12)
    assert T.kantenabstand([p[x] for x in a], [p[x] for x in b]) == T.kantenabstand(a, b)


@pytest.mark.parametrize("seed", range(30))
def test_kantenabstand_ist_null_genau_bei_gleicher_tour_und_hoechstens_n(seed):
    rng = SplitMix64(500 + seed)
    n = 5 + rng.below(30)
    a, b = list(range(n)), list(range(n))
    rng.shuffle(a)
    rng.shuffle(b)
    abstand = T.kantenabstand(a, b)
    assert 0 <= abstand <= n and abstand != 1
    assert (abstand == 0) == (T.kanonisch(a) == T.kanonisch(b))
    assert T.kantenabstand(a, a) == 0


@pytest.mark.parametrize("seed", range(20))
def test_fdc_aendert_sich_nicht_beim_skalieren_und_verschieben_der_laengen(seed):
    rng = SplitMix64(900 + seed)
    m = 6 + rng.below(20)
    abst = [1 + rng.below(15) for _ in range(m)] + [1, 2]
    lang = [50.0 + 3.0 * a + 10.0 * rng.normal() for a in abst]
    r = L.fdc(lang, abst)
    assert L.fdc([7.5 * x for x in lang], abst) == pytest.approx(r, abs=1e-12)
    assert L.fdc([x + 1234.5 for x in lang], abst) == pytest.approx(r, abs=1e-10)
    assert L.fdc([-x for x in lang], abst) == pytest.approx(-r, abs=1e-12)
    assert -1.0 <= r <= 1.0


@pytest.mark.parametrize("familie,n,nummer", FAELLE)
def test_endpunkte_sind_optima_die_referenz_ist_nie_laenger_und_kein_paar_liegt_unter_abstand_3(familie, n, nummer):
    inst = SC.erzeuge(familie, n, nummer)
    probe = L.abstiege(inst.d, inst.kennung, 40)
    ils = L.ils_laeufe(inst.d, inst.kennung, "db_lokal", 5, 2 * n, 6)
    exakt, _ = S.held_karp(inst.d)
    for p in (probe, ils):
        assert all(S.ist_lokales_optimum(t, inst.d) for t in p.touren)
        assert min(p.laengen) >= exakt * (1 - 1e-12)               # die bewiesen kürzeste Tour ist nie länger als eine beobachtete
    assert min(ils.laengen) <= max(probe.laengen)
    paare = T.paarabstaende(probe.touren, n)
    kleinster, zahl, bis_2 = L.kleinster_paarabstand(paare)
    assert zahl == probe.verschieden * (probe.verschieden - 1) // 2
    if zahl:
        assert kleinster >= 3 and bis_2 == 0                         # zwei verschiedene 2-opt-Optima verschiedener Länge sind nie Nachbarn
    assert (paare == paare.T).all() and (np.diag(paare) == 0).all()


@pytest.mark.parametrize("n", [6, 7, 8])
def test_fdc_ueber_alle_touren_ist_definiert_und_optima_haben_mindestabstand_3(n):
    for nummer in range(6):
        for familie in ("gleich", "cluster", "gitter", "netz"):
            auf = L.aufzaehlung(SC.erzeuge(familie, n, nummer).d)
            assert auf.fdc_alle is not None and -1.0 <= auf.fdc_alle <= 1.0
            assert auf.lokal[auf.global_index] and auf.ziel[auf.global_index] == auf.global_index
            assert (auf.lokal[auf.ziel]).all() and (auf.schritte[auf.lokal] == 0).all() and (auf.schritte[~auf.lokal] >= 1).all()
            assert (auf.laengen[auf.ziel] <= auf.laengen).all()      # der Abstieg wird nie länger
            optima = [auf.touren[o] for o in auf.optima]
            if len(optima) > 1 and auf.eindeutig:
                assert L.kleinster_paarabstand(T.paarabstaende(optima, n))[0] >= 3


def test_groessere_schwelle_verschmilzt_gruppen_nur():
    """Mit wachsender Schwelle wird die Zahl der Gruppen nie größer und der Anteil der größten nie kleiner."""
    for nummer in range(8):
        inst = SC.erzeuge("gleich", 20, nummer)
        probe = L.abstiege(inst.d, inst.kennung, 60)
        paare = T.paarabstaende(probe.touren, 20)
        bilder = [L.gruppenbild(paare, probe.haeufigkeit, s, 0.10) for s in range(3, 21)]
        zahlen = [len(set(b.marken)) for b in bilder]
        assert all(b <= a for a, b in zip(zahlen, zahlen[1:]))
        assert all(b.groesste >= a.groesste - 1e-12 for a, b in zip(bilder, bilder[1:]))
        assert zahlen[-1] == 1 and bilder[-1].grosse == 1 and bilder[-1].groesste == 1.0     # Schwelle n: alles in einer Gruppe
