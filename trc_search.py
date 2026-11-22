"""Suche auf der Rundtour: steilster 2-opt-Abstieg, Störoperatoren, Iterated Local Search, exakte Referenz (Bellman-Held-Karp).

Zählweise „voll“ (Regel der Linie): jede Bewertung eines Nachbarn zählt eine Auswertung, jeder Schritt bewertet alle n(n-3)/2 Züge,
keine Listen, keine Warteschlange. Die Bewertung der vollständigen Starttour zählt 1 (Kopf von
`trc_basis.py`). Ein steilster Abstieg mit s Schritten kostet darum 1 + (s + 1)·n(n-3)/2 Auswertungen: der letzte Durchgang stellt nur
fest, dass kein Zug mehr verkürzt. In der Iterated Local Search ist jede gestörte Tour die Starttour ihres Abstiegs und zählt ebenfalls 1.

Abstiegsregel: steilster Abstieg, also der Zug mit der größten Verkürzung; bei Gleichstand der erste in der festen Reihenfolge
(i aufsteigend, dann j aufsteigend, bezogen auf die Positionen der aktuellen Tour). „Strikt kürzer“ heißt: Änderung unter -EPS.
"""

from functools import lru_cache

import numpy as np

import trc_tour as T

EPS = 1e-9  # Längenänderungen über -EPS gelten nicht als Verkürzung (Entfernungen liegen bei 1 bis 10^4)
OPERATOREN = ("db_global", "db_lokal", "kick_2opt")                    # die drei Störoperatoren der App
OPERATOREN_ALLE = OPERATOREN + ("tausch_global", "tausch_lokal")       # dazu der Abschnittstausch der Vormessung (nur in der Messdatei)
OPERATOR_TEXT = {
    "db_global": "Double-Bridge mit drei gleichverteilten Schnittstellen (in der Regel vier Kanten neu)",
    "db_lokal": "Double-Bridge mit drei kurzen Abschnitten (Länge höchstens w, in der Regel vier Kanten neu)",
    "kick_2opt": "drei zufällige 2-opt-Züge",
    "tausch_global": "Abschnittstausch mit drei gleichverteilten Schnittstellen (drei Kanten neu)",
    "tausch_lokal": "Abschnittstausch zweier kurzer Nachbarabschnitte (Länge höchstens w, drei Kanten neu)",
}
KICK_ZUEGE = 3


class Kontext:
    """Feste Hilfsgrößen je n: Maske der erlaubten Züge (0 erlaubt, unendlich verboten) und die Zugliste."""

    def __init__(self, n: int):
        self.n = n
        self.zuege = T.zuege(n)
        self.zahl = len(self.zuege)
        self.maske = np.full((n, n), np.inf)
        for i, j in self.zuege:
            self.maske[i, j] = 0.0


@lru_cache(maxsize=None)
def kontext(n: int) -> Kontext:
    return Kontext(n)


def aenderungen(t: np.ndarray, d: np.ndarray, ctx: Kontext) -> np.ndarray:
    """Längenänderung jedes Zuges (i, j) als Matrix; verbotene Paare stehen auf unendlich. Gerechnet als (neu1 + neu2) - (alt1 + alt2)."""
    b = np.roll(t, -1)
    e = d[t, b]
    return (d[np.ix_(t, t)] + d[np.ix_(b, b)]) - (e[:, None] + e[None, :]) + ctx.maske


def abstieg(t: np.ndarray, d: np.ndarray, ctx: Kontext) -> int:
    """Steilster 2-opt-Abstieg; verändert `t` und gibt die Zahl der Schritte zurück."""
    n = ctx.n
    schritte = 0
    while True:
        m = aenderungen(t, d, ctx)
        k = int(m.argmin())
        if not m.flat[k] < -EPS:
            return schritte
        i, j = divmod(k, n)
        t[i + 1:j + 1] = t[i + 1:j + 1][::-1].copy()
        schritte += 1


