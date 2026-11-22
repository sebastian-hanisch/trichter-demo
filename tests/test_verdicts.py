"""Verdikte an von Hand gesetzten Werten: jeder Zweig, jede Schwelle und jede Zahl im Text.

Ein Verdikt ist eine reine Funktion (Art, Text); die App ruft `st.<Art>(Text)`. Hier stehen handgesetzte Zeilen, keine Zufalls-Seeds."""

from fractions import Fraction as Fr

import trc_evaluation as EV


def test_zahlformate():
    assert EV.de(0.6418, 2, vorzeichen=True) == "+0,64" and EV.de(-0.5, 1) == "−0,5" and EV.de(2.0) == "2,00"
    assert EV.tsd(20160) == "20 160" and EV.tsd(999) == "999" and EV.tsd(1234567.4) == "1 234 567"
    assert EV.prozent(0.8333, 1) == "83,3 %" and EV.prozent(1.0) == "100 %"
    assert EV.bruch(Fr(5, 6)) == "5/6" and EV.bruch(Fr(4, 4)) == "1" and EV.bruch(Fr(0)) == "0"
    assert EV.fdc_text(None) == "nicht definiert" and EV.fdc_text(-0.25) == "−0,25"


def test_aufzaehlung_handbeispiel_nennt_alle_zahlen():
    art, text = EV.verdict_aufzaehlung(5, 12, 2, Fr(5, 6), 0.6418, hand=True)
    assert art == "info"
    assert "Handbeispiel, n = 5: 12 Touren, 2 lokale 2-opt-Optima" in text
    assert "von 5/6 der Starttouren (83,3 %)" in text and "r = +0,64" in text
    assert "heißen noch nicht mehrere Trichter" in text


def test_aufzaehlung_mit_einem_optimum_meldet_keine_trichter():
    art, text = EV.verdict_aufzaehlung(9, 20160, 1, Fr(1), 0.64, hand=False)
    assert art == "success"
    assert "n = 9: 20 160 Touren, genau ein lokales 2-opt-Optimum" in text and "keine Rede" in text
    assert "mehrere Trichter" not in text.replace("Von mehreren Trichtern kann hier keine Rede sein", "")


def test_aufzaehlung_ohne_streuung_der_laengen():
    art, text = EV.verdict_aufzaehlung(6, 60, 60, Fr(1, 60), None, hand=False)
    assert art == "info" and "nicht definiert (alle Touren gleich lang)" in text and "60 lokale 2-opt-Optima" in text
    assert "von 1/60 der Starttouren (1,7 %)" in text
    art, text = EV.verdict_aufzaehlung(9, 20160, 3, Fr(6731, 10080), 0.44, hand=False)
    assert "von 66,8 % der Starttouren in der kürzesten Tour" in text and "6731" not in text     # große Nenner nur als Prozent


def test_tal_positiv_negativ_und_nicht_definiert():
    art, text = EV.verdict_tal(0.672, 53, 54, 200, bewiesen=False)
    assert art == "success" and "r = +0,67 über 53 verschiedene Endpunkte" in text and "(200 Abstiege)" in text
    assert "nicht bewiesen optimal" in text
    art, text = EV.verdict_tal(-0.12, 9, 10, 50, bewiesen=True)
    assert art == "warning" and "Kein Tal" in text and "r = −0,12" in text and "per Held-Karp bewiesen" in text
    art, text = EV.verdict_tal(0.0, 9, 10, 50, bewiesen=True)
    assert art == "warning"                                             # genau 0 ist nicht positiv
    art, text = EV.verdict_tal(None, 3, 4, 100, bewiesen=True)
    assert art == "warning" and "nicht definiert" in text and "nur 3 verschiedene Endpunkte (mindestens 4 nötig)" in text and "4 verschiedene Endpunkte aus 100" in text
    art, text = EV.verdict_tal(None, 6, 7, 100, bewiesen=False)
    assert art == "warning" and "streuen nicht" in text


def test_gruppen_eine_keine_mehrere():
    art, text = EV.verdict_gruppen(6, 10, 1, 0.985, 2, 54, 4)
    assert art == "info" and "Bei 6 Kanten: eine große Gruppe** mit 98 % der Abstiege (54 verschiedene Endpunkte)" in text
    assert "mindestens 10 % der Abstiege (das ist keine Gruppierung): 2." in text
    art, text = EV.verdict_gruppen(3, 10, 0, 0.04, 0, 198, 9)
    assert art == "info" and "erreicht keine Gruppe 10 %" in text and "die größte hat 4 %" in text and "198 verschiedenen Endpunkte" in text
    art, text = EV.verdict_gruppen(3, 10, 3, 0.41, 1, 54, 5)
    assert art == "warning" and "Bei 3 Kanten: 3 große Gruppen" in text and "die größte hat 41 %" in text and "ab 5 Kanten ist es an dieser Instanz genau eine" in text
    art, text = EV.verdict_gruppen(15, 5, 2, 0.5, 0, 40, None)
    assert art == "warning" and "auch bei 15 Kanten" in text


