"""Rundtouren, 2-opt-Züge und der Kantenabstand (Bausteine ohne Zufall).

Eine Tour ist eine Reihenfolge der Orte 0..n-1. Ihre **kanonische Form** beginnt bei Ort 0 und läuft in der Richtung, in der der
zweite Ort kleiner ist als der letzte; so hat jede Rundtour genau eine Darstellung. Der **Kantenabstand** zweier Touren ist n minus die
Zahl gemeinsamer (ungerichteter) Kanten. Ein **2-opt-Zug** (i, j) mit i < j kehrt den Abschnitt der Positionen i+1..j um; er ersetzt
die Kanten (t_i, t_{i+1}) und (t_j, t_{j+1}) durch (t_i, t_j) und (t_{i+1}, t_{j+1}). Erlaubt sind j >= i + 2 ohne das Paar (0, n-1):
das sind n(n-3)/2 Züge, in der festen Reihenfolge „i aufsteigend, dann j aufsteigend“.
"""

import itertools
import math
from functools import lru_cache

import numpy as np

# Handbeispiel: fünf Orte mit erfundenen ganzzahligen Entfernungen (keine Euklid-Entfernungen, damit alles in Brüchen aufgeht).
HAND_ENTFERNUNGEN = {(0, 1): 12, (0, 2): 11, (0, 3): 15, (0, 4): 6, (1, 2): 4, (1, 3): 1, (1, 4): 3, (2, 3): 9, (2, 4): 3, (3, 4): 12}


def hand_matrix() -> list:
    """Entfernungsmatrix des Handbeispiels (Liste von Listen, ganze Zahlen)."""
    d = [[0] * 5 for _ in range(5)]
    for (i, j), w in HAND_ENTFERNUNGEN.items():
        d[i][j] = d[j][i] = w
    return d


def zahl_touren(n: int) -> int:
    """Zahl der verschiedenen Rundtouren durch n Orte: (n-1)!/2 (für n >= 3)."""
    if n < 3:
        raise ValueError("n >= 3 verlangt")
    return math.factorial(n - 1) // 2


def zahl_nachbarn(n: int) -> int:
    """Zahl der 2-opt-Nachbarn einer Tour: n(n-3)/2 (für n >= 4)."""
    if n < 4:
        raise ValueError("n >= 4 verlangt")
    return n * (n - 3) // 2


@lru_cache(maxsize=None)
def zuege(n: int) -> tuple:
    """Alle 2-opt-Züge (i, j) in der festen Reihenfolge: i aufsteigend, dann j aufsteigend."""
    return tuple((i, j) for i in range(n - 2) for j in range(i + 2, n) if not (i == 0 and j == n - 1))


def kanonisch(tour) -> tuple:
    """Kanonische Form: Start bei Ort 0, Richtung so, dass der zweite Ort kleiner ist als der letzte."""
    t = [int(x) for x in tour]
    k = t.index(0)
    t = t[k:] + t[:k]
    if len(t) > 2 and t[1] > t[-1]:
        t = [t[0]] + t[:0:-1]
    return tuple(t)


def wende_zug_an(tour, i: int, j: int) -> list:
    """Neue Tour (Liste) nach dem 2-opt-Zug (i, j): Abschnitt der Positionen i+1..j umgekehrt."""
    t = list(tour)
    t[i + 1:j + 1] = t[i + 1:j + 1][::-1]
    return t


def kantencodes(tour) -> np.ndarray:
    """Die n Kanten einer Tour als sortierte Codes min·n + max."""
    t = np.asarray(tour, dtype=np.int64)
    n = len(t)
    u = np.roll(t, -1)
    return np.sort(np.minimum(t, u) * n + np.maximum(t, u))


def kantenabstand(a, b) -> int:
    """Kantenabstand = n minus Zahl gemeinsamer ungerichteter Kanten (0 genau bei gleicher Rundtour, höchstens n)."""
    if len(a) != len(b):
        raise ValueError("Touren verschiedener Länge")
    return len(a) - int(np.intersect1d(kantencodes(a), kantencodes(b), assume_unique=True).size)


def kanten_inzidenz(touren, n: int) -> np.ndarray:
    """Matrix (Zahl der Touren × n²) mit 1.0 an den Kanten jeder Tour (float32; die Summen sind kleine ganze Zahlen und damit exakt)."""
    e = np.zeros((len(touren), n * n), dtype=np.float32)
    for r, t in enumerate(touren):
        e[r, kantencodes(t)] = 1.0
    return e


def paarabstaende(touren, n: int) -> np.ndarray:
    """Kantenabstand aller Paare der Liste `touren` (ganzzahlige Matrix)."""
    if not len(touren):
        return np.zeros((0, 0), dtype=np.int64)
    e = kanten_inzidenz(touren, n)
    return n - np.rint(e @ e.T).astype(np.int64)


def abstaende_zu(touren, referenz, n: int) -> np.ndarray:
    """Kantenabstand jeder Tour der Liste zur Referenztour."""
    ref = np.zeros(n * n, dtype=np.float32)
    ref[kantencodes(referenz)] = 1.0
    return n - np.rint(kanten_inzidenz(touren, n) @ ref).astype(np.int64)


@lru_cache(maxsize=4)
def alle_touren(n: int) -> np.ndarray:
    """Alle (n-1)!/2 Touren in kanonischer Form als Matrix, lexikographisch sortiert (n <= 10)."""
    if not 4 <= n <= 10:
        raise ValueError("Aufzählung nur für 4 <= n <= 10")
    rest = np.array(list(itertools.permutations(range(1, n))), dtype=np.int8)
    rest = rest[rest[:, 0] < rest[:, -1]]
    return np.hstack([np.zeros((len(rest), 1), dtype=np.int8), rest])


def kanonisch_matrix(u: np.ndarray) -> np.ndarray:
    """Zeilenweise kanonische Form einer Matrix von Touren."""
    n = u.shape[1]
    pos = (u == 0).argmax(axis=1)
    idx = (pos[:, None] + np.arange(n)[None, :]) % n
    r = np.take_along_axis(u, idx, axis=1)
    dreh = r[:, 1] > r[:, -1]
    r[dreh, 1:] = r[dreh, :0:-1]
    return r


def schluessel_matrix(t: np.ndarray) -> np.ndarray:
    """Ganzzahliger Schlüssel je Zeile (Stellenwertsystem zur Basis n); für lexikographisch sortierte Zeilen aufsteigend."""
    n = t.shape[1]
    gewichte = n ** np.arange(n - 1, -1, -1, dtype=np.int64)
    return t.astype(np.int64) @ gewichte
