"""Erzeugt den Befund-Block der README (Tabellen und Verdikt-Sätze) aus `data/trc_messung.json`.

    python tools/trc_readme_block.py            gibt den Block aus
    python tools/trc_readme_block.py --write    ersetzt den Block zwischen den Marken in README.md
    python tools/trc_readme_block.py --check    vergleicht (Rückgabewert 1 bei Abweichung)

`tests/test_claims.py` prüft dasselbe: jede Zahl des Blocks kommt aus der Messdatei über `trc_tabellen` und `trc_evaluation`.
"""

import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import trc_evaluation as EV  # noqa: E402
import trc_messung as M  # noqa: E402
import trc_tabellen as TB  # noqa: E402

ANFANG, ENDE = "<!-- BEFUNDE:ANFANG (erzeugt von tools/trc_readme_block.py, nicht von Hand ändern) -->", "<!-- BEFUNDE:ENDE -->"


def sp(d, stellen=2, faktor=1.0):
    if d is None:
        return "nicht definiert"
    return f"{EV.de(faktor * d['median'], stellen)} [{EV.de(faktor * d['min'], stellen)}; {EV.de(faktor * d['max'], stellen)}]"


def _bereich(z):
    return "nicht bestimmbar" if z["bereich"] is None else f"[{EV.de(z['bereich'][0])}; {EV.de(z['bereich'][1])}]"


