"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Permalink-Begrenzung."""

import trc_constants as C
import trc_evaluation as EV
import trc_presets as P
import trc_scenario as SC


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_slider_bounds():
    for name, preset in C.PRESETS.items():
        for key, state_key in P.PRESET_KEYS.items():
            spec = P.SETTING_SPECS[state_key]
            if spec.options is not None:
                assert preset[key] in spec.options, (name, key)
            else:
                assert spec.lo <= preset[key] <= spec.hi, (name, key)
        assert preset["abstiege"] % C.ABSTIEGE_SCHRITT == 0


def test_presets_sind_paarweise_verschieden_und_das_erste_ist_der_standard():
    werte = [tuple(sorted(p.items())) for p in C.PRESETS.values()]
    assert len(set(werte)) == len(werte)                # sonst wäre die Hervorhebung nicht eindeutig
    assert EV.Settings(**next(iter(C.PRESETS.values()))) == EV.Settings()


def test_setting_specs_cover_every_preset_key_and_every_settings_field():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    assert set(P.PRESET_KEYS) == set(EV.Settings.__dataclass_fields__)
    for spec in P.SETTING_SPECS.values():
        assert (spec.options is not None) != (spec.lo is not None and spec.hi is not None)
        assert spec.default in spec.options if spec.options else spec.lo <= spec.default <= spec.hi


def test_preset_texte_passen_zu_den_werten():
    assert C.PRESETS["Von Hand (5 Orte)"]["enum"] == 5
    assert C.PRESETS["Aufgezählt n = 9"]["enum"] == 9
    assert (C.PRESETS["Gleichverteilt n = 30"]["familie"], C.PRESETS["Gleichverteilt n = 30"]["n"]) == ("gleich", 30)
    assert (C.PRESETS["Geclustert n = 30"]["familie"], C.PRESETS["Geclustert n = 30"]["n"]) == ("cluster", 30)
    hc = C.PRESETS["Hill-Climbing-Instanz (60 Stopps)"]
    assert (hc["familie"], hc["n"]) == ("hc", SC.HC_ORTE) and SC.erzeuge("hc", hc["n"], hc["seed"]).kennung == 100000   # „deren Zufalls-Seed 100000“
    assert C.PRESETS["Lange ILS"]["ils"] == 10 and all(p["ils"] == 2 for name, p in C.PRESETS.items() if name != "Lange ILS")
    assert C.N_MAX == SC.HC_ORTE and C.FAMILIEN == SC.FAMILIEN
    # „30 Orte in drei Gruppen“: die geclusterte Familie hat max(2, n // 10) Zentren
    assert max(2, 30 // 10) == 3


def test_begrenze_permalink_werte():
    spec = P.SETTING_SPECS
    assert P.begrenze(spec["n_slider"], "500") == C.N_MAX and P.begrenze(spec["n_slider"], "-3") == C.N_MIN
    assert P.begrenze(spec["n_slider"], "abc") is None
    assert P.begrenze(spec["familie_select"], "cluster") == "cluster" and P.begrenze(spec["familie_select"], "netz") is None
    assert P.begrenze(spec["abschnitt_select"], "8") == 8 and P.begrenze(spec["abschnitt_select"], "4") is None
    assert P.begrenze(spec["ils_radio"], "10") == 10 and P.begrenze(spec["ils_radio"], "5") is None
    assert P.begrenze(spec["abstiege_slider"], "120") == 100 and P.begrenze(spec["abstiege_slider"], "130") == 150      # rastet auf die Schrittweite ein
    assert P.begrenze(spec["abstiege_slider"], "9999") == C.ABSTIEGE_MAX
    assert P.begrenze(spec["schwelle_slider"], "2") == 3                                                               # unter 3 gibt es keine Schwelle
