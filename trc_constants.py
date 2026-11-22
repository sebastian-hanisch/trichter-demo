"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets."""

ENUM_MIN, ENUM_MAX, DEFAULT_ENUM = 5, 9, 5             # Orte der Aufzählung; 5 = Handbeispiel
N_MIN, N_MAX, DEFAULT_N = 11, 61, 20                   # Orte der Stichprobe (61 = Depot und 60 Stopps der hill-climbing-demo)
SEED_MAX, DEFAULT_SEED = 999999, 0
FAMILIEN = ("gleich", "cluster", "hc")
DEFAULT_FAMILIE = "gleich"
ABSTIEGE_MIN, ABSTIEGE_MAX, ABSTIEGE_SCHRITT, DEFAULT_ABSTIEGE = 50, 300, 50, 200
SCHWELLE_MIN, SCHWELLE_MAX, DEFAULT_SCHWELLE = 3, 15, 3
ANTEIL_MIN, ANTEIL_MAX, DEFAULT_ANTEIL = 5, 20, 10     # Mindestanteil einer großen Gruppe in Prozent der Abstiege
ABSCHNITTE = (3, 5, 8)                                 # Abschnittslänge w von db_lokal
DEFAULT_ABSCHNITT = 5
ILS_LAENGEN = (2, 10)                                  # Störungen je Lauf in Vielfachen von n
DEFAULT_ILS = 2
LIVE_ILS_LAEUFE = 20                                   # ILS-Läufe je Operator an der Instanz der Seite
HELD_KARP_BIS = 15                                     # bis hierher wird die Referenz per Held-Karp bewiesen

COLOR_MAIN = "#2F6B65"
COLOR_REF = "#d62728"
COLOR_OTHER = "rgba(150,150,150,0.55)"
COLOR_LINE = "#4c78a8"
COLOR_SECOND = "#f58518"
GRUPPEN_FARBEN = ("#2F6B65", "#f58518", "#4c78a8", "#b279a2", "#e45756", "#72b7b2", "#54a24b", "#eeca3b")

_STANDARD = {"enum": DEFAULT_ENUM, "familie": DEFAULT_FAMILIE, "n": DEFAULT_N, "seed": DEFAULT_SEED, "abstiege": DEFAULT_ABSTIEGE,
             "schwelle": DEFAULT_SCHWELLE, "anteil": DEFAULT_ANTEIL, "abschnitt": DEFAULT_ABSCHNITT, "ils": DEFAULT_ILS}

PRESETS = {
    "Von Hand (5 Orte)": dict(_STANDARD),
    "Aufgezählt n = 9": dict(_STANDARD, enum=9),
    "Gleichverteilt n = 30": dict(_STANDARD, enum=9, n=30),
    "Geclustert n = 30": dict(_STANDARD, enum=9, n=30, familie="cluster"),
    "Hill-Climbing-Instanz (60 Stopps)": dict(_STANDARD, enum=9, n=61, familie="hc"),
    "Lange ILS": dict(_STANDARD, enum=9, n=30, ils=10),
}
PRESET_HELP = {
    "Von Hand (5 Orte)": "Das Handbeispiel: 5 Orte mit erfundenen ganzzahligen Entfernungen, 12 Touren, 2 lokale Optima. Die Stichprobe darunter nutzt 20 gleichverteilte Orte.",
    "Aufgezählt n = 9": "Alle 20 160 Touren durch 9 gleichverteilte Orte, mit lokalen Optima und Einzugsgebieten. Die Stichprobe darunter nutzt 20 Orte.",
    "Gleichverteilt n = 30": "30 gleichverteilte Orte, 200 Abstiege: eine der 20 Instanzen der vorgerechneten Tabelle (Instanz 0).",
    "Geclustert n = 30": "30 Orte in drei Gruppen, 200 Abstiege: eine der 20 Instanzen der vorgerechneten Tabelle (Instanz 0).",
    "Hill-Climbing-Instanz (60 Stopps)": "Depot und 60 Stopps der hill-climbing-demo (deren Zufalls-Seed 100000), als Gegenprobe zu dem dort genannten Anteil gemeinsamer Kanten.",
    "Lange ILS": "30 gleichverteilte Orte, Iterated Local Search mit 10·n statt 2·n Störungen je Lauf: weniger verschiedene Endpunkte, mehrfache Kosten.",
}
