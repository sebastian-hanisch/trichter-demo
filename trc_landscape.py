"""Landschaft der Rundtour unter 2-opt: Stichproben von Endpunkten, Fitness-Distanz-Korrelation, Gruppen, vollständige Aufzählung.

Begriffe dieser Demo:
* **Endpunkt**: die Tour, in der ein Abstieg oder eine iterierte Lokalsuche endet (ein lokales 2-opt-Optimum).
* **Fitness-Distanz-Korrelation (FDC)**: Pearson-Korrelation zwischen Tourlänge und Kantenabstand zur Referenztour, gerechnet über die
  verschiedenen Endpunkte ohne die Referenz selbst; mit weniger als 4 solchen Endpunkten oder ohne Streuung „nicht definiert“ (None).
* **Gruppe**: Zusammenhangskomponente der verschiedenen Endpunkte, wenn zwei Endpunkte verbunden sind, sobald ihr Kantenabstand
  höchstens die Schwelle s ist (s >= 3). **Große Gruppe**: mindestens der Mindestanteil der Läufe endet in ihr.
"""

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

import trc_basis as B
import trc_search as S
import trc_tour as T
from trc_rng import SplitMix64

FDC_MINDESTZAHL = 4
SCHWELLE_MIN = 3
VERFAHREN_ABSTIEG, VERFAHREN_ILS_START, VERFAHREN_ILS_STOERUNG = 0, 1, 2


@dataclass(frozen=True)
class Stichprobe:
    """Verschiedene Endpunkte einer Serie von Läufen, in der Reihenfolge ihres ersten Auftretens."""

    touren: tuple        # kanonische Touren
    haeufigkeit: tuple   # Läufe je Endpunkt
    laengen: tuple
    auswertungen: int    # Summe über alle Läufe (Zählweise voll)

    @property
    def laeufe(self) -> int:
        return sum(self.haeufigkeit)

    @property
    def verschieden(self) -> int:
        return len(self.touren)

    def beste(self):
        """(Länge, Tour) des kürzesten Endpunkts; bei Gleichstand der zuerst gefundene."""
        k = min(range(len(self.touren)), key=lambda i: (self.laengen[i], i))
        return self.laengen[k], self.touren[k]


def _sammle(ergebnisse, auswertungen: int) -> Stichprobe:
    zaehler, laengen = {}, {}
    for tour, lang in ergebnisse:
        zaehler[tour] = zaehler.get(tour, 0) + 1
        laengen[tour] = lang
    touren = tuple(zaehler)
    return Stichprobe(touren, tuple(zaehler[t] for t in touren), tuple(laengen[t] for t in touren), auswertungen)


def abstiege(d: np.ndarray, instanz_id: int, zahl: int) -> Stichprobe:
    """`zahl` steilste Abstiege von Zufallstouren; Lauf r nutzt den Zufalls-Seed lauf_seed(Instanz, 0, r)."""
    n = len(d)
    ctx = S.kontext(n)
    ergebnisse, auswertungen = [], 0
    for r in range(zahl):
        t = S.zufallstour(SplitMix64(B.lauf_seed(instanz_id, VERFAHREN_ABSTIEG, r)), n)
        auswertungen += S.auswertungen_abstieg(S.abstieg(t, d, ctx), n)
        ergebnisse.append((T.kanonisch(t), S.laenge(t, d)))
    return _sammle(ergebnisse, auswertungen)


def ils_laeufe(d: np.ndarray, instanz_id: int, operator: str, w: int, stoerungen: int, laeufe: int) -> Stichprobe:
    """`laeufe` iterierte Lokalsuchen. Lauf r startet für jeden Operator von derselben Zufallstour (gepaarter Vergleich);
    die Störungen kommen aus einem eigenen Strom je Operator und Abschnittslänge."""
    n = len(d)
    strom = VERFAHREN_ILS_STOERUNG + 100 * S.OPERATOREN_ALLE.index(operator) + (w if operator.endswith("_lokal") else 0)
    ergebnisse, auswertungen = [], 0
    for r in range(laeufe):
        start = S.zufallstour(SplitMix64(B.lauf_seed(instanz_id, VERFAHREN_ILS_START, r)), n)
        tour, lang, kosten = S.ils(d, start, SplitMix64(B.lauf_seed(instanz_id, strom, r)), operator, w, stoerungen)
        auswertungen += kosten
        ergebnisse.append((tour, lang))
    return _sammle(ergebnisse, auswertungen)


