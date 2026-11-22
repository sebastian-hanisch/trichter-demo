"""Gemeinsame Fixtures: das Handbeispiel (5 Orte), an dem jede Einheit von Hand geprüft wird, und eine explizite Referenz-Aufzählung."""

import itertools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import trc_landscape as L  # noqa: E402
import trc_scenario as SC  # noqa: E402


class Explizit:
    """Zweiter Rechenweg für kleine n: Touren als Kantenmengen (frozenset), Nachbarn durch Ausprobieren, Abstieg in Python.

    Unabhängig von `trc_landscape.aufzaehlung` (dort Matrizenrechnung über Längenänderungen)."""

    def __init__(self, d):
        self.d = d
        self.n = n = len(d)
        self.touren = [(0,) + p for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]
        self.kanten = [self._kanten(t) for t in self.touren]
        self.index = {k: i for i, k in enumerate(self.kanten)}
        self.laenge = [sum(d[a][b] for a, b in (tuple(sorted(e)) for e in k)) for k in self.kanten]

    def _kanten(self, t):
        n = self.n
        return frozenset(frozenset((t[i], t[(i + 1) % n])) for i in range(n))

    def nachbarn(self, i):
        t, n, erg = self.touren[i], self.n, []
        for a in range(n - 2):
            for b in range(a + 2, n):
                if a == 0 and b == n - 1:
                    continue
                u = list(t)
                u[a + 1:b + 1] = u[a + 1:b + 1][::-1]
                erg.append(self.index[self._kanten(u)])
        return erg

    def abstand(self, i, j):
        return self.n - len(self.kanten[i] & self.kanten[j])

    def ist_optimum(self, i):
        return all(self.laenge[j] >= self.laenge[i] for j in self.nachbarn(i))

    def abstieg(self, i):
        """Steilster Abstieg (nur für Instanzen ohne gleich lange Touren eindeutig); Rückgabe (Endtour, Schritte)."""
        schritte = 0
        while True:
            b = min(self.nachbarn(i), key=lambda j: self.laenge[j])
            if self.laenge[b] >= self.laenge[i]:
                return i, schritte
            i, schritte = b, schritte + 1


@pytest.fixture(scope="session")
def hand():
    return SC.handbeispiel()


@pytest.fixture(scope="session")
def hand_auf(hand):
    return L.aufzaehlung(hand.d)


@pytest.fixture(scope="session")
def hand_explizit(hand):
    return Explizit([[int(x) for x in zeile] for zeile in hand.d])