def block(daten=None) -> str:
    d = daten or M.lade()
    z = []
    add = z.append

    add("### 1. Aufgezählt (n = 8 bis 10): wenige lokale Optima")
    add("")
    add("Alle Touren aufgezählt, steilster Abstieg von jeder Tour; vier Familien der Reihe (gleichverteilt, geclustert, Gitter mit Rauschen, Straßennetz), "
        f"je {M.AUFZAEHLUNG[8]} Instanzen bei n = 8 und 9, je {M.AUFZAEHLUNG[10]} bei n = 10.")
    add("")
    add("| n | Instanzen | lokale Optima je Instanz | im Mittel | Instanzen mit genau einem | Abstiege in die kürzeste Tour (Mittel) | FDC über alle Touren |")
    add("|---|---|---|---|---|---|---|")
    for n in M.AUFZAEHLUNG:
        a = TB.aufzaehlung_zeile(d, n)
        add(f"| {n} | {a['instanzen']} | {int(a['optima']['min'])} bis {int(a['optima']['max'])} | {EV.de(a['optima_mittel'])} | {a['genau_eins']} | "
            f"{EV.prozent(a['erfolg_mittel'])} | {EV.de(a['fdc']['min'])} bis {EV.de(a['fdc']['max'])} |")
    add("")
    add("| Familie (n = 8 bis 10) | Instanzen | lokale Optima je Instanz | im Mittel | kleinster Anteil der Abstiege in die kürzeste Tour |")
    add("|---|---|---|---|---|")
    namen = {"gleich": "gleichverteilt", "cluster": "geclustert", "gitter": "Gitter mit Rauschen", "netz": "Straßennetz"}
    for f in M.AUFZ_FAMILIEN:
        a = TB.aufzaehlung_zeile(d, familien=(f,))
        add(f"| {namen[f]} | {a['instanzen']} | {int(a['optima']['min'])} bis {int(a['optima']['max'])} | {EV.de(a['optima_mittel'])} | {EV.prozent(a['erfolg']['min'])} |")
    add("")
    alle = TB.aufzaehlung_zeile(d)
    add(EV.anker_aufzaehlung(alle, TB.aufzaehlung_zeile(d, familien=("gleich", "cluster")))[1])
    add("")
    add(f"In allen {alle['instanzen']} Instanzen sind die Tourlängen paarweise verschieden ({alle['eindeutig']} von {alle['instanzen']}); unter den {alle['paare_optima']} Paaren lokaler Optima "
        f"ist der kleinste Kantenabstand {alle['min_abstand_optima']}.")
    add("")

    add("### 2. Güte gegen Abstand: positive FDC")
    add("")
    add(f"{M.ABSTIEGE} steilste Abstiege von Zufallstouren je Instanz; Median [kleinster; größter Wert] über die Instanzen einer Zelle. Referenz: kürzeste Tour aller Stichproben der Instanz (nicht bewiesen optimal).")
    add("")
    add("| Zelle | Instanzen | FDC | FDC positiv | verschiedene Endpunkte | mittlere Endlänge über der Referenz in % | Abstiege in der Referenz in % | Auswertungen je Abstieg (Median) |")
    add("|---|---|---|---|---|---|---|---|")

    def tal(name, liste):
        t = TB.tal_zeile(liste)
        add(f"| {name} | {t['instanzen']} | {sp(t['fdc'])} | {t['positiv']} von {t['definiert']} | {sp(t['verschieden'], 0)} | {sp(t['luecke'])} | {sp(t['treffer'], 1, 100.0)} | {EV.tsd(t['auswertungen']['median'])} |")

    for f, n in M.ZELLEN:
        tal(TB.zellname(f, n), TB.eintraege(d, "zellen", f, n))
    for f, n in M.ZELLEN:
        tal(TB.zellname(f, n) + " (Gegenprobe, Instanzen 20 bis 29)", TB.eintraege(d, "gegenprobe", f, n))
    for f, n in M.LEICHT:
        tal(TB.zellname(f, n) + " (nur Abstiege und kurze ILS mit db_global)", TB.eintraege(d, "leicht", f, n))
    tal("Instanzen der hill-climbing-demo, n = 61", d["hc"]["daten"])
    add("")
    add(EV.anker_tal({TB.zellname(f, n): TB.tal_zeile(TB.eintraege(d, "zellen", f, n)) for f, n in M.ZELLEN})[1])
    add("")
    hc = TB.tal_zeile(d["hc"]["daten"])
    add(f"Gegenprobe an den fünf Instanzen der hill-climbing-demo (61 Orte, steilster Abstieg, {M.ABSTIEGE} Abstiege): Anteil gemeinsamer Kanten mit der Referenz {sp(hc['gem_kanten'], 0, 100.0)} %, "
        f"verschiedene Endpunkte {sp(hc['verschieden'], 0)} von {M.ABSTIEGE}.")
    add("")

    add("### 3. Gruppen: die Zahl hängt an der Schwelle")
    add("")
    add(f"Große Gruppe = Zusammenhangskomponente mit mindestens {round(M.MINDESTANTEIL * 100)} % der {M.ABSTIEGE} Abstiege. Je Schwelle: Zahl großer Gruppen als Median [kleinster; größter Wert] über die Instanzen, "
        "dahinter der Median des Anteils der größten Gruppe.")
    add("")
    add("| Zelle | einzelne Endpunkte mit mindestens 10 % (keine Gruppierung) | 3 Kanten | 4 Kanten | 5 Kanten | 6 Kanten | 8 Kanten |")
    add("|---|---|---|---|---|---|---|")

    def gruppen(name, liste):
        teile = []
        for s in (3, 4, 5, 6, 8):
            g = TB.gruppen_zeile(liste, s)
            teile.append(f"{EV.de(g['grosse']['median'], 1)} [{int(g['grosse']['min'])}; {int(g['grosse']['max'])}], {EV.prozent(g['groesste']['median'])}")
        add(f"| {name} | {sp(TB.einzel_zeile(liste), 1)} | " + " | ".join(teile) + " |")

    for f, n in M.ZELLEN:
        gruppen(TB.zellname(f, n), TB.eintraege(d, "zellen", f, n))
    for f, n in M.ZELLEN:
        gruppen(TB.zellname(f, n) + " (Gegenprobe)", TB.eintraege(d, "gegenprobe", f, n))
    add("")
    add(EV.anker_gruppen(*EV.gruppen_stufen(d))[1])
    add("")
    gegen = TB.alle_zellen(d, "gegenprobe")
    pg = TB.paare_summe(gegen)
    ab = TB.eine_gruppe_ab(gegen)
    add(f"Gegenprobe ({pg['instanzen']} weitere Instanzen): {EV.tsd(pg['paare'])} Paare verschiedener Endpunkte, davon {pg['bis_2']} mit Kantenabstand höchstens 2 (kleinster Abstand {pg['min_abstand']}); "
        + (f"ab {ab} Kanten hat jede dieser Instanzen genau eine große Gruppe." if ab is not None else f"auch bei {M.SCHWELLEN[-1]} Kanten hat nicht jede dieser Instanzen genau eine große Gruppe."))
    add("")

    add("### 4. Störoperator: verschiedene Endpunkte je Operator")
    add("")
    add(f"Kurze Iterated Local Search (2·n Störungen), {M.ILS_LAEUFE} Läufe je Instanz und Operator, gleiche Starttouren für alle Operatoren. Verhältnis = verschiedene Endpunkte des genannten Operators geteilt durch die von db_global, "
        "je Instanz gepaart; Vertrauensbereich des Medians aus Ordnungsstatistiken (Überdeckung mindestens 95 %).")
    add("")
    add("| Zelle | Operator | verschiedene Endpunkte | Verhältnis zu db_global (Median) | Vertrauensbereich | mehr / gleich / weniger | Läufe in der Referenz in % (Median) |")
    add("|---|---|---|---|---|---|---|")
    for f, n in M.ZELLEN:
        liste = TB.eintraege(d, "zellen", f, n)
        g = TB.operator_zeile(liste, 5)
        add(f"| {TB.zellname(f, n)} | db_global | {sp(g['verschieden_global'], 1)} | 1 | - | - | {EV.de(100 * g['treffer_global']['median'], 0)} |")
        for w in (3, 5, 8):
            o = TB.operator_zeile(liste, w)
            add(f"| {TB.zellname(f, n)} | db_lokal, Abschnitte höchstens {w} | {sp(o['verschieden'], 1)} | {EV.de(o['verhaeltnis']['median'])} | {_bereich(o)} | {o['mehr']} / {o['gleich']} / {o['weniger']} | {EV.de(100 * o['treffer']['median'], 0)} |")
        k = TB.operator_zeile(liste, 5, gegen="kick_2opt")
        add(f"| {TB.zellname(f, n)} | kick_2opt | {sp(k['verschieden'], 1)} | {EV.de(k['verhaeltnis']['median'])} | {_bereich(k)} | {k['mehr']} / {k['gleich']} / {k['weniger']} | {EV.de(100 * k['treffer']['median'], 0)} |")
    add("")
    for w in (3, 5, 8):
        add(EV.anker_operator(w, {TB.zellname(f, n): TB.operator_zeile(TB.eintraege(d, "zellen", f, n), w) for f, n in M.ZELLEN})[1])
        add("")
    gz = {TB.zellname(f, n): TB.operator_zeile(TB.eintraege(d, "gegenprobe", f, n), 5) for f, n in M.ZELLEN}
    add("Gegenprobe (Instanzen 20 bis 29, je 10 je Zelle), db_lokal mit Abschnitten höchstens 5 gegen db_global: Median des Verhältnisses "
        + ", ".join(f"{EV.de(v['verhaeltnis']['median'])} ({name})" for name, v in gz.items())
        + f"; mehr in {sum(v['mehr'] for v in gz.values())} von {sum(v['instanzen'] for v in gz.values())} Instanzen, gleich viele in {sum(v['gleich'] for v in gz.values())}.")
    add("")

    add("### 5. Länge der Iterated Local Search: 2·n gegen 10·n Störungen")
    add("")
    add("| Zelle | Operator | verschiedene Endpunkte 2·n → 10·n (Median) | Läufe in der Referenz 2·n → 10·n (Median) | weniger / gleich / mehr Endpunkte | Auswertungen je Lauf 2·n → 10·n (Median) | Faktor (Median) |")
    add("|---|---|---|---|---|---|---|")
    lang = {}
    for op, name in (("db_global", "db_global"), ("db_lokal", "db_lokal, Abschnitte höchstens 5")):
        lang[op] = {}
        for f, n in M.ZELLEN:
            v = TB.laenge_zeile(TB.eintraege(d, "zellen", f, n), op, 5)
            lang[op][TB.zellname(f, n)] = v
            add(f"| {TB.zellname(f, n)} | {name} | {EV.de(v['verschieden_kurz']['median'], 1)} → {EV.de(v['verschieden_lang']['median'], 1)} | "
                f"{EV.prozent(v['treffer_kurz']['median'])} → {EV.prozent(v['treffer_lang']['median'])} | {v['weniger']} / {v['gleich']} / {v['mehr']} | "
                f"{EV.tsd(v['kosten_kurz']['median'])} → {EV.tsd(v['kosten_lang']['median'])} | {EV.de(v['kostenfaktor']['median'], 1)} |")
    add("")
    add(EV.anker_laenge(lang["db_global"], "db_global")[1])
    add("")
    add(EV.anker_laenge(lang["db_lokal"], "db_lokal mit Abschnitten höchstens 5")[1])
    add("")

    add("### 6. Der Abschnittstausch der Vormessung (keine Double-Bridge)")
    add("")
    add("Die Vormessung nannte den Zug „aus A B C D wird A C B D“ Double-Bridge. Er setzt nur drei neue Kanten (der Übergang von D zu A bleibt) und ist ein Abschnittstausch. "
        "Zum Anschluss an die Vormessung ist er mitgemessen (`tausch_global`: drei gleichverteilte Schnitte; `tausch_lokal`: zwei Nachbarabschnitte der Länge höchstens 5); in der App kommt er nicht vor.")
    add("")
    add("| Zelle | tausch_global: verschiedene Endpunkte | tausch_lokal: verschiedene Endpunkte | tausch_lokal geteilt durch tausch_global (Median) | Vertrauensbereich | mehr / gleich / weniger | tausch_global geteilt durch db_global (Median) | kick_2opt geteilt durch tausch_global (Median) |")
    add("|---|---|---|---|---|---|---|---|")
    kg, kl = M.ils_schluessel("tausch_global", 5, M.KURZ), M.ils_schluessel("tausch_lokal", 5, M.KURZ)
    kd = M.ils_schluessel("db_global", 5, M.KURZ)
    kk = M.ils_schluessel("kick_2opt", 5, M.KURZ)
    import trc_landscape as L  # noqa: E402
    for f, n in M.ZELLEN:
        liste = TB.eintraege(d, "zellen", f, n)
        a = [e["ils"][kg]["verschieden"] for e in liste]
        b = [e["ils"][kl]["verschieden"] for e in liste]
        c = [e["ils"][kd]["verschieden"] for e in liste]
        k2 = [e["ils"][kk]["verschieden"] for e in liste]
        v = [y / x for x, y in zip(a, b)]
        br = L.median_bereich(v)
        add(f"| {TB.zellname(f, n)} | {sp(TB.spanne(a), 1)} | {sp(TB.spanne(b), 1)} | {EV.de(L.median(v))} | "
            + ("nicht bestimmbar" if br is None else f"[{EV.de(br[0])}; {EV.de(br[1])}]")
            + f" | {sum(1 for x, y in zip(a, b) if y > x)} / {sum(1 for x, y in zip(a, b) if y == x)} / {sum(1 for x, y in zip(a, b) if y < x)} | {EV.de(L.median([x / y for x, y in zip(a, c)]))} | {EV.de(L.median([y / x for x, y in zip(a, k2)]))} |")
    return "\n".join(z).rstrip() + "\n"


def in_readme(text: str, neu: str) -> str:
    a, e = text.index(ANFANG), text.index(ENDE)
    return text[:a] + ANFANG + "\n\n" + neu + "\n" + text[e:]


if __name__ == "__main__":
    readme = WURZEL / "README.md"
    neu = block()
    if "--write" in sys.argv:
        readme.write_text(in_readme(readme.read_text(encoding="utf-8"), neu), encoding="utf-8", newline="\n")
        print("README.md: Befund-Block geschrieben")
    elif "--check" in sys.argv:
        text = readme.read_text(encoding="utf-8")
        ok = in_readme(text, neu) == text
        print("ok: Befund-Block stimmt" if ok else "ABWEICHUNG im Befund-Block")
        sys.exit(0 if ok else 1)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(neu)