def pearson(x, y):
    """Pearson-Korrelation; None, wenn eine der Reihen keine Streuung hat oder weniger als zwei Werte vorliegen."""
    n = len(x)
    if n < 2 or n != len(y):
        return None
    mx, my = math.fsum(x) / n, math.fsum(y) / n
    sxx = math.fsum((a - mx) ** 2 for a in x)
    syy = math.fsum((b - my) ** 2 for b in y)
    if sxx <= 0.0 or syy <= 0.0:
        return None
    sxy = math.fsum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sxx * syy)


def fdc(laengen, abstaende, mindestzahl: int = FDC_MINDESTZAHL):
    """FDC über die Endpunkte mit Abstand > 0 zur Referenz; None („nicht definiert“) bei weniger als `mindestzahl` Punkten oder ohne Streuung."""
    paare = [(float(l), float(a)) for l, a in zip(laengen, abstaende) if a > 0]
    if len(paare) < mindestzahl:
        return None
    return pearson([p[1] for p in paare], [p[0] for p in paare])


@dataclass(frozen=True)
class Kennzahlen:
    laeufe: int
    verschieden: int
    treffer: float            # Anteil der Läufe, die in der Referenz enden
    fdc: float | None
    mittel: float             # mittlere Endlänge über die Läufe
    luecke: float             # (mittlere Endlänge / Referenzlänge - 1) in Prozent
    gemeinsame_kanten: float  # mittlerer Anteil gemeinsamer Kanten mit der Referenz, über die Läufe
    auswertungen_je_lauf: float
    abstaende: tuple          # Kantenabstand jedes verschiedenen Endpunkts zur Referenz


def kennzahlen(probe: Stichprobe, referenz, referenz_laenge: float) -> Kennzahlen:
    n = len(referenz)
    abst = [int(a) for a in T.abstaende_zu(probe.touren, referenz, n)]
    laeufe = probe.laeufe
    treffer = sum(h for h, a in zip(probe.haeufigkeit, abst) if a == 0) / laeufe
    mittel = math.fsum(h * l for h, l in zip(probe.haeufigkeit, probe.laengen)) / laeufe
    mittlerer_abstand = sum(h * a for h, a in zip(probe.haeufigkeit, abst)) / laeufe
    return Kennzahlen(laeufe, probe.verschieden, treffer, fdc(probe.laengen, abst), mittel, 100.0 * (mittel / referenz_laenge - 1.0),
                      1.0 - mittlerer_abstand / n, probe.auswertungen / laeufe, tuple(abst))


def komponenten(paare: np.ndarray, schwelle: int) -> list:
    """Nummer der Zusammenhangskomponente je Endpunkt (Vereinigungs-Suche); verbunden heißt Kantenabstand <= schwelle.

    Die Nummern laufen ab 0 in der Reihenfolge des ersten Endpunkts jeder Komponente."""
    if schwelle < SCHWELLE_MIN:
        raise ValueError("Schwelle unter 3 Kanten: zwei 2-opt-Optima verschiedener Länge haben nie Kantenabstand 2 (das wären Nachbarn), bei paarweise verschiedenen Tourlängen gruppiert eine solche Schwelle nichts")
    m = len(paare)
    eltern = list(range(m))

    def wurzel(i):
        while eltern[i] != i:
            eltern[i] = eltern[eltern[i]]
            i = eltern[i]
        return i

    zeilen, spalten = np.nonzero(np.triu(paare <= schwelle, 1))
    for i, j in zip(zeilen.tolist(), spalten.tolist()):
        a, b = wurzel(i), wurzel(j)
        if a != b:
            eltern[max(a, b)] = min(a, b)
    nummer, marken = {}, []
    for i in range(m):
        marken.append(nummer.setdefault(wurzel(i), len(nummer)))
    return marken


@dataclass(frozen=True)
class Gruppenbild:
    schwelle: int
    marken: tuple        # Komponente je Endpunkt
    anteile: tuple       # Anteil der Läufe je Komponente
    grosse: int          # Zahl der Komponenten mit Anteil >= Mindestanteil
    groesste: float      # Anteil der größten Komponente


def gruppenbild(paare: np.ndarray, haeufigkeit, schwelle: int, mindestanteil: float) -> Gruppenbild:
    marken = komponenten(paare, schwelle)
    laeufe = sum(haeufigkeit)
    summe = [0] * (max(marken) + 1 if marken else 0)
    for g, h in zip(marken, haeufigkeit):
        summe[g] += h
    # ganzzahliger Vergleich: Anteil >= Mindestanteil  <=>  Läufe·100 >= Prozent·Summe (keine Rundung an der Grenze)
    prozent = round(mindestanteil * 100)
    grosse = sum(1 for s in summe if s * 100 >= prozent * laeufe)
    return Gruppenbild(schwelle, tuple(marken), tuple(s / laeufe for s in summe), grosse, max(summe) / laeufe if summe else 0.0)


