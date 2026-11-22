"""Friert die Koordinaten der fünf festen Instanzen der hill-climbing-demo ein (60 gleichverteilte Stopps, Depot in der Mitte).

Quelle: `hill-climbing-demo/hc_scenario.py`, Funktion `generate(60, 0, seed)` für die Zufalls-Seeds 100000 bis 100004 (liegt als
Nachbarordner vor; sie nutzt `numpy.random.default_rng`). Die Demo selbst liest nur die eingefrorenen Zahlen.

Aufruf:  python tools/trc_make_hc.py          schreibt data/trc_hc_instanzen.json
         python tools/trc_make_hc.py --check  vergleicht nur (Rückgabewert 1 bei Abweichung)
"""

import json
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
QUELLE = WURZEL.parent / "hill-climbing-demo"
ZIEL = WURZEL / "data" / "trc_hc_instanzen.json"
SEEDS = (100000, 100001, 100002, 100003, 100004)
STOPPS = 60


def werte() -> dict:
    sys.dont_write_bytecode = True      # im Nachbarordner nichts hinterlassen
    sys.path.insert(0, str(QUELLE))
    import hc_scenario  # noqa: E402  (Nachbarordner, nur in diesem Werkzeug)

    instanzen = {}
    for seed in SEEDS:
        xy = hc_scenario.generate(STOPPS, 0, seed).xy
        instanzen[str(seed)] = [[float(x), float(y)] for x, y in xy]
    return {
        "quelle": "hill-climbing-demo/hc_scenario.py, generate(60, 0, seed); Ort 0 ist das Depot (50, 50), Gebiet 100 x 100 km",
        "stand": "2026-11-21",
        "seeds": list(SEEDS),
        "instanzen": instanzen,
    }


if __name__ == "__main__":
    neu = werte()
    if "--check" in sys.argv:
        alt = json.loads(ZIEL.read_text(encoding="utf-8"))
        if alt != neu:
            print("ABWEICHUNG")
            sys.exit(1)
        print("ok: trc_hc_instanzen.json stimmt")
    else:
        ZIEL.write_text(json.dumps(neu, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print("geschrieben:", ZIEL)