def auswertungen_abstieg(schritte: int, n: int) -> int:
    """Zählweise voll: 1 für die Starttour und (Schritte + 1)·n(n-3)/2 für die bewerteten Nachbarn."""
    return 1 + (schritte + 1) * T.zahl_nachbarn(n)


def ist_lokales_optimum(tour, d: np.ndarray) -> bool:
    t = np.asarray(tour, dtype=np.int64)
    return not aenderungen(t, d, kontext(len(t))).min() < -EPS


def zufallstour(rng, n: int) -> np.ndarray:
    orte = list(range(n))
    rng.shuffle(orte)
    return np.array(orte, dtype=np.int64)


def abschnitt_wirksam(w: int, n: int, abschnitte: int = 3) -> int:
    """Größte Abschnittslänge, die bei n Orten noch passt (`abschnitte` Abschnitte und mindestens ein Ort davor)."""
    return max(1, min(w, (n - 1) // abschnitte))


def _drei_schnitte(rng, n: int) -> tuple:
    """Drei verschiedene Schnittstellen gleichverteilt aus 1..n-1, aufsteigend."""
    stellen = list(range(1, n))
    for k in range(3):  # die ersten drei Plätze eines Fisher-Yates-Mischens
        z = k + rng.below(len(stellen) - k)
        stellen[k], stellen[z] = stellen[z], stellen[k]
    return tuple(sorted(stellen[:3]))


def db_global(t: np.ndarray, rng) -> np.ndarray:
    """Double-Bridge: drei Schnittstellen zerlegen die Tour in A B C D, daraus wird A D C B.

    Die vier Übergänge (auch der von D zurück zu A) sind neue Kanten, außer wenn zwei benachbarte Abschnitte je einen Ort lang sind; kein Abschnitt wird umgekehrt."""
    p1, p2, p3 = _drei_schnitte(rng, len(t))
    return np.concatenate([t[:p1], t[p3:], t[p2:p3], t[p1:p2]])


def db_lokal(t: np.ndarray, rng, w: int = 5) -> np.ndarray:
    """Double-Bridge in einem kurzen Stück der Tour: drei aufeinanderfolgende Abschnitte S1 S2 S3 der Längen 1..w werden zu S3 S2 S1.

    Mit dem Rest R der Tour ist das die Double-Bridge R S1 S2 S3 -> R S3 S2 S1: in der Regel vier Kanten neu (bei zwei benachbarten Einerabschnitten weniger), alle im Fenster der drei Abschnitte."""
    n = len(t)
    w = abschnitt_wirksam(w, n)
    l1, l2, l3 = 1 + rng.below(w), 1 + rng.below(w), 1 + rng.below(w)
    p1 = 1 + rng.below(n - l1 - l2 - l3)
    p2, p3, p4 = p1 + l1, p1 + l1 + l2, p1 + l1 + l2 + l3
    return np.concatenate([t[:p1], t[p3:p4], t[p2:p3], t[p1:p2], t[p4:]])


def tausch_global(t: np.ndarray, rng) -> np.ndarray:
    """Abschnittstausch: aus A B C D wird A C B D (zwei Nachbarabschnitte tauschen den Platz). Nur drei Kanten sind neu:
    der Übergang von D zu A bleibt. Das ist KEINE Double-Bridge; die Vormessung dieser Reihe hatte diesen Zug so genannt."""
    p1, p2, p3 = _drei_schnitte(rng, len(t))
    return np.concatenate([t[:p1], t[p2:p3], t[p1:p2], t[p3:]])


def tausch_lokal(t: np.ndarray, rng, w: int = 5) -> np.ndarray:
    """Abschnittstausch zweier benachbarter Abschnitte der Längen 1..w (drei Kanten neu)."""
    n = len(t)
    w = abschnitt_wirksam(w, n, 2)
    l1 = 1 + rng.below(w)
    l2 = 1 + rng.below(w)
    p1 = 1 + rng.below(n - l1 - l2)
    p2, p3 = p1 + l1, p1 + l1 + l2
    return np.concatenate([t[:p1], t[p2:p3], t[p1:p2], t[p3:]])


def kick_2opt(t: np.ndarray, rng, ctx: Kontext, zahl: int = KICK_ZUEGE) -> np.ndarray:
    """`zahl` zufällige 2-opt-Züge, je Zug gleichverteilt über alle n(n-3)/2 Züge."""
    t = t.copy()
    for _ in range(zahl):
        i, j = ctx.zuege[rng.below(ctx.zahl)]
        t[i + 1:j + 1] = t[i + 1:j + 1][::-1].copy()
    return t


def stoere(t: np.ndarray, rng, operator: str, w: int, ctx: Kontext) -> np.ndarray:
    if operator == "db_global":
        return db_global(t, rng)
    if operator == "db_lokal":
        return db_lokal(t, rng, w)
    if operator == "kick_2opt":
        return kick_2opt(t, rng, ctx)
    if operator == "tausch_global":
        return tausch_global(t, rng)
    if operator == "tausch_lokal":
        return tausch_lokal(t, rng, w)
    raise ValueError(f"unbekannter Störoperator: {operator}")


def laenge(t, d: np.ndarray) -> float:
    """Länge der Tour in ihrer kanonischen Form, in fester Reihenfolge summiert (damit gleiche Touren bitgleiche Längen haben)."""
    k = T.kanonisch(t)
    gesamt = 0.0
    n = len(k)
    for i in range(n):
        gesamt += float(d[k[i], k[(i + 1) % n]])
    return gesamt


def ils(d: np.ndarray, start: np.ndarray, rng, operator: str, w: int, stoerungen: int):
    """Iterated Local Search: Abstieg, dann `stoerungen` mal (Störung, Abstieg, Annahme wenn nicht länger).

    Rückgabe: (Endtour kanonisch, Länge, Auswertungen in der Zählweise voll)."""
    n = len(start)
    ctx = kontext(n)
    t = start.copy()
    auswertungen = auswertungen_abstieg(abstieg(t, d, ctx), n)
    lang = laenge(t, d)
    for _ in range(stoerungen):
        u = stoere(t, rng, operator, w, ctx)
        auswertungen += auswertungen_abstieg(abstieg(u, d, ctx), n)
        lang_u = laenge(u, d)
        if lang_u <= lang + EPS:
            t, lang = u, lang_u
    return T.kanonisch(t), lang, auswertungen


def held_karp(d: np.ndarray):
    """Kürzeste Rundtour per dynamischer Programmierung über Teilmengen (Bellman-Held-Karp), bis etwa 15 Orte.

    Rückgabe: (Länge, Tour kanonisch). Nicht zu verwechseln mit der Held-Karp-Schranke (1-Baum)."""
    n = len(d)
    if n < 3:
        raise ValueError("n >= 3 verlangt")
    if n > 16:
        raise ValueError("Held-Karp hier nur bis 16 Orte")
    m = n - 1
    rest = np.asarray(d, dtype=float)[1:, 1:]
    dp = np.full((1 << m, m), np.inf)
    for j in range(m):
        dp[1 << j, j] = d[0][j + 1]
    for menge in range(1, 1 << m):
        if menge & (menge - 1) == 0:
            continue
        zeile = dp[menge]
        for j in range(m):
            if menge >> j & 1:
                zeile[j] = (dp[menge ^ (1 << j)] + rest[:, j]).min()
    voll = (1 << m) - 1
    schluss = dp[voll] + np.asarray(d, dtype=float)[1:, 0]
    j = int(schluss.argmin())
    beste = float(schluss[j])
    tour, menge = [j + 1], voll
    while menge & (menge - 1):
        vor = menge ^ (1 << j)
        j = int((dp[vor] + rest[:, j]).argmin())
        tour.append(j + 1)
        menge = vor
    tour = T.kanonisch([0] + tour[::-1])
    return beste, tour