def einzelne_optima_ab(haeufigkeit, mindestanteil: float) -> int:
    """Zahl einzelner Endpunkte, in denen mindestens der Mindestanteil der Läufe endet (keine Gruppierung)."""
    laeufe = sum(haeufigkeit)
    prozent = round(mindestanteil * 100)
    return sum(1 for h in haeufigkeit if h * 100 >= prozent * laeufe)


def kleinster_paarabstand(paare: np.ndarray):
    """(kleinster Kantenabstand zweier verschiedener Endpunkte, Zahl der Paare, Zahl der Paare mit Abstand <= 2)."""
    m = len(paare)
    if m < 2:
        return None, 0, 0
    oben = paare[np.triu_indices(m, 1)]
    return int(oben.min()), int(oben.size), int((oben <= 2).sum())


def mds_lage(paare: np.ndarray) -> np.ndarray:
    """Lage der Endpunkte in der Ebene aus den Paarabständen (klassische mehrdimensionale Skalierung); nur für das Bild."""
    m = len(paare)
    if m == 0:
        return np.zeros((0, 2))
    if m == 1:
        return np.zeros((1, 2))
    p2 = paare.astype(float) ** 2
    j = np.eye(m) - 1.0 / m
    werte, vektoren = np.linalg.eigh(-0.5 * j @ p2 @ j)
    lage = np.zeros((m, 2))
    for spalte, k in enumerate(np.argsort(werte)[::-1][:2]):
        if werte[k] > 1e-12:
            v = vektoren[:, k] * math.sqrt(werte[k])
            lage[:, spalte] = v if v[np.abs(v).argmax()] >= 0 else -v
    return lage


# --------------------------------------------------------------------------------------------------------------------------------------
# Vollständige Aufzählung (n <= 10)


@dataclass(frozen=True)
class Aufzaehlung:
    n: int
    touren: np.ndarray       # alle Touren, kanonisch
    laengen: np.ndarray
    lokal: np.ndarray        # True = lokales 2-opt-Optimum
    nachfolger: np.ndarray   # Index der Tour nach dem steilsten Schritt (Optima zeigen auf sich selbst)
    ziel: np.ndarray         # Index des Optimums, in dem der steilste Abstieg endet
    schritte: np.ndarray     # Schritte bis dorthin
    global_index: int
    abstand_global: np.ndarray  # Kantenabstand jeder Tour zur kürzesten Tour

    @property
    def optima(self) -> list:
        return [int(i) for i in np.flatnonzero(self.lokal)]

    def einzugsgebiet(self, optimum: int) -> int:
        return int((self.ziel == optimum).sum())

    @property
    def erfolg(self) -> Fraction:
        """Anteil der Starttouren, deren steilster Abstieg in der kürzesten Tour endet (exakt)."""
        return Fraction(self.einzugsgebiet(self.global_index), len(self.touren))

    @property
    def auswertungen(self) -> np.ndarray:
        """Auswertungen des Abstiegs von jeder Tour (Zählweise voll: 1 für die Starttour, dann alle Nachbarn je Durchgang)."""
        return 1 + (self.schritte + 1) * T.zahl_nachbarn(self.n)

    @property
    def fdc_alle(self):
        """FDC über ALLE Touren (auch die Referenz mit Abstand 0), wie im Handbeispiel."""
        return pearson([float(a) for a in self.abstand_global], [float(l) for l in self.laengen])

    @property
    def eindeutig(self) -> bool:
        """True, wenn keine zwei Touren gleich lang sind (dann gibt es keine Gleichstände beim Abstieg)."""
        return len(np.unique(self.laengen)) == len(self.laengen)


