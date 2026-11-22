"""Rechnet die Messreihen der Demo vor und schreibt `data/trc_messung.json`.

Die ganze Messung dauert rund eine halbe Stunde Rechenzeit und ist darum in Teile zerlegt (jeder unter 8 Minuten):

    python tools/trc_make_messung.py --liste                 Namen aller Teile
    python tools/trc_make_messung.py --teil zelle:gleich:30:0:10   rechnet einen Teil nach data/teile/<Name>.json
    python tools/trc_make_messung.py --alle                  rechnet alle noch fehlenden Teile nacheinander
    python tools/trc_make_messung.py --zusammen              fügt die Teile zu data/trc_messung.json zusammen
    python tools/trc_make_messung.py --check [Teil ...]      rechnet die genannten Teile (ohne Angabe: aufz:8 und hc) neu und vergleicht
                                                             sie mit der Datei (Rückgabewert 1 bei Abweichung)
"""

import json
import sys
import time
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import trc_messung as M  # noqa: E402

TEILE = WURZEL / "data" / "teile"


def _pfad(name: str) -> Path:
    return TEILE / (name.replace(":", "_") + ".json")


def rechne(name: str) -> None:
    start = time.perf_counter()
    ergebnis = M.teil(name)
    TEILE.mkdir(parents=True, exist_ok=True)
    _pfad(name).write_text(json.dumps(ergebnis, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{name}: {len(ergebnis['daten'])} Datensätze in {time.perf_counter() - start:.0f} s", flush=True)


def _gleich(a, b) -> bool:
    """Vergleich mit relativer Toleranz 1e-9 für Gleitkommazahlen, sonst exakt."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_gleich(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_gleich(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None:
            return a is b
        return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    return a == b


def pruefe(namen) -> int:
    datei = json.loads(M.DATEI.read_text(encoding="utf-8"))
    fehler = 0
    for name in namen:
        neu = M.teil(name)
        art = name.split(":")[0]
        if art == "aufz":
            n = int(name.split(":")[1])
            ok = _gleich([d for d in datei["aufzaehlung"]["daten"] if d["n"] == n], neu["daten"])
        elif art == "hc":
            ok = _gleich(datei["hc"]["daten"], neu["daten"])
        else:
            feld = {"zelle": "zellen", "gegen": "gegenprobe", "leicht": "leicht"}[art]
            nummern = {d["idx"] for d in neu["daten"]}
            ok = _gleich([d for d in datei[feld]["daten"][neu["zelle"]] if d["idx"] in nummern], neu["daten"])
        print(f"{name}: {'ok' if ok else 'ABWEICHUNG'}", flush=True)
        fehler += not ok
    print(f"GESAMT: {len(namen)} Teile geprüft, {fehler} Abweichungen")
    return 1 if fehler else 0


if __name__ == "__main__":
    arg = sys.argv[1:]
    if "--liste" in arg:
        print("\n".join(M.alle_teile()))
    elif "--teil" in arg:
        for name in arg[arg.index("--teil") + 1:]:
            rechne(name)
    elif "--alle" in arg:
        for name in M.alle_teile():
            if not _pfad(name).exists():
                rechne(name)
    elif "--zusammen" in arg:
        teile = {name: json.loads(_pfad(name).read_text(encoding="utf-8")) for name in M.alle_teile()}
        M.DATEI.write_text(json.dumps(M.zusammen(teile), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        print("geschrieben:", M.DATEI, f"({M.DATEI.stat().st_size} Bytes)")
    elif "--check" in arg:
        namen = arg[arg.index("--check") + 1:] or ["aufz:8", "hc"]
        sys.exit(pruefe(namen))
    else:
        print(__doc__)
