"""App-Tests mit Streamlits AppTest: Aufbau der Seite, jedes Preset mit seinen erwarteten Verdikt-Zeilen, Permalink.

Die erwarteten Verdikte werden über dieselben reinen Funktionen wie in der App gerechnet (Verdrahtung) und zusätzlich an festen
Aussagen je Preset geprüft (kein Preset ohne Effekt meldet einen Effekt)."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import trc_constants as C
import trc_evaluation as EV

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = str(v)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _verdikte(at) -> list:
    return [e.value for art in ("success", "info", "warning") for e in getattr(at, art)]


def _preset(name) -> AppTest:
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_aufbau_der_seite():
    at = _app()
    assert at.title[0].value == "⛰️ Ein Tal oder mehrere Trichter?"
    experimente = [s.value for s in at.subheader if s.value.startswith("🔬")]
    assert len(experimente) == 4                                         # höchstens fünf Experimente je Seite
    assert any(s.value == "🚧 Wo die Annahmen enden" for s in at.subheader)
    titel = [e.label for e in at.expander]
    assert "📐 Mathematische Formulierung" in titel and any(t.startswith("So funktioniert") for t in titel)
    texte = " ".join(m.value for m in at.markdown)
    assert "Zählweise **voll**" in texte and "steilster Abstieg" in texte          # Voraussetzungen stehen in der Einleitung
    assert "nicht gesichert" in texte                                              # Merkmale und Verfahrenswahl
    assert "Kernfragen" in texte
    assert [m.label for m in at.metric][:5] == ["FDC", "Verschiedene Endpunkte", "Abstiege in der Referenz", "Große Gruppen bei 3 Kanten", "Auswertungen je Abstieg"]


def test_kein_umschalter_der_zaehlweise():
    at = _app()
    beschriftungen = [w.label for art in ("radio", "selectbox", "select_slider", "toggle", "checkbox") for w in getattr(at.sidebar, art)]
    assert not any("Zählweise" in b or "Warteschlange" in b or "Listen" in b for b in beschriftungen)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_preset_zeigt_die_verdikte_seiner_einstellung(name):
    at = _preset(name)
    s = EV.Settings(**C.PRESETS[name])
    a = EV.analyse(s)
    neben = sum(1 for x in a.kz.abstaende if x > 0)
    erwartet = [
        EV.verdict_tal(a.kz.fdc, neben, a.kz.verschieden, a.probe.laeufe, a.bewiesen),
        EV.verdict_gruppen(s.schwelle, s.anteil, a.bild.grosse, a.bild.groesste, a.einzel, a.kz.verschieden, EV.eine_gruppe_ab_live(a.kurve)),
        EV.verdict_operator(s.abschnitt, s.ils, C.LIVE_ILS_LAEUFE, a.kz_ils["db_global"].verschieden, a.kz_ils["db_lokal"].verschieden, a.kz_ils["kick_2opt"].verschieden),
    ]
    inst, auf = EV.aufzaehlung_live(s.enum, s.familie, s.seed)
    erwartet.append(EV.verdict_aufzaehlung(auf.n, len(auf.touren), len(auf.optima), auf.erfolg, auf.fdc_alle, inst.familie == "hand"))
    for art, text in erwartet:
        assert text in [e.value for e in getattr(at, art)], (name, art, text[:80])
    assert len(_verdikte(at)) == 4 + 6                                   # vier Verdikte zur Instanz, sechs zu den vorgerechneten Messreihen


def test_preset_von_hand_meldet_das_handbeispiel():
    texte = _verdikte(_preset("Von Hand (5 Orte)"))
    assert any("Handbeispiel, n = 5: 12 Touren, 2 lokale 2-opt-Optima" in t and "5/6" in t for t in texte)


def test_preset_aufgezaehlt_n9_meldet_keine_mehreren_trichter():
    at = _preset("Aufgezählt n = 9")
    zeile = next(t for t in _verdikte(at) if t.startswith("**n = 9: 20 160 Touren"))
    inst, auf = EV.aufzaehlung_live(9, "gleich", 0)
    if len(auf.optima) == 1:
        assert "keine Rede" in zeile and zeile in [e.value for e in at.success]
    else:
        assert "heißen noch nicht mehrere Trichter" in zeile


def test_preset_hill_climbing_nutzt_61_orte_und_die_beste_gefundene_tour():
    at = _preset("Hill-Climbing-Instanz (60 Stopps)")
    assert any("Instanz der hill-climbing-demo, n = 61" in c.value for c in at.caption)
    assert any("nicht bewiesen optimal" in t for t in _verdikte(at))


def test_preset_lange_ils_rechnet_mit_10n():
    texte = _verdikte(_preset("Lange ILS"))
    assert any("20 Läufe je Operator, 10·n Störungen" in t for t in texte)


def test_bis_15_orte_stehen_beide_referenzen_nebeneinander():
    at = _app(n=12)
    texte = " ".join(m.value for m in at.markdown)
    assert "Zwei Referenzen an dieser Instanz (n = 12" in texte and "Held-Karp (bewiesen kürzeste Tour)" in texte
    assert any("per Held-Karp bewiesen" in t for t in _verdikte(at))
    texte = " ".join(m.value for m in _app(n=16).markdown)
    assert "Zwei Referenzen" not in texte and "nicht bewiesen optimal" in texte


def test_permalink_wird_uebernommen_und_begrenzt():
    at = _app(n=999, familie="cluster", schwelle=1, abschnitt=8, ils=10, enum=7, abstiege=120, seed=3, anteil=20)
    zustand = at.session_state
    assert zustand["n_slider"] == C.N_MAX and zustand["familie_select"] == "cluster" and zustand["schwelle_slider"] == 3
    assert zustand["abschnitt_select"] == 8 and zustand["ils_radio"] == 10 and zustand["enum_slider"] == 7
    assert zustand["abstiege_slider"] == 100 and zustand["seed_input"] == 3 and zustand["anteil_slider"] == 20
    at = _app(familie="gibtesnicht", abschnitt=4)
    assert at.session_state["familie_select"] == C.DEFAULT_FAMILIE and at.session_state["abschnitt_select"] == C.DEFAULT_ABSCHNITT


def test_zufalls_button_aendert_nur_den_zufalls_seed():
    at = _app()
    knopf = next(b for b in at.sidebar.button if b.label.startswith("🎲"))
    knopf.click().run()
    assert not at.exception
    assert at.session_state["n_slider"] == C.DEFAULT_N and 0 <= at.session_state["seed_input"] <= C.SEED_MAX
    assert [w.label for w in at.sidebar.number_input] == ["Zufalls-Seed der Instanz"]
