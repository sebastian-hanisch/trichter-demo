"""Die vorgerechnete Messdatei `data/trc_messung.json`: Aufbau, Quelle und Stand je Feld, innere Stimmigkeit, Neurechnung einzelner Datensätze.

Neu gerechnet wird als Band (Zählungen ±25 %, FDC ±0,1), nicht bitgenau: die CI läuft unter Linux mit einer anderen Python-Version.
Die vollständige Neurechnung macht `tools/trc_make_messung.py --check`."""

import json
from pathlib import Path

import pytest

import trc_messung as M
import trc_scenario as SC
import trc_search as S
import trc_tabellen as TB

WURZEL = Path(__file__).resolve().parent.parent
DATEN = M.lade()


def _alle_stichproben():
    for feld in ("zellen", "gegenprobe", "leicht"):
        for zelle, liste in DATEN[feld]["daten"].items():
            for e in liste:
                yield feld, zelle, e
    for e in DATEN["hc"]["daten"]:
        yield "hc", "hc:61", e


def test_jedes_feld_nennt_quelle_stand_und_voraussetzung():
    for feld in ("aufzaehlung", "zellen", "gegenprobe", "leicht", "hc"):
        assert DATEN[feld]["quelle"].startswith("tools/trc_make_messung.py") and DATEN[feld]["stand"] == M.STAND and DATEN[feld]["voraussetzung"]
    assert "Zählweise voll" in DATEN["zellen"]["voraussetzung"] and "steilster Abstieg" in DATEN["zellen"]["voraussetzung"]


def test_umfang_der_messung():
    assert set(DATEN["zellen"]["daten"]) == {f"{f}:{n}" for f, n in M.ZELLEN} == set(DATEN["gegenprobe"]["daten"])
    assert set(DATEN["leicht"]["daten"]) == {f"{f}:{n}" for f, n in M.LEICHT}
    for liste in DATEN["zellen"]["daten"].values():
        assert [e["idx"] for e in liste] == list(range(M.INSTANZEN))
        for e in liste:
            assert set(e["ils"]) == {M.ils_schluessel(o, w, M.KURZ) for o, w in M.ILS_KURZ} | {M.ils_schluessel(o, w, M.LANG) for o, w in M.ILS_LANG}
            assert set(e["abstiege"]["gruppen"]) == {str(s) for s in M.SCHWELLEN}
    for liste in DATEN["gegenprobe"]["daten"].values():
        assert [e["idx"] for e in liste] == list(range(*M.GEGENPROBE))
    assert len(DATEN["hc"]["daten"]) == M.HC_INSTANZEN
    auf = DATEN["aufzaehlung"]["daten"]
    assert len(auf) == sum(len(M.AUFZ_FAMILIEN) * k for k in M.AUFZAEHLUNG.values()) == 4 * (20 + 20 + 10) == 200
    assert {(d["familie"], d["n"]) for d in auf} == {(f, n) for f in M.AUFZ_FAMILIEN for n in M.AUFZAEHLUNG}


def test_innere_stimmigkeit_jeder_stichprobe():
    for feld, zelle, e in _alle_stichproben():
        a = e["abstiege"]
        v = a["verschieden"]
        assert 1 <= v <= M.ABSTIEGE and a["paare"] == v * (v - 1) // 2, (feld, zelle, e["idx"])
        assert 0.0 <= a["treffer"] <= 1.0 and a["luecke"] >= -1e-9 and 0.0 < a["gem_kanten"] <= 1.0
        n = int(zelle.split(":")[1])
        assert a["auswertungen"] >= 1 + n * (n - 3) // 2                   # Starttour und mindestens ein Durchgang je Abstieg
        grosse = [a["gruppen"][str(s)][0] for s in M.SCHWELLEN]
        anteile = [a["gruppen"][str(s)][1] for s in M.SCHWELLEN]
        assert all(y >= x - 1e-12 for x, y in zip(anteile, anteile[1:]))   # der Anteil der größten Gruppe fällt mit der Schwelle nie
        assert all(0 <= g <= 10 for g in grosse) and all(0.0 < x <= 1.0 for x in anteile)
        assert 0 <= a["einzel10"] <= 10
        if a["einzel10"] >= 1:
            assert grosse[0] >= 1                                           # ein einzelner Endpunkt mit 10 % liegt in einer Gruppe mit mindestens 10 %
        assert e["ref_laenge"] > 0
        for k, i in e["ils"].items():
            assert 1 <= i["verschieden"] <= M.ILS_LAEUFE, k
            assert i["luecke"] >= -1e-9 and 0.0 <= i["treffer"] <= 1.0, k


