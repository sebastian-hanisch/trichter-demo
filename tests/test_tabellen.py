"""Zusammenfassungen über Instanzen (`trc_tabellen`) an handgesetzten Datensätzen und Abbildungen (Achsen gesperrt)."""

import numpy as np
import pytest

import trc_evaluation as EV
import trc_landscape as L
import trc_messung as M
import trc_scenario as SC
import trc_tabellen as TB
import trc_visualization as V


def _eintrag(idx, fdc, verschieden, gross3, anteil3, glob, lokal, glob_lang, fdc_g=None, fdc_l=None):
    gruppen = {str(s): [1, 1.0] for s in M.SCHWELLEN}
    gruppen["3"] = [gross3, anteil3]
    def ils(v, kosten, f=None):
        return {"verschieden": v, "treffer": 1.0 / v, "fdc": f, "luecke": 0.1, "gem_kanten": 0.9, "auswertungen": kosten}
    return {"idx": idx, "ref_laenge": 100.0,
            "abstiege": {"verschieden": verschieden, "treffer": 0.1, "fdc": fdc, "luecke": 3.0, "gem_kanten": 0.8, "auswertungen": 1000.0,
                         "einzel10": 1, "min_abstand": 3 + idx, "paare": verschieden * (verschieden - 1) // 2, "paare_bis_2": 0, "gruppen": gruppen},
            "ils": {"db_global/5/2n": ils(glob, 100.0, fdc_g), "db_lokal/5/2n": ils(lokal, 90.0, fdc_l), "kick_2opt/5/2n": ils(glob, 100.0),
                    "db_global/5/10n": ils(glob_lang, 450.0), "db_lokal/5/10n": ils(lokal, 400.0)}}


LISTE = [
    _eintrag(0, 0.5, 40, 2, 0.4, 2, 6, 1, 0.2, 0.5),
    _eintrag(1, 0.7, 60, 1, 0.9, 4, 4, 2, None, 0.1),
    _eintrag(2, None, 3, 0, 0.05, 5, 4, 5, 0.6, 0.3),
    _eintrag(3, -0.1, 80, 3, 0.3, 3, 9, 2),
]


def test_tal_zeile_zaehlt_definierte_und_positive():
    z = TB.tal_zeile(LISTE)
    assert (z["instanzen"], z["definiert"], z["positiv"]) == (4, 3, 2)
    assert z["fdc"] == {"median": 0.5, "min": -0.1, "max": 0.7, "zahl": 3}
    assert z["verschieden"] == {"median": (40 + 60) / 2, "min": 3, "max": 80, "zahl": 4}
    assert TB.tal_zeile([LISTE[2]])["fdc"] is None


def test_gruppen_zeile_und_grenze():
    z = TB.gruppen_zeile(LISTE, 3)
    assert z["grosse"] == {"median": 1.5, "min": 0, "max": 3, "zahl": 4} and z["groesste"]["median"] == pytest.approx((0.3 + 0.4) / 2)
    assert TB.gruppen_zeile(LISTE, 4)["grosse"]["max"] == 1
    assert TB.eine_gruppe_ab([LISTE]) == 4                               # bei 3 Kanten nicht jede Instanz, ab 4 jede
    assert TB.eine_gruppe_ab([LISTE[1:2]]) == 3
    nie = [_eintrag(0, 0.5, 40, 2, 0.4, 2, 6, 1)]
    nie[0]["abstiege"]["gruppen"][str(M.SCHWELLEN[-1])] = [2, 0.5]
    assert TB.eine_gruppe_ab([nie]) is None
    assert TB.einzel_zeile(LISTE)["median"] == 1


def test_paare_summe():
    s = TB.paare_summe([LISTE[:2], LISTE[2:]])
    assert s == {"instanzen": 4, "paare": 40 * 39 // 2 + 60 * 59 // 2 + 3 + 80 * 79 // 2, "bis_2": 0, "min_abstand": 3}


def test_operator_zeile_gepaart():
    z = TB.operator_zeile(LISTE, 5)
    # Verhältnisse je Instanz: 6/2, 4/4, 4/5, 9/3 = 3, 1, 0,8, 3
    assert z["verhaeltnis"] == {"median": 2.0, "min": 0.8, "max": 3.0, "zahl": 4}
    assert (z["mehr"], z["gleich"], z["weniger"]) == (2, 1, 1)
    assert z["bereich"] is None                                          # vier Instanzen reichen nicht für 95 %
    assert (z["fdc_definiert"], z["fdc_hoeher"]) == (2, 1)               # definiert für beide in Instanz 0 und 2; höher nur in Instanz 0
    assert z["fdc_differenz"]["min"] == pytest.approx(0.3 - 0.6) and z["fdc_min"] == 0.1
    kick = TB.operator_zeile(LISTE, 5, gegen="kick_2opt")
    assert kick["verhaeltnis"]["median"] == 1.0 and kick["gleich"] == 4


def test_laenge_zeile():
    z = TB.laenge_zeile(LISTE, "db_global", 5)
    assert (z["weniger"], z["gleich"], z["mehr"]) == (3, 1, 0)           # 2→1, 4→2, 5→5, 3→2
    assert z["kostenfaktor"]["median"] == 4.5 and z["verschieden_kurz"]["median"] == 3.5 and z["verschieden_lang"]["median"] == 2.0


def test_aufzaehlung_zeile_filtert_nach_n_und_familie():
    daten = {"aufzaehlung": {"daten": [
        {"familie": "gleich", "n": 8, "idx": 0, "optima": 1, "erfolg": 1.0, "fdc_alle": 0.6, "eindeutig": True, "min_abstand_optima": None, "paare_optima": 0},
        {"familie": "gitter", "n": 8, "idx": 0, "optima": 3, "erfolg": 0.5, "fdc_alle": 0.4, "eindeutig": True, "min_abstand_optima": 4, "paare_optima": 3},
        {"familie": "gleich", "n": 9, "idx": 0, "optima": 2, "erfolg": 0.9, "fdc_alle": 0.7, "eindeutig": True, "min_abstand_optima": 3, "paare_optima": 1},
    ]}}
    alle = TB.aufzaehlung_zeile(daten)
    assert (alle["instanzen"], alle["genau_eins"], alle["optima"]["min"], alle["optima"]["max"]) == (3, 1, 1, 3)
    assert alle["optima_mittel"] == 2.0 and alle["erfolg_mittel"] == pytest.approx(0.8) and alle["min_abstand_optima"] == 3 and alle["paare_optima"] == 4
    assert TB.aufzaehlung_zeile(daten, n=8)["instanzen"] == 2 and TB.aufzaehlung_zeile(daten, familien=("gleich",))["optima"]["max"] == 2
    assert TB.zellname("cluster", 40) == "geclustert, n = 40"


def test_gruppen_stufen_aus_der_messdatei():
    daten = M.lade()
    drei, vier, weit, ab, instanzen, paare = EV.gruppen_stufen(daten)
    assert instanzen == 4 * M.INSTANZEN == 80
    # Gegenrechnung der Stufe „3 Kanten“ direkt aus den Datensätzen
    werte = [e["abstiege"]["gruppen"]["3"][0] for f, n in M.ZELLEN for e in TB.eintraege(daten, "zellen", f, n)]
    assert drei["grosse"] == (min(werte), max(werte))
    weite = [e["abstiege"]["gruppen"][str(n // 5)][0] for f, n in M.ZELLEN for e in TB.eintraege(daten, "zellen", f, n)]   # 0,2·n = 6 bzw. 8 Kanten
    assert weit["grosse"] == (min(weite), max(weite))
    assert paare["paare"] == sum(e["abstiege"]["paare"] for f, n in M.ZELLEN for e in TB.eintraege(daten, "zellen", f, n))
    assert ab is None or all(e["abstiege"]["gruppen"][str(s)][0] == 1 for f, n in M.ZELLEN for e in TB.eintraege(daten, "zellen", f, n) for s in M.SCHWELLEN if s >= ab)


def _achsen_gesperrt(fig):
    achsen = [fig.layout[k] for k in fig.layout if k.startswith(("xaxis", "yaxis"))]
    return achsen and all(a.fixedrange for a in achsen)


def test_abbildungen_haben_gesperrte_achsen_und_die_richtigen_punkte():
    a = EV.analyse(EV.Settings(n=12, abstiege=50))
    grosse = EV.grosse_marken(a.bild.marken, a.probe.haeufigkeit, 10)
    streu = V.build_streu(a.kz.abstaende, a.probe.laengen, a.probe.haeufigkeit, a.ref_laenge, a.bild.marken, grosse)
    assert _achsen_gesperrt(streu)
    assert sum(len(t.x) for t in streu.data) == a.probe.verschieden
    assert min(float(y) for t in streu.data for y in t.y) >= -1e-9        # nichts liegt unter der Referenz
    graph = V.build_graph(L.mds_lage(a.paare), a.paare, 3, a.bild.marken, a.probe.haeufigkeit, grosse)
    assert _achsen_gesperrt(graph) and len(graph.data[-1].x) == a.probe.verschieden
    kurve = V.build_kurve(a.kurve, 3, [(s, 1.0, 0, 2, 0.8) for s in M.SCHWELLEN])
    assert _achsen_gesperrt(kurve) and kurve.layout.yaxis2.range == (0, 1.05)
    assert _achsen_gesperrt(V.build_kurve(a.kurve, 3))
    assert _achsen_gesperrt(V.build_paare([2, 4, 5], [6, 4, 4], "db_lokal"))
    assert [t.line.color for t in V.build_paare([2, 4, 5], [6, 4, 4], "db_lokal").data] == [V.C.COLOR_MAIN, V.C.COLOR_OTHER, V.C.COLOR_REF]
    assert _achsen_gesperrt(V.build_operator_balken(["a", "b", "c"], [1, 2, 3]))
    inst, auf = EV.aufzaehlung_live(5, "gleich", 0)
    fig = V.build_aufzaehlung(auf.abstand_global, auf.laengen, auf.ziel, auf.optima, auf.global_index)
    assert _achsen_gesperrt(fig) and sum(len(t.x) for t in fig.data[:-1]) == 12 and len(fig.data[-1].x) == 2


def test_mds_lage_gibt_die_abstaende_einer_ebenen_figur_wieder():
    punkte = np.array([[0.0, 0.0], [3.0, 0.0], [0.0, 4.0], [3.0, 4.0]])
    paare = np.sqrt(((punkte[:, None, :] - punkte[None, :, :]) ** 2).sum(axis=2))
    lage = L.mds_lage(paare)
    neu = np.sqrt(((lage[:, None, :] - lage[None, :, :]) ** 2).sum(axis=2))
    assert neu == pytest.approx(paare, abs=1e-9)
    assert L.mds_lage(np.zeros((0, 0))).shape == (0, 2)


def test_analyse_der_seite_ist_stimmig():
    s = EV.Settings(n=12, abstiege=50, schwelle=4, anteil=10)
    a = EV.analyse(s)
    assert a.bewiesen and a.exakt_laenge <= a.gefunden_laenge * (1 + 1e-12)
    assert a.ref_laenge == pytest.approx(a.exakt_laenge, rel=1e-12)
    assert len(a.kurve) == EV.C.SCHWELLE_MAX - EV.C.SCHWELLE_MIN + 1 and a.kurve[1][1] == a.bild.grosse
    assert set(a.kz_ils) == {"db_global", "db_lokal", "kick_2opt"} and all(k.laeufe == EV.C.LIVE_ILS_LAEUFE for k in a.kz_ils.values())
    gross = EV.analyse(EV.Settings(n=16, abstiege=50))
    assert not gross.bewiesen and gross.exakt is None and gross.gefunden_ist_optimal is None and gross.referenz == gross.gefunden
    assert SC.erzeuge("gleich", 16, 0).name == gross.inst.name == "gleichverteilt, n = 16, Instanz 0"