def test_eine_gruppe_ab_live_und_grosse_marken():
    kurve = ((3, 2, 0.4), (4, 1, 0.7), (5, 2, 0.6), (6, 1, 0.9), (7, 1, 1.0))
    assert EV.eine_gruppe_ab_live(kurve) == 6                           # ab 6 durchgehend eine; die 1 bei 4 zählt nicht, weil 5 wieder 2 hat
    assert EV.eine_gruppe_ab_live(((3, 1, 1.0), (4, 1, 1.0))) == 3
    assert EV.eine_gruppe_ab_live(((3, 1, 1.0), (4, 2, 0.5))) is None
    assert EV.grosse_marken((0, 0, 1, 2), (5, 4, 1, 90), 10) == [2]     # 9 von 100 reichen nicht, 90 schon
    assert EV.grosse_marken((0, 0, 1, 2), (5, 5, 1, 89), 10) == [0, 2]  # genau 10 % zählt


def test_operator_drei_zweige():
    art, text = EV.verdict_operator(5, 2, 20, 2, 7, 5)
    assert art == "info" and "20 Läufe je Operator, 2·n Störungen" in text
    assert "db_global endet in 2, db_lokal (Abschnitte höchstens 5) in 7, kick_2opt in 5" in text and "das 3,5-Fache" in text and "kein Befund" in text
    art, text = EV.verdict_operator(8, 10, 20, 1, 1, 1)
    assert "Alle Läufe enden in derselben Tour" in text and "10·n" in text
    art, text = EV.verdict_operator(3, 2, 20, 4, 4, 9)
    assert "nicht breiter" in text and "Fache" not in text


def _spanne(median, lo, hi, zahl=20):
    return {"median": median, "min": lo, "max": hi, "zahl": zahl}


def test_anker_aufzaehlung():
    alle = {"instanzen": 200, "optima": _spanne(2, 1, 6), "genau_eins": 70, "erfolg_mittel": 0.812, "erfolg": _spanne(0.9, 0.31, 1.0)}
    zwei = {"instanzen": 100, "optima": _spanne(1, 1, 4)}
    art, text = EV.anker_aufzaehlung(alle, zwei)
    assert art == "info" and "200 aufgezählte Instanzen" in text and "je Instanz 1 bis 6 lokale Optima" in text and "70 Instanzen haben genau eines" in text
    assert "von 81 % der Starttouren" in text and "kleinster Wert 31 %" in text and "(100 Instanzen): 1 bis 4" in text and "keine Obergrenzen" in text


def test_anker_tal_zaehlt_ueber_alle_zellen():
    zeilen = {"a": {"instanzen": 20, "definiert": 20, "positiv": 20, "fdc": _spanne(0.54, 0.31, 0.84)},
              "b": {"instanzen": 20, "definiert": 20, "positiv": 20, "fdc": _spanne(0.71, 0.17, 0.88)}}
    art, text = EV.anker_tal(zeilen)
    assert art == "success" and "40 Instanzen" in text and "in 40 Instanzen definiert und in 40 davon positiv" in text
    assert "Median je Zelle 0,54 bis 0,71" in text and "einzelne Instanzen 0,17 bis 0,88" in text
    zeilen["b"]["positiv"] = 19
    assert EV.anker_tal(zeilen)[0] == "warning" and "in 39 davon positiv" in EV.anker_tal(zeilen)[1]
    assert "nicht in allen Instanzen dasselbe" in EV.anker_tal(zeilen)[1] and "in allen diesen Instanzen dasselbe" in text


