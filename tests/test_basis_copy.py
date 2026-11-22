"""Kopie-Test: `trc_basis.py` ist die unveränderte gemeinsame Basis der Reihe, `trc_rng.py` der gemeinsame Zufallsgenerator.

Geprüft wird gegen `tests/data/basis_eingefroren.json` (Prüfwerte der Referenzfassung: Koordinaten, Längen, NK-Werte, Zufalls-Seeds).
Weicht die Kopie ab, stimmen die Instanzen dieser Demo nicht mehr mit denen der anderen Demos der Reihe überein."""

import json
from pathlib import Path

import pytest

import trc_basis as B
from trc_rng import SplitMix64

DATEN = json.loads((Path(__file__).resolve().parent / "data" / "basis_eingefroren.json").read_text(encoding="utf-8"))


def test_splitmix64_bekannte_anfangswerte():
    # Referenzwerte des SplitMix64-Generators für den Startwert 0 (aus der veröffentlichten Referenzimplementierung)
    rng = SplitMix64(0)
    assert [rng.next_u64() for _ in range(3)] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


@pytest.mark.parametrize("eintrag", DATEN["rundtour"], ids=lambda e: f"{e['familie']}-{e['n']}-{e['idx']}")
def test_rundtour_instanzen_stimmen_mit_der_referenz(eintrag):
    seed = B.instanz_seed(eintrag["familie"], eintrag["n"], eintrag["idx"])
    assert seed == eintrag["seed"]
    punkte = B.rundtour_punkte(SplitMix64(seed), eintrag["familie"], eintrag["n"])
    assert len(punkte) == eintrag["n"] == len(set(punkte))
    assert [list(p) for p in punkte[:4]] == eintrag["erste_punkte"]
    assert sum(p[0] for p in punkte) == eintrag["summe_x"] and sum(p[1] for p in punkte) == eintrag["summe_y"]
    lang = B.tourlaenge(B.abstaende(punkte), list(range(eintrag["n"])))
    assert lang == pytest.approx(float(eintrag["laenge_identitaet"]), rel=1e-9)


@pytest.mark.parametrize("eintrag", DATEN["nk"], ids=lambda e: f"nk-{e['n']}-{e['k']}-{e['stufen']}")
def test_nk_werte_stimmen_mit_der_referenz(eintrag):
    n = eintrag["n"]
    tab = B.nk_tabellen(SplitMix64(eintrag["seed"]), n, eintrag["k"], eintrag["stufen"])
    zustaende = [[0] * n, [1] * n, [(i * 7 + 3) % 2 for i in range(n)], [1 if i % 3 == 0 else 0 for i in range(n)]]
    for x, erwartet in zip(zustaende, eintrag["werte"]):
        wert = B.nk_wert(tab, x)
        if eintrag["stufen"]:
            assert wert == int(erwartet)
        else:
            assert wert == pytest.approx(float(erwartet), rel=1e-9)


def test_lauf_seeds_und_familien():
    assert B.lauf_seed(0, 0, 0) == DATEN["seeds"]["lauf_seed_0_0_0"]
    assert B.lauf_seed(5, 2, 7) == DATEN["seeds"]["lauf_seed_5_2_7"]
    assert B.FAMILIEN == ("gleich", "cluster", "gitter", "netz")
    with pytest.raises(ValueError):
        B.rundtour_punkte(SplitMix64(1), "unbekannt", 5)
