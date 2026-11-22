"""Instanzen der Demo: die Familien der gemeinsamen Basis der Linie, das Handbeispiel und die eingefrorene Instanz der hill-climbing-demo.

Alle Instanzen sind erfunden (keine reale Datenquelle). Die Familien „gleich“ und „cluster“ kommen unverändert aus `trc_basis.py`
(Kopie der gemeinsamen Basis der Linie): ganzzahlige Koordinaten in 0..9999, Zufall aus SplitMix64, Zufalls-Seed `instanz_seed(Familie, n, Nummer)`.
Die Familie „hc“ sind die Koordinaten der fünf festen Instanzen der hill-climbing-demo (Depot in der Mitte, 60 gleichverteilte Stopps,
Zufalls-Seeds 100000 bis 100004), als Zahlen in `data/trc_hc_instanzen.json` eingefroren; bei weniger als 61 Orten gelten das Depot und die ersten n-1 Stopps.
"""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

import trc_basis as B
import trc_tour as T
from trc_rng import SplitMix64

FAMILIEN = ("gleich", "cluster", "hc")
FAMILIEN_TEXT = {"gleich": "gleichverteilt", "cluster": "geclustert", "hc": "Instanz der hill-climbing-demo"}
HC_DATEI = Path(__file__).resolve().parent / "data" / "trc_hc_instanzen.json"
HC_ORTE = 61


@dataclass(frozen=True)
class Instanz:
    familie: str            # „gleich“, „cluster“, „hc“ oder „hand“
    n: int
    nummer: int             # laufende Nummer der Instanz (bei „hc“: Index des Zufalls-Seeds jener Demo)
    kennung: int            # Ganzzahl, aus der die Zufalls-Seeds der Läufe abgeleitet werden
    punkte: tuple | None    # Koordinaten; None beim Handbeispiel (dort gibt es nur Entfernungen)
    d: np.ndarray           # Entfernungsmatrix

    @property
    def name(self) -> str:
        if self.familie == "hand":
            return "Handbeispiel (5 Orte, erfundene Entfernungen)"
        return f"{FAMILIEN_TEXT[self.familie]}, n = {self.n}, Instanz {self.nummer}"


def handbeispiel() -> Instanz:
    return Instanz("hand", 5, 0, 5, None, np.array(T.hand_matrix(), dtype=float))


@lru_cache(maxsize=1)
def hc_daten() -> dict:
    return json.loads(HC_DATEI.read_text(encoding="utf-8"))


def hc_seed(nummer: int) -> int:
    seeds = hc_daten()["seeds"]
    return int(seeds[nummer % len(seeds)])


def erzeuge(familie: str, n: int, nummer: int) -> Instanz:
    """Instanz der Familie mit n Orten und der laufenden Nummer `nummer` (>= 0)."""
    if n < 4:
        raise ValueError("mindestens 4 Orte")
    if familie == "hc":
        if n > HC_ORTE:
            raise ValueError("die Instanz der hill-climbing-demo hat 61 Orte")
        seed = hc_seed(nummer)
        punkte = tuple((float(x), float(y)) for x, y in hc_daten()["instanzen"][str(seed)][:n])
        return Instanz("hc", n, nummer, seed, punkte, np.array(B.abstaende(list(punkte))))
    if familie not in ("gleich", "cluster", "gitter", "netz"):
        raise ValueError(f"unbekannte Familie: {familie}")
    seed = B.instanz_seed(familie, n, nummer)
    punkte = tuple(B.rundtour_punkte(SplitMix64(seed), familie, n))
    return Instanz(familie, n, nummer, seed, punkte, np.array(B.abstaende(list(punkte))))