def aufzaehlung(d) -> Aufzaehlung:
    """Alle Touren, ihre Längen, lokalen Optima und Einzugsgebiete des steilsten Abstiegs (n <= 10)."""
    d = np.asarray(d, dtype=float)
    n = len(d)
    t = T.alle_touren(n).astype(np.int64)
    m = len(t)
    laengen = np.zeros(m)
    for k in range(n):
        laengen = laengen + d[t[:, k], t[:, (k + 1) % n]]
    beste_aenderung = np.full(m, np.inf)
    bester_zug = np.full(m, -1)
    zuege = T.zuege(n)
    for nr, (i, j) in enumerate(zuege):
        a, b, c, e = t[:, i], t[:, i + 1], t[:, j], t[:, (j + 1) % n]
        aenderung = (d[a, c] + d[b, e]) - (d[a, b] + d[c, e])
        besser = aenderung < beste_aenderung          # strikt: bei Gleichstand bleibt der frühere Zug
        beste_aenderung[besser] = aenderung[besser]
        bester_zug[besser] = nr
    lokal = ~(beste_aenderung < -S.EPS)
    schluessel = T.schluessel_matrix(t)
    nachfolger = np.arange(m)
    for nr, (i, j) in enumerate(zuege):
        zeilen = np.flatnonzero((bester_zug == nr) & ~lokal)
        if not len(zeilen):
            continue
        u = t[zeilen].copy()
        u[:, i + 1:j + 1] = u[:, i + 1:j + 1][:, ::-1]
        nachfolger[zeilen] = np.searchsorted(schluessel, T.schluessel_matrix(T.kanonisch_matrix(u)))
    ziel = nachfolger.copy()
    schritte = (~lokal).astype(np.int64)
    while not lokal[ziel].all():
        schritte += ~lokal[ziel]
        ziel = nachfolger[ziel]
    g = int(laengen.argmin())
    nach = np.roll(t, -1, axis=1)
    codes = np.minimum(t, nach) * n + np.maximum(t, nach)
    abstand = n - np.isin(codes, codes[g]).sum(axis=1)
    return Aufzaehlung(n, t, laengen, lokal, nachfolger, ziel, schritte, g, abstand)


def nachbar_index(n: int) -> np.ndarray:
    """Index der 2-opt-Nachbarn jeder Tour in `alle_touren(n)` (Matrix Touren × Züge)."""
    t = T.alle_touren(n).astype(np.int64)
    schluessel = T.schluessel_matrix(t)
    spalten = []
    for i, j in T.zuege(n):
        u = t.copy()
        u[:, i + 1:j + 1] = u[:, i + 1:j + 1][:, ::-1]
        spalten.append(np.searchsorted(schluessel, T.schluessel_matrix(T.kanonisch_matrix(u))))
    return np.stack(spalten, axis=1)


def stoerung_exakt(auf: Aufzaehlung, start: int, k: int) -> dict:
    """Exakte Verteilung (Brüche) des Endpunkts nach k zufälligen 2-opt-Zügen von der Tour `start` und anschließendem steilstem Abstieg."""
    nachbarn = nachbar_index(auf.n)
    zahl = nachbarn.shape[1]
    verteilung = {int(start): Fraction(1)}
    for _ in range(k):
        neu = {}
        for tour, p in verteilung.items():
            for nb in nachbarn[tour].tolist():
                neu[nb] = neu.get(nb, Fraction(0)) + p / zahl
        verteilung = neu
    ende = {}
    for tour, p in verteilung.items():
        o = int(auf.ziel[tour])
        ende[o] = ende.get(o, Fraction(0)) + p
    return ende


# --------------------------------------------------------------------------------------------------------------------------------------
# Statistik über Instanzen


def median(werte) -> float:
    s = sorted(werte)
    m = len(s)
    if not m:
        raise ValueError("leere Liste")
    return float(s[m // 2]) if m % 2 else (s[m // 2 - 1] + s[m // 2]) / 2.0


def median_bereich(werte, niveau: float = 0.95):
    """Vertrauensbereich des Medians aus Ordnungsstatistiken (Vorzeichentest, verteilungsfrei).

    Gewählt wird das engste symmetrische Paar (x_(k), x_(m+1-k)), dessen exakte Überdeckung 1 - 2·P(Bin(m, 1/2) <= k-1) mindestens
    `niveau` ist. Rückgabe (unten, oben, Überdeckung); None, wenn auch das weiteste Paar (Minimum, Maximum) das Niveau nicht erreicht."""
    s = sorted(werte)
    m = len(s)
    bestes = None
    kumuliert = Fraction(0)
    for k in range(1, m // 2 + 1):
        kumuliert += Fraction(math.comb(m, k - 1), 2 ** m)   # P(X <= k-1)
        deckung = 1 - 2 * kumuliert
        if deckung >= Fraction(niveau).limit_denominator(10 ** 6):
            bestes = (float(s[k - 1]), float(s[m - k]), float(deckung))
        else:
            break
    return bestes