def test_kein_paar_verschiedener_endpunkte_unter_kantenabstand_3():
    """Über ALLE Stichproben der Datei: zwei verschiedene Endpunkte liegen nie näher als 3 Kanten (Abstand 2 hieße 2-opt-Nachbar)."""
    paare = 0
    for feld, zelle, e in _alle_stichproben():
        a = e["abstiege"]
        if a["paare"]:
            assert a["min_abstand"] >= 3 and a["paare_bis_2"] == 0, (feld, zelle, e["idx"])
            paare += a["paare"]
    assert paare > 100000
    for d in DATEN["aufzaehlung"]["daten"]:
        assert d["eindeutig"]
        if d["optima"] > 1:
            assert d["min_abstand_optima"] >= 3 and d["paare_optima"] == d["optima"] * (d["optima"] - 1) // 2


def test_lange_ils_kostet_mehr_und_die_referenz_ist_nie_schlechter_als_ein_endpunkt():
    for zelle, liste in DATEN["zellen"]["daten"].items():
        for e in liste:
            for operator, w in M.ILS_LANG:
                assert e["ils"][M.ils_schluessel(operator, w, M.LANG)]["auswertungen"] > e["ils"][M.ils_schluessel(operator, w, M.KURZ)]["auswertungen"]
            assert all(i["luecke"] >= -1e-9 for i in e["ils"].values())


@pytest.mark.parametrize("familie,n", [("gleich", 30), ("cluster", 30)])
def test_neurechnung_einer_instanz_im_band(familie, n):
    # die erste Instanz der Zelle, deren Referenz schon die Abstiege finden (dann hängt die Referenz nicht an den übrigen Stichproben)
    alt = next(e for e in DATEN["zellen"]["daten"][f"{familie}:{n}"] if e["abstiege"]["treffer"] > 0)
    nummer = alt["idx"]
    neu = M.instanz_datensatz(familie, n, nummer, ils_kurz=(("db_global", 5), ("db_lokal", 5)), ils_lang=(), laeufe=M.ILS_LAEUFE)
    a, b = alt["abstiege"], neu["abstiege"]
    assert b["verschieden"] == pytest.approx(a["verschieden"], rel=0.25)
    assert b["fdc"] == pytest.approx(a["fdc"], abs=0.1)
    assert b["auswertungen"] == pytest.approx(a["auswertungen"], rel=0.05)
    assert b["gruppen"]["6"][1] == pytest.approx(a["gruppen"]["6"][1], abs=0.15)
    for operator in ("db_global", "db_lokal"):
        k = M.ils_schluessel(operator, 5, M.KURZ)
        assert neu["ils"][k]["verschieden"] == pytest.approx(alt["ils"][k]["verschieden"], rel=0.25, abs=2)
        assert neu["ils"][k]["auswertungen"] == pytest.approx(alt["ils"][k]["auswertungen"], rel=0.05)
    assert neu["ref_laenge"] == pytest.approx(alt["ref_laenge"], rel=0.02)   # ohne die übrigen Stichproben kann die Referenz etwas länger sein


@pytest.mark.parametrize("familie,nummer", [("gleich", 0), ("cluster", 5), ("gitter", 11), ("netz", 19)])
def test_neurechnung_der_aufzaehlung_n8(familie, nummer):
    alt = next(d for d in DATEN["aufzaehlung"]["daten"] if (d["familie"], d["n"], d["idx"]) == (familie, 8, nummer))
    neu = M.aufzaehlung_datensatz(familie, 8, nummer)
    assert neu["optima"] == alt["optima"] and neu["min_abstand_optima"] == alt["min_abstand_optima"]
    assert neu["erfolg"] == pytest.approx(alt["erfolg"], abs=1e-9) and neu["fdc_alle"] == pytest.approx(alt["fdc_alle"], abs=1e-9)


def test_teile_decken_die_datei_und_unbekannte_teile_werden_abgewiesen():
    namen = M.alle_teile()
    assert len(namen) == len(set(namen)) == 3 + 8 + 4 + 4 + 1
    with pytest.raises(ValueError):
        M.teil("gibtesnicht:1")
    assert M.ils_schluessel("db_lokal", 5, 2) == "db_lokal/5/2n"


def test_hc_instanzen_sind_eingefroren():
    hc = json.loads((WURZEL / "data" / "trc_hc_instanzen.json").read_text(encoding="utf-8"))
    assert hc["seeds"] == [100000, 100001, 100002, 100003, 100004] and hc["stand"] and "hill-climbing-demo" in hc["quelle"]
    for seed in hc["seeds"]:
        punkte = hc["instanzen"][str(seed)]
        assert len(punkte) == SC.HC_ORTE == 61 and punkte[0] == [50.0, 50.0]
        assert all(0.0 <= x <= 100.0 and 0.0 <= y <= 100.0 for x, y in punkte) and len({tuple(p) for p in punkte}) == 61


def test_operatoren_der_messung_sind_bekannt():
    assert {o for o, _ in M.ILS_KURZ + M.ILS_LANG} <= set(S.OPERATOREN_ALLE)
    assert TB.naechste_zelle("hc", 61) == ("gleich", 40) and TB.naechste_zelle("cluster", 20) == ("cluster", 30) and TB.naechste_zelle("gleich", 35) == ("gleich", 40)