def test_anker_gruppen_nennt_stufen_grenze_und_paare():
    drei = {"grosse": (0, 4), "mediane": (1.0, 2.0), "groesste": (0.14, 0.73)}
    vier = {"grosse": (1, 2), "mediane": (1.0, 1.0), "groesste": (0.54, 0.99)}
    weit = {"grosse": (1, 1), "mediane": (1.0, 1.0), "groesste": (0.99, 1.0)}
    art, text = EV.anker_gruppen(drei, vier, weit, 7, 80, {"paare": 277828, "bis_2": 0, "min_abstand": 3})
    assert art == "info"
    assert "bei 3 Kanten je Instanz 0 bis 4 große Gruppen (Median je Zelle 1,0 bis 2,0, Anteil der größten Gruppe im Median 14 % bis 73 %)" in text
    assert "bei 4 Kanten je Instanz 1 bis 2 große Gruppen (Median je Zelle 1,0, " in text
    assert "bei 0,2·n Kanten je Instanz genau 1 große Gruppe (Median je Zelle 1,0, Anteil der größten Gruppe im Median 99 % bis 100 %)" in text
    assert "genau 2 große Gruppen" in EV.anker_gruppen(drei, vier, {"grosse": (2, 2), "mediane": (2.0, 2.0), "groesste": (0.5, 0.5)}, 7, 80, {"paare": 1, "bis_2": 0, "min_abstand": 3})[1]
    assert "Ab 7 Kanten hat jede der 80 Instanzen genau eine große Gruppe." in text
    assert "unter 277 828 Paaren verschiedener Endpunkte hatten 0 einen Kantenabstand von höchstens 2 (kleinster Abstand 3)" in text
    assert "ein klarer Beleg für mehrere getrennte Trichter fehlt" in text
    text = EV.anker_gruppen(drei, vier, weit, None, 80, {"paare": 10, "bis_2": 0, "min_abstand": 3})[1]
    assert "Auch bei 12 Kanten hat nicht jede der 80 Instanzen" in text


def _op(median, bereich, mehr, gleich, definiert=10, hoeher=4):
    return {"instanzen": 20, "verhaeltnis": _spanne(median, 0.5, 4.0), "bereich": bereich, "mehr": mehr, "gleich": gleich, "weniger": 20 - mehr - gleich,
            "fdc_definiert": definiert, "fdc_hoeher": hoeher}


def test_anker_operator_zaehlt_zellen_ueber_eins():
    zeilen = {"a": _op(2.06, (1.71, 2.29, 0.959), 19, 1), "b": _op(1.75, (1.5, 2.0, 0.959), 17, 2)}
    art, text = EV.anker_operator(5, zeilen)
    assert art == "success" and "Abschnitten höchstens 5" in text and "40 Instanzen in 2 Zellen" in text
    assert "das 1,75- bis 2,06-Fache" in text and "mehr in 36 von 40 Instanzen, gleich viele in 3" in text and "in 2 von 2 Zellen ganz über 1" in text
    assert "in 20 Instanzen für beide Operatoren definiert und in 8 davon bei db_lokal höher" in text
    assert "das 2,00-Fache an" in EV.anker_operator(5, {"a": _op(2.0, (1.5, 2.5, 0.96), 19, 1), "b": _op(2.0, (1.5, 2.5, 0.96), 19, 1)})[1]
    zeilen["b"] = _op(1.32, (0.76, 2.12, 0.959), 12, 2)
    art, text = EV.anker_operator(8, zeilen)
    assert art == "info" and "in 1 von 2 Zellen ganz über 1" in text
    zeilen["b"] = _op(1.32, (1.0, 2.12, 0.959), 12, 2)                # Untergrenze genau 1 liegt nicht „ganz über 1“
    assert EV.anker_operator(8, zeilen)[0] == "info"
    zeilen["b"] = _op(1.32, None, 12, 2)
    assert EV.anker_operator(8, zeilen)[0] == "info"


def test_anker_laenge():
    zeilen = {"a": {"instanzen": 20, "weniger": 18, "gleich": 2, "kostenfaktor": _spanne(4.61, 4.2, 5.0)},
              "b": {"instanzen": 20, "weniger": 20, "gleich": 0, "kostenfaktor": _spanne(4.37, 4.1, 4.9)}}
    art, text = EV.anker_laenge(zeilen, "db_global")
    assert art == "info" and "(db_global, 40 Instanzen)" in text and "in 38 Instanzen, gleich viele in 2" in text and "das 4,4- bis 4,6-Fache" in text
    zeilen["b"]["kostenfaktor"] = _spanne(4.63, 4.1, 4.9)
    assert "auf das 4,6-Fache." in EV.anker_laenge(zeilen, "db_global")[1]
    assert EV.von_bis("1", "1") == "1" and EV.von_bis("1", "2") == "1 bis 2" and EV.fache("1,0", "1,5") == "1,0- bis 1,5-Fache"


def test_ils_sekunden_waechst_mit_n_und_laenge():
    assert EV.ils_sekunden(11, 2) == 1 and EV.ils_sekunden(30, 2) == 1
    assert EV.ils_sekunden(61, 2) > EV.ils_sekunden(30, 2) and EV.ils_sekunden(30, 10) == 5 * 0.8
