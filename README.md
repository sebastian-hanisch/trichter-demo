# Ein Tal oder mehrere Trichter? – Streamlit-Demo

<!-- TODO nach dem Deploy: direkt hierher den Live-Link setzen (Leerzeile davor und danach):
**[→ Demo live ausprobieren](https://sebastianhanisch-trichter-demo.streamlit.app/)** -->

Demo der Reihe **„Landschaften, Einstellung und Vergleich“** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (Bereich Optimierung, Feld Metaheuristiken und Suche). Sie ist das vierte Stück der Reihe. Das Stück zu den Einzugsgebieten fragt, wohin ein Abstieg führt, und behandelt die lokalen Optima als einzelne Ziele: es genügt dort zu wissen, wie viele es sind und wie groß ihre Einzugsgebiete sind. Diese Annahme hebt die Demo hier auf (Kante `fix`): sie nimmt die Endpunkte als gegeben und misst, **wie sie zueinander liegen**. Zum Stück über die Rauigkeit ist sie ein Kontrast (Kante `kontrast`): dort wird lokal gemessen (Korrelation entlang einer Wanderung), hier global (Lage der Optima zueinander). Ob die hier gemessenen Merkmale bei der Wahl eines Verfahrens helfen, prüft diese Demo nicht; das ist Sache des späteren Stücks zum Auswählen, und bis dahin gilt es als **nicht gesichert**.

Das Vehikel ist die Lieferroute als Rundtour: n Orte in der Ebene, Euklid-Entfernungen, gesucht ist die kürzeste geschlossene Tour. Alle Instanzen sind erfunden (keine reale Datenquelle). Nachbarschaft ist **2-opt**, Abstiegsregel der **steilste Abstieg** (Steepest Descent, auch Best Improvement), Zählweise **voll**. Nichts hier ist neu: Kantenabstand, Fitness-Distanz-Korrelation und die Frage „Tal oder Trichter“ sind Lehrbuch und Forschung (Abschnitt Quellen); neu ist nur die Vorführung mit Zähleinheiten und Gegenproben.

## Kernfrage

Liegen die lokalen 2-opt-Optima einer Rundtour wie in **einem Tal** (je näher an der besten Tour, desto kürzer) oder in **mehreren Trichtern** (getrennten Gruppen von Optima)? Und was ändert der Störoperator (Perturbation) einer Iterated Local Search (ILS, iterierte Lokalsuche) an dem Bild?

„Trichter“ meint hier eine **Gruppe nahe beieinanderliegender lokaler Optima**. In `genetic-algorithm-demo` und `cma-es-demo` bezeichnet dasselbe Wort den Einzugsbereich einer Mulde; das ist hier nicht gemeint. Die Fitness-Distanz-Korrelation gibt es im Portfolio schon in `deception-maze-demo` (Luftlinie gegen wahren Weg im Labyrinth): dasselbe Maß in einer anderen Aufgabe, der Abstand ist dort ein Weg, hier ein Kantenabstand zwischen Touren.

**Befund, mit seinen Voraussetzungen** (eigene Umsetzung; Rundtour mit 2-opt, steilster Abstieg mit Gleichstandsregel „erster Zug in fester Reihenfolge“, Zählweise voll; erfundene Instanzen der Familien gleichverteilt und geclustert mit n = 30 und 40, je 20 Instanzen je Zelle, 200 Abstiege von Zufallstouren je Instanz; Referenz = kürzeste Tour aller Stichproben der Instanz, nicht bewiesen optimal; Zähleinheit Instanz):

1. **Tal ja, im Sinn positiver FDC gegen die beste gefundene Tour.** Die FDC ist in 80 von 80 Instanzen positiv (Median je Zelle 0,55 bis 0,66, einzelne Instanzen 0,24 bis 0,87), in der Gegenprobe mit 40 weiteren Instanzen in 40 von 40. Bei n = 60 ist sie in 40 von 40 Instanzen positiv, bei n = 20 in 38 von 39 Instanzen mit definierter FDC (eine gleichverteilte Instanz hat −0,64, in einer geclusterten ist sie nicht definiert).
2. **Mehrere Trichter: nicht belegt.** Bei einer Schwelle von 3 Kanten hat eine Instanz 0 bis 3 große Gruppen, bei 4 Kanten 0 bis 3, ab 7 Kanten hat jede der 80 Instanzen genau eine (Gegenprobe: ab 6 Kanten). Die Zahl der Gruppen hängt hier von Schwelle und Mindestanteil ab. Unter 3 Kanten lässt sich bei paarweise verschiedenen Tourlängen nichts gruppieren: unter 489 040 Paaren verschiedener Endpunkte hatte keines einen Kantenabstand unter 3.
3. **Der Störoperator ändert die Stichprobe, aber schwächer als geplant.** Mit kurzer Iterated Local Search (2·n Störungen, 60 Läufe) endet `db_lokal` mit Abschnitten höchstens 3 im Median je Zelle in dem 1,17- bis 1,67-Fachen der verschiedenen Touren von `db_global` (mehr in 64 von 80 Instanzen, Vertrauensbereich des Medians in 3 von 4 Zellen ganz über 1). Mit Abschnitten höchstens 5 ist es das 1,00- bis 1,15-Fache (mehr in 48 von 80, in keiner der 4 Zellen ganz über 1), mit höchstens 8 das 0,88- bis 1,00-Fache. `kick_2opt` endet in weniger verschiedenen Touren als `db_global` (Median des Verhältnisses 0,60 bis 0,87 je Zelle; der Vertrauensbereich liegt in 3 von 4 Zellen ganz unter 1).
4. **Die längere Suche wirkt auf die Zahl verschiedener Endpunkte stärker als der Operator, bei 4,6-fachem Aufwand.** 10·n statt 2·n Störungen senken die Zahl verschiedener Endpunkte in 80 von 80 Instanzen (`db_global`) und in 79 von 80 (`db_lokal` mit Abschnitten höchstens 5); die Auswertungen je Lauf steigen im Median je Zelle auf das 4,6- bis 4,7-Fache. Verglichen wird also bei 4,6-fachem Aufwand; die Operatoren stehen bei gleichem Aufwand nebeneinander (Punkt 3).
5. **Die Planzahl „etwa das Doppelte“ galt einem anderen Zug.** Die Vormessung nannte einen Abschnittstausch (drei neue Kanten) Double-Bridge. Mit diesem Zug ist der Faktor lokal gegen global hier 1,65 bis 2,63 je Zelle (mehr in 77 von 80 Instanzen); mit der echten Double-Bridge (in der Regel vier neue Kanten) gilt Punkt 3.

Was die Demo damit sagen darf: „Tal im Sinn positiver FDC“ und „die Zahl der Gruppen hängt an der Schwelle“. Was sie nicht sagt: „Big Valley gilt“, „es gibt mehrere Trichter“ oder „es gibt keine“. Aussagen über den Nutzen dieser Merkmale für die Wahl eines Verfahrens sind nicht gesichert.

## Befunde und Korrekturen gegenüber der Vormessung

Die Planung stützte sich auf Vormessungen mit dem Zufallsgenerator von numpy und eigenen Instanzen (Kürzel V3, L30, L40, K4 in der Planung). Der Bau hat mit den Instanzen der gemeinsamen Basis der Reihe (ganzzahlige Koordinaten, SplitMix64) neu gemessen. Die geclusterte Familie ist eine andere als in der Vormessung (hier mindestens zwei Zentren, je zehn Orte eines, Streuung 400 von 10 000; dort je acht Orte ein Zentrum, Streuung 0,03), absolute Zahlen sind darum nicht bitgleich vergleichbar; verglichen werden Vorzeichen, Größenordnungen und Zählungen.

| Aussage der Planung (Vormessung) | Neumessung |
|---|---|
| FDC der Abstiege: Median je Zelle 0,54 bis 0,71, einzelne Instanzen 0,17 bis 0,88, positiv in 40 von 40 (je 10 Instanzen) | Median je Zelle 0,55 bis 0,66, einzelne Instanzen 0,24 bis 0,87, positiv in 80 von 80 (je 20 Instanzen): **bestätigt** |
| verschiedene Endpunkte unter 200 Abstiegen (Median): 94 / 160 gleichverteilt, 43 / 130 geclustert (n = 30 / 40) | 65 / 156 gleichverteilt, 58 / 110 geclustert: gleiche Größenordnung, andere Instanzen |
| mittlere Endlänge über der Referenz: 3,93 / 5,26 % gleichverteilt, 1,39 / 1,22 % geclustert | 4,23 / 5,41 % gleichverteilt, 1,65 / 2,01 % geclustert (andere geclusterte Familie) |
| Auswertungen je Abstieg: 10 320 / 11 157 (n = 30), 26 644 / 28 033 (n = 40) | 10 502 / 10 852 (n = 30), 26 578 / 28 078 (n = 40), hier mit der Starttour gezählt (je Abstieg 1 mehr als in der Vormessung): **bestätigt** |
| große Gruppen bei 3 Kanten: Median je Zelle 1 bis 2, je Instanz 0 bis 4 | Median je Zelle 1,0 bis 2,0, je Instanz 0 bis 3 (Gegenprobe: 0 bis 4) |
| große Gruppen bei 4 Kanten: Median 1, je Instanz 1 bis 2 | Median 1,0, je Instanz **0 bis 3** (eine Instanz ohne große Gruppe, eine mit drei) |
| ab 7 Kanten in allen 40 Instanzen genau eine große Gruppe | ab 7 Kanten in allen 80 Instanzen genau eine (Gegenprobe: ab 6): **bestätigt** |
| Anteil der größten Gruppe bei 0,2·n Kanten: Median 99 bis 100 % | Median 98 % bis 100 % |
| 0 von 277 828 Paaren verschiedener Endpunkte mit Kantenabstand höchstens 2 | 0 von 489 040 (Gegenprobe: 0 von 292 824): **bestätigt** |
| bei n bis 10 je Instanz 1 bis 4 lokale Optima (52 Instanzen, zwei Familien), mit drei Familien und 270 Instanzen 1 bis 14 | 1 bis 6 (100 Instanzen, zwei Familien), 1 bis 9 (200 Instanzen, vier Familien): keine Obergrenze, wie geplant gesagt |
| **`db_lokal` endet in etwa doppelt so vielen verschiedenen Touren wie `db_global`** (Band 1,3 bis 2,8 über drei Rechnungen; mehr in 33 von 40 und in 92 von 100 Instanzen) | **Für die echte Double-Bridge nicht bestätigt:** 1,00- bis 1,15-Faches bei Abschnitten höchstens 5, mehr in 48 von 80 Instanzen, Vertrauensbereich in keiner der 4 Zellen ganz über 1. Der Zug der Vormessung („aus A B C D wird A C B D“) setzt nur drei neue Kanten und ist ein Abschnittstausch; mit ihm sind es 1,65 bis 2,63 (mehr in 77 von 80): **für jenen Zug bestätigt** |
| der Faktor hängt an der Abschnittslänge: 2,88 / 2,06 / 1,55 bei höchstens 3 / 5 / 8 (gleichverteilt, n = 30) | Richtung bestätigt, Höhe nicht: 1,58 / 1,15 / 1,00 mit der echten Double-Bridge (gleichverteilt, n = 30) |
| `kick_2opt` endet in mehr verschiedenen Touren als `db_global`: 1,50 / 1,25 / 1,58 / 1,00 | **Gegen die echte Double-Bridge gedreht:** 0,83 / 0,60 / 0,87 / 0,62 (weniger). Gegen den Abschnittstausch der Vormessung: 1,67 / 1,00 / 1,88 / 1,21 (wie geplant) |
| der Unterschied der FDC zwischen den Operatoren wechselt das Vorzeichen | als Zählung: bei Abschnitten höchstens 5 ist die FDC in 69 Instanzen für beide Operatoren definiert und in 36 davon bei `db_lokal` höher: **bestätigt** |
| 10·n statt 2·n Störungen: weniger verschiedene Endpunkte in 78 von 80 Fällen, Kosten das 4,6-Fache | weniger in 159 von 160 Fällen (80 und 79 von je 80), das 4,6- bis 4,7-Fache: **bestätigt** |
| Läufe in der Referenz, `db_global`, kurze ILS: 73 % (gleichverteilt, n = 30), 52 % (n = 40), gemessen mit dem Abschnittstausch | 71 % und 38 % mit der echten Double-Bridge |
| `hill-climbing-demo`: 74 % gemeinsame Kanten mit der besten Tour, 99 von 100 Optima verschieden (dort erste Verbesserung, 100 Abstiege) | 72 % [70; 80] gemeinsame Kanten, 198 [182; 200] von 200 Endpunkten verschieden (hier steilster Abstieg, 200 Abstiege, Median [kleinster; größter Wert] über dieselben fünf Instanzen) |

**Was sich an der Kernaussage ändert.** „Tal ja, mehrere Trichter nicht belegt“ bleibt. „Der Störoperator verdoppelt die Zahl verschiedener Endpunkte“ gilt für die echte Double-Bridge nicht; die lokale Fassung streut nur mit sehr kurzen Abschnitten (höchstens 3) in 3 von 4 Zellen belegt breiter. Dass die längere Suche (bei 4,6-fachem Aufwand) die Zahl verschiedener Endpunkte stärker senkt, als der Operatorwechsel sie bei gleichem Aufwand verschiebt, ist bestätigt. Warum der Abschnittstausch den Unterschied lokal gegen global stärker zeigt als die Double-Bridge, ist nicht gemessen.

## Modell

Vollständig im Expander „📐 Mathematische Formulierung“ der App. Kurz:

* **Instanz:** n Orte, symmetrische Entfernungen. Familien der gemeinsamen Basis der Reihe (`trc_basis.py`, unveränderte Kopie): **gleichverteilt** (ganzzahlige Koordinaten in 0 bis 9999) und **geclustert** (max(2, n // 10) Zentren, Normalstreuung 400). Dazu die fünf festen Instanzen der `hill-climbing-demo` (Depot in der Mitte und 60 gleichverteilte Stopps in 100 × 100 km, deren Zufalls-Seeds 100000 bis 100004), als Zahlen eingefroren; für weniger als 61 Orte gelten das Depot und die ersten n − 1 Stopps. Die Familien Gitter und Straßennetz der Basis kommen nur in der Aufzählung vor.
* **Tour und Nachbarschaft:** Es gibt (n − 1)!/2 verschiedene Rundtouren. Ein 2-opt-Zug kehrt einen Abschnitt um und ersetzt zwei Kanten; jede Tour hat n(n − 3)/2 Nachbarn (n = 5: 5, n = 30: 405, n = 40: 740).
* **Lokales Optimum:** kein Nachbar ist strikt kürzer (Längenänderung unter −10⁻⁹). **Steilster Abstieg:** immer der Zug mit der größten Verkürzung; bei Gleichstand der erste in der festen Reihenfolge (erste Position aufsteigend, dann zweite). Die Tour am Ende heißt **Endpunkt**.
* **Zählweise voll:** jede Bewertung eines Nachbarn zählt eine **Auswertung**; jeder Schritt bewertet alle Nachbarn, keine Listen, keine Warteschlange. Die Bewertung einer vollständigen Starttour zählt ebenfalls 1 (Regel der Reihe, Kopf von `trc_basis.py`). Ein Abstieg mit k Schritten kostet darum 1 + (k + 1) · n(n − 3)/2 Auswertungen; in der Iterated Local Search ist jede gestörte Tour die Starttour ihres Abstiegs und zählt 1.
* **Kantenabstand:** n minus die Zahl gemeinsamer ungerichteter Kanten zweier Touren (0 bis n). Zwei 2-opt-Nachbarn haben Abstand 2, und zwei Touren im Abstand 2 sind immer 2-opt-Nachbarn (für n = 5 bis 9 aufgezählt, für größere n aus einem kurzen Argument im Expander). Zwei verschiedene lokale Optima verschiedener Länge haben darum mindestens Abstand 3.
* **Referenz:** bis 15 Orte die per Bellman-Held-Karp bewiesen kürzeste Tour (dynamische Programmierung über Teilmengen; nicht die Held-Karp-Schranke), darüber die **beste gefundene** Tour aller Stichproben der Instanz, **nicht bewiesen optimal**.
* **Fitness-Distanz-Korrelation (FDC):** Pearson-Korrelation zwischen Tourlänge und Kantenabstand zur Referenz über die **verschiedenen** Endpunkte ohne die Referenz selbst (jeder Endpunkt zählt einmal). Mit weniger als 4 solchen Endpunkten oder ohne Streuung ist sie **nicht definiert** (nicht 0, nicht 1). Positiv heißt: näher an der Referenz ist im Mittel kürzer.
* **Gruppe:** Zusammenhangskomponente des Graphen, in dem zwei verschiedene Endpunkte verbunden sind, wenn ihr Kantenabstand höchstens die Schwelle s ist (s mindestens 3). **Große Gruppe:** mindestens 10 % der Abstiege enden in ihr (in der App 5 bis 20 %). Das ist **nicht** das Local Optima Network der Literatur (dort sind die Kanten Übergänge durch Störung).
* **Iterated Local Search (ILS):** Abstieg von einer Zufallstour, dann L-mal Störung, Abstieg und Annahme, wenn die neue Tour nicht länger ist; L = 2·n (kurz) oder 10·n (lang). Jeder Lauf startet für alle Operatoren von derselben Zufallstour.
* **Störoperatoren:** `db_global` (Double-Bridge: drei gleichverteilte Schnitte zerlegen die Tour in A B C D, zusammengesetzt wird A D C B; in der Regel vier Kanten neu), `db_lokal` (dieselbe Bewegung in einem kurzen Stück: drei aufeinanderfolgende Abschnitte der Länge 1 bis w werden in umgekehrter Reihenfolge eingesetzt, w = 3, 5 oder 8; in der Regel vier Kanten neu in einem Fenster von höchstens 3·w Orten), `kick_2opt` (drei zufällige 2-opt-Züge). Sind bei einer Double-Bridge zwei benachbarte Abschnitte je einen Ort lang, fällt eine neue Kante auf eine alte, und es sind nur drei (selten nur zwei) Kanten neu. Nachgezählt bei n = 30 mit je 40.000 Ziehungen: vier neue Kanten bei `db_global` in rund 97 % der Züge, bei `db_lokal` mit w = 3 in rund 82 %, mit w = 5 in rund 93 %, mit w = 8 in rund 97 %. Die Operator-Zahlen gelten für diese Operatoren, nicht für eine Double-Bridge mit garantiert vier neuen Kanten.

## Methodik

* **Aufzählung (n bis 10):** alle Touren, ihre Längen, alle Längenänderungen als Matrizenrechnung; daraus lokale Optima, der steilste Abstieg von jeder Tour und die Einzugsgebiete. Das Handbeispiel (5 Orte, erfundene ganzzahlige Entfernungen) ist vollständig in Brüchen nachgerechnet.
* **Stichprobe (n ab 11):** Abstiege von Zufallstouren; Lauf r nutzt einen eigenen Zufalls-Seed `lauf_seed(Instanz, Verfahren, r)` der Basis. Verschiedene Endpunkte werden in ihrer kanonischen Form gezählt (Start bei Ort 0, feste Richtung).
* **Vorgerechnete Messreihen** (`data/trc_messung.json`, erzeugt von `tools/trc_make_messung.py`): 80 Instanzen in vier Zellen (n = 30 und 40, gleichverteilt und geclustert, Instanzen 0 bis 19) mit 200 Abstiegen, sieben kurzen und zwei langen ILS-Serien zu je 60 Läufen; eine **Gegenprobe** mit 40 weiteren Instanzen (Nummern 20 bis 29, andere Instanzen und andere Zufalls-Seeds, ohne lange ILS); 80 Instanzen mit n = 20 und 60 nur mit Abstiegen und einer kurzen ILS; die fünf Instanzen der `hill-climbing-demo`; 200 aufgezählte Instanzen mit n = 8 bis 10.
* **Zähleinheit ist die Instanz:** jede Tabelle nennt Median, kleinsten und größten Wert über die Instanzen einer Zelle. Vergleiche zweier Operatoren sind je Instanz gepaart; der Vertrauensbereich des Medians kommt aus Ordnungsstatistiken (Vorzeichentest, verteilungsfrei, exakte Überdeckung mindestens 95 %: bei 20 Instanzen der 6. bis 15. Wert).
* **Die App** rechnet eine Instanz live (Abstiege, je 20 ILS-Läufe für drei Operatoren, bis 15 Orte Held-Karp) und zeigt daneben die vorgerechneten Tabellen. Jedes Verdikt ist eine reine Funktion in `trc_evaluation.py`.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen dieses Abschnitts stammen aus `data/trc_messung.json` und werden von `tools/trc_readme_block.py` in diese README geschrieben; `tests/test_claims.py` vergleicht den Block Zeile für Zeile mit der Messdatei. Voraussetzungen wie im Abschnitt Kernfrage.

<!-- BEFUNDE:ANFANG (erzeugt von tools/trc_readme_block.py, nicht von Hand ändern) -->

### 1. Aufgezählt (n = 8 bis 10): wenige lokale Optima

Alle Touren aufgezählt, steilster Abstieg von jeder Tour; vier Familien der Reihe (gleichverteilt, geclustert, Gitter mit Rauschen, Straßennetz), je 20 Instanzen bei n = 8 und 9, je 10 bei n = 10.

| n | Instanzen | lokale Optima je Instanz | im Mittel | Instanzen mit genau einem | Abstiege in die kürzeste Tour (Mittel) | FDC über alle Touren |
|---|---|---|---|---|---|---|
| 8 | 80 | 1 bis 6 | 1,68 | 43 | 87 % | 0,38 bis 0,88 |
| 9 | 80 | 1 bis 4 | 1,71 | 34 | 86 % | 0,42 bis 0,78 |
| 10 | 40 | 1 bis 9 | 2,02 | 21 | 87 % | 0,43 bis 0,79 |

| Familie (n = 8 bis 10) | Instanzen | lokale Optima je Instanz | im Mittel | kleinster Anteil der Abstiege in die kürzeste Tour |
|---|---|---|---|---|
| gleichverteilt | 50 | 1 bis 6 | 1,80 | 36 % |
| geclustert | 50 | 1 bis 5 | 1,86 | 41 % |
| Gitter mit Rauschen | 50 | 1 bis 9 | 1,98 | 42 % |
| Straßennetz | 50 | 1 bis 4 | 1,40 | 35 % |

**200 aufgezählte Instanzen mit n = 8 bis 10 (vier Familien):** je Instanz 1 bis 9 lokale Optima, 98 Instanzen haben genau eines; der steilste Abstieg endet im Mittel von 87 % der Starttouren in der kürzesten Tour (kleinster Wert 35 %). Nur gleichverteilt und geclustert (100 Instanzen): 1 bis 6. Das sind Zählungen an diesen Instanzen, keine Obergrenzen. So wenige Optima lassen keine Aussage über Gruppen zu: dafür braucht es größere n.

In allen 200 Instanzen sind die Tourlängen paarweise verschieden (200 von 200); unter den 239 Paaren lokaler Optima ist der kleinste Kantenabstand 3.

### 2. Güte gegen Abstand: positive FDC

200 steilste Abstiege von Zufallstouren je Instanz; Median [kleinster; größter Wert] über die Instanzen einer Zelle. Referenz: kürzeste Tour aller Stichproben der Instanz (nicht bewiesen optimal).

| Zelle | Instanzen | FDC | FDC positiv | verschiedene Endpunkte | mittlere Endlänge über der Referenz in % | Abstiege in der Referenz in % | Auswertungen je Abstieg (Median) |
|---|---|---|---|---|---|---|---|
| gleichverteilt, n = 30 | 20 | 0,64 [0,36; 0,87] | 20 von 20 | 65 [30; 151] | 4,23 [1,77; 7,84] | 18,0 [1,5; 34,0] | 10 502 |
| geclustert, n = 30 | 20 | 0,62 [0,42; 0,77] | 20 von 20 | 58 [12; 133] | 1,65 [0,48; 3,50] | 8,0 [3,0; 60,0] | 10 852 |
| gleichverteilt, n = 40 | 20 | 0,55 [0,24; 0,84] | 20 von 20 | 156 [92; 192] | 5,41 [3,65; 6,34] | 2,2 [0,5; 17,0] | 26 578 |
| geclustert, n = 40 | 20 | 0,66 [0,42; 0,80] | 20 von 20 | 110 [21; 176] | 2,01 [0,77; 5,46] | 6,2 [0,0; 28,0] | 28 078 |
| gleichverteilt, n = 30 (Gegenprobe, Instanzen 20 bis 29) | 10 | 0,65 [0,53; 0,91] | 10 von 10 | 98 [21; 178] | 4,29 [3,68; 7,15] | 11,2 [0,0; 38,5] | 10 286 |
| geclustert, n = 30 (Gegenprobe, Instanzen 20 bis 29) | 10 | 0,68 [0,18; 0,76] | 10 von 10 | 54 [16; 161] | 1,55 [0,60; 3,52] | 18,5 [2,0; 72,0] | 11 012 |
| gleichverteilt, n = 40 (Gegenprobe, Instanzen 20 bis 29) | 10 | 0,58 [0,35; 0,72] | 10 von 10 | 154 [92; 195] | 4,99 [4,17; 6,34] | 3,5 [1,0; 19,0] | 26 600 |
| geclustert, n = 40 (Gegenprobe, Instanzen 20 bis 29) | 10 | 0,64 [0,48; 0,71] | 10 von 10 | 127 [53; 183] | 1,97 [1,05; 3,47] | 2,8 [0,5; 16,0] | 28 162 |
| gleichverteilt, n = 20 (nur Abstiege und kurze ILS mit db_global) | 20 | 0,61 [−0,64; 0,85] | 19 von 20 | 28 [6; 94] | 2,82 [0,43; 4,83] | 28,7 [9,5; 53,5] | 2 669 |
| geclustert, n = 20 (nur Abstiege und kurze ILS mit db_global) | 20 | 0,65 [0,39; 0,92] | 19 von 19 | 15 [4; 49] | 0,85 [0,30; 2,85] | 31,0 [9,0; 83,5] | 2 762 |
| gleichverteilt, n = 60 (nur Abstiege und kurze ILS mit db_global) | 20 | 0,66 [0,52; 0,77] | 20 von 20 | 199 [185; 200] | 6,34 [4,61; 9,20] | 0,0 [0,0; 2,0] | 97 796 |
| geclustert, n = 60 (nur Abstiege und kurze ILS mit db_global) | 20 | 0,66 [0,51; 0,85] | 20 von 20 | 194 [132; 200] | 3,18 [2,39; 4,96] | 0,5 [0,0; 8,5] | 103 050 |
| Instanzen der hill-climbing-demo, n = 61 | 5 | 0,63 [0,58; 0,71] | 5 von 5 | 198 [182; 200] | 7,16 [6,28; 7,54] | 0,0 [0,0; 1,5] | 102 824 |

**80 Instanzen (n = 30 und 40, gleichverteilt und geclustert, je 200 Abstiege):** die FDC ist in 80 Instanzen definiert und in 80 davon positiv; Median je Zelle 0,55 bis 0,66, einzelne Instanzen 0,24 bis 0,87. Das Vorzeichen ist in allen diesen Instanzen dasselbe, die Höhe streut von Instanz zu Instanz. Referenz ist die beste gefundene Tour, nicht bewiesen optimal.

Gegenprobe an den fünf Instanzen der hill-climbing-demo (61 Orte, steilster Abstieg, 200 Abstiege): Anteil gemeinsamer Kanten mit der Referenz 72 [70; 80] %, verschiedene Endpunkte 198 [182; 200] von 200.

### 3. Gruppen: die Zahl hängt an der Schwelle

Große Gruppe = Zusammenhangskomponente mit mindestens 10 % der 200 Abstiege. Je Schwelle: Zahl großer Gruppen als Median [kleinster; größter Wert] über die Instanzen, dahinter der Median des Anteils der größten Gruppe.

| Zelle | einzelne Endpunkte mit mindestens 10 % (keine Gruppierung) | 3 Kanten | 4 Kanten | 5 Kanten | 6 Kanten | 8 Kanten |
|---|---|---|---|---|---|---|
| gleichverteilt, n = 30 | 1,0 [0,0; 4,0] | 2,0 [1; 3], 55 % | 1,0 [1; 2], 91 % | 1,0 [1; 1], 98 % | 1,0 [1; 1], 100 % | 1,0 [1; 1], 100 % |
| geclustert, n = 30 | 1,0 [0,0; 4,0] | 2,0 [1; 3], 64 % | 1,0 [1; 1], 98 % | 1,0 [1; 1], 100 % | 1,0 [1; 1], 100 % | 1,0 [1; 1], 100 % |
| gleichverteilt, n = 40 | 0,0 [0,0; 2,0] | 1,0 [0; 3], 18 % | 1,0 [0; 2], 48 % | 1,0 [1; 2], 74 % | 1,0 [1; 1], 88 % | 1,0 [1; 1], 98 % |
| geclustert, n = 40 | 0,0 [0,0; 3,0] | 1,5 [0; 3], 58 % | 1,0 [1; 3], 87 % | 1,0 [1; 2], 95 % | 1,0 [1; 2], 98 % | 1,0 [1; 1], 100 % |
| gleichverteilt, n = 30 (Gegenprobe) | 1,0 [0,0; 3,0] | 2,0 [1; 4], 42 % | 1,0 [1; 2], 90 % | 1,0 [1; 1], 96 % | 1,0 [1; 1], 99 % | 1,0 [1; 1], 100 % |
| geclustert, n = 30 (Gegenprobe) | 1,0 [0,0; 4,0] | 2,0 [1; 3], 67 % | 1,0 [1; 1], 96 % | 1,0 [1; 1], 99 % | 1,0 [1; 1], 100 % | 1,0 [1; 1], 100 % |
| gleichverteilt, n = 40 (Gegenprobe) | 0,0 [0,0; 1,0] | 2,0 [0; 2], 25 % | 1,0 [0; 2], 50 % | 1,0 [1; 2], 72 % | 1,0 [1; 1], 87 % | 1,0 [1; 1], 98 % |
| geclustert, n = 40 (Gegenprobe) | 0,0 [0,0; 2,0] | 2,0 [0; 4], 41 % | 1,0 [1; 2], 84 % | 1,0 [1; 1], 96 % | 1,0 [1; 1], 98 % | 1,0 [1; 1], 100 % |

**80 Instanzen (n = 30 und 40, je 200 Abstiege, große Gruppe ab 10 % der Abstiege):** bei 3 Kanten je Instanz 0 bis 3 große Gruppen (Median je Zelle 1,0 bis 2,0, Anteil der größten Gruppe im Median 18 % bis 64 %); bei 4 Kanten je Instanz 0 bis 3 große Gruppen (Median je Zelle 1,0, Anteil der größten Gruppe im Median 48 % bis 98 %); bei 0,2·n Kanten je Instanz genau 1 große Gruppe (Median je Zelle 1,0, Anteil der größten Gruppe im Median 98 % bis 100 %). Ab 7 Kanten hat jede der 80 Instanzen genau eine große Gruppe. **Die Zahl der Gruppen hängt hier von Schwelle und Mindestanteil ab; ein klarer Beleg für mehrere getrennte Trichter fehlt in dieser Messung.** Unter 3 Kanten lässt sich bei paarweise verschiedenen Tourlängen nichts gruppieren: unter 489 040 Paaren verschiedener Endpunkte hatten 0 einen Kantenabstand von höchstens 2 (kleinster Abstand 3).

Gegenprobe (40 weitere Instanzen): 292 824 Paare verschiedener Endpunkte, davon 0 mit Kantenabstand höchstens 2 (kleinster Abstand 3); ab 6 Kanten hat jede dieser Instanzen genau eine große Gruppe.

### 4. Störoperator: verschiedene Endpunkte je Operator

Kurze Iterated Local Search (2·n Störungen), 60 Läufe je Instanz und Operator, gleiche Starttouren für alle Operatoren. Verhältnis = verschiedene Endpunkte des genannten Operators geteilt durch die von db_global, je Instanz gepaart; Vertrauensbereich des Medians aus Ordnungsstatistiken (Überdeckung mindestens 95 %).

| Zelle | Operator | verschiedene Endpunkte | Verhältnis zu db_global (Median) | Vertrauensbereich | mehr / gleich / weniger | Läufe in der Referenz in % (Median) |
|---|---|---|---|---|---|---|
| gleichverteilt, n = 30 | db_global | 5,5 [3,0; 13,0] | 1 | - | - | 71 |
| gleichverteilt, n = 30 | db_lokal, Abschnitte höchstens 3 | 9,0 [4,0; 22,0] | 1,58 | [1,29; 1,80] | 16 / 3 / 1 | 54 |
| gleichverteilt, n = 30 | db_lokal, Abschnitte höchstens 5 | 9,0 [3,0; 16,0] | 1,15 | [1,00; 1,50] | 13 / 2 / 5 | 63 |
| gleichverteilt, n = 30 | db_lokal, Abschnitte höchstens 8 | 6,5 [2,0; 16,0] | 1,00 | [0,88; 1,15] | 7 / 5 / 8 | 71 |
| gleichverteilt, n = 30 | kick_2opt | 5,0 [1,0; 12,0] | 0,83 | [0,75; 0,92] | 1 / 3 / 16 | 75 |
| geclustert, n = 30 | db_global | 6,5 [2,0; 15,0] | 1 | - | - | 66 |
| geclustert, n = 30 | db_lokal, Abschnitte höchstens 3 | 9,5 [3,0; 18,0] | 1,30 | [1,08; 1,89] | 15 / 1 / 4 | 57 |
| geclustert, n = 30 | db_lokal, Abschnitte höchstens 5 | 8,0 [3,0; 16,0] | 1,15 | [1,00; 1,50] | 13 / 2 / 5 | 66 |
| geclustert, n = 30 | db_lokal, Abschnitte höchstens 8 | 7,5 [2,0; 13,0] | 1,00 | [0,86; 1,25] | 8 / 5 / 7 | 71 |
| geclustert, n = 30 | kick_2opt | 4,0 [1,0; 10,0] | 0,60 | [0,50; 0,78] | 0 / 0 / 20 | 81 |
| gleichverteilt, n = 40 | db_global | 15,5 [5,0; 31,0] | 1 | - | - | 38 |
| gleichverteilt, n = 40 | db_lokal, Abschnitte höchstens 3 | 27,5 [9,0; 40,0] | 1,67 | [1,33; 1,87] | 20 / 0 / 0 | 16 |
| gleichverteilt, n = 40 | db_lokal, Abschnitte höchstens 5 | 20,0 [7,0; 30,0] | 1,12 | [1,00; 1,33] | 14 / 3 / 3 | 23 |
| gleichverteilt, n = 40 | db_lokal, Abschnitte höchstens 8 | 17,0 [5,0; 25,0] | 1,00 | [0,87; 1,11] | 7 / 4 / 9 | 35 |
| gleichverteilt, n = 40 | kick_2opt | 15,0 [5,0; 32,0] | 0,87 | [0,80; 1,04] | 7 / 1 / 12 | 42 |
| geclustert, n = 40 | db_global | 12,0 [5,0; 32,0] | 1 | - | - | 51 |
| geclustert, n = 40 | db_lokal, Abschnitte höchstens 3 | 13,5 [4,0; 23,0] | 1,17 | [0,80; 1,43] | 13 / 1 / 6 | 43 |
| geclustert, n = 40 | db_lokal, Abschnitte höchstens 5 | 10,5 [4,0; 23,0] | 1,00 | [0,69; 1,17] | 8 / 3 / 9 | 57 |
| geclustert, n = 40 | db_lokal, Abschnitte höchstens 8 | 10,0 [3,0; 27,0] | 0,88 | [0,69; 1,07] | 6 / 3 / 11 | 60 |
| geclustert, n = 40 | kick_2opt | 6,5 [1,0; 17,0] | 0,62 | [0,47; 0,71] | 0 / 1 / 19 | 71 |

**db_lokal mit Abschnitten höchstens 3 gegen db_global (80 Instanzen in 4 Zellen, kurze ILS mit 2·n Störungen, 60 Läufe je Instanz und Operator, gleiche Starttouren):** im Median je Zelle das 1,17- bis 1,67-Fache an verschiedenen Endpunkten; mehr in 64 von 80 Instanzen, gleich viele in 5. Der Vertrauensbereich des Medians liegt in 3 von 4 Zellen ganz über 1. Die FDC der ILS-Endpunkte ist in 69 Instanzen für beide Operatoren definiert und in 36 davon bei db_lokal höher.

**db_lokal mit Abschnitten höchstens 5 gegen db_global (80 Instanzen in 4 Zellen, kurze ILS mit 2·n Störungen, 60 Läufe je Instanz und Operator, gleiche Starttouren):** im Median je Zelle das 1,00- bis 1,15-Fache an verschiedenen Endpunkten; mehr in 48 von 80 Instanzen, gleich viele in 10. Der Vertrauensbereich des Medians liegt in 0 von 4 Zellen ganz über 1. Die FDC der ILS-Endpunkte ist in 69 Instanzen für beide Operatoren definiert und in 36 davon bei db_lokal höher.

**db_lokal mit Abschnitten höchstens 8 gegen db_global (80 Instanzen in 4 Zellen, kurze ILS mit 2·n Störungen, 60 Läufe je Instanz und Operator, gleiche Starttouren):** im Median je Zelle das 0,88- bis 1,00-Fache an verschiedenen Endpunkten; mehr in 28 von 80 Instanzen, gleich viele in 17. Der Vertrauensbereich des Medians liegt in 0 von 4 Zellen ganz über 1. Die FDC der ILS-Endpunkte ist in 64 Instanzen für beide Operatoren definiert und in 25 davon bei db_lokal höher.

Gegenprobe (Instanzen 20 bis 29, je 10 je Zelle), db_lokal mit Abschnitten höchstens 5 gegen db_global: Median des Verhältnisses 1,22 (gleichverteilt, n = 30), 1,00 (geclustert, n = 30), 1,33 (gleichverteilt, n = 40), 0,88 (geclustert, n = 40); mehr in 22 von 40 Instanzen, gleich viele in 8.

### 5. Länge der Iterated Local Search: 2·n gegen 10·n Störungen

| Zelle | Operator | verschiedene Endpunkte 2·n → 10·n (Median) | Läufe in der Referenz 2·n → 10·n (Median) | weniger / gleich / mehr Endpunkte | Auswertungen je Lauf 2·n → 10·n (Median) | Faktor (Median) |
|---|---|---|---|---|---|---|
| gleichverteilt, n = 30 | db_global | 5,5 → 2,0 | 71 % → 96 % | 20 / 0 / 0 | 125 938 → 586 134 | 4,6 |
| geclustert, n = 30 | db_global | 6,5 → 2,0 | 66 % → 96 % | 20 / 0 / 0 | 131 436 → 611 625 | 4,7 |
| gleichverteilt, n = 40 | db_global | 15,5 → 4,0 | 38 % → 83 % | 20 / 0 / 0 | 317 473 → 1 466 612 | 4,6 |
| geclustert, n = 40 | db_global | 12,0 → 3,5 | 51 % → 90 % | 20 / 0 / 0 | 332 292 → 1 540 144 | 4,6 |
| gleichverteilt, n = 30 | db_lokal, Abschnitte höchstens 5 | 9,0 → 4,0 | 63 % → 83 % | 19 / 1 / 0 | 121 065 → 561 084 | 4,6 |
| geclustert, n = 30 | db_lokal, Abschnitte höchstens 5 | 8,0 → 4,0 | 66 % → 88 % | 20 / 0 / 0 | 125 449 → 584 918 | 4,6 |
| gleichverteilt, n = 40 | db_lokal, Abschnitte höchstens 5 | 20,0 → 10,0 | 23 % → 43 % | 20 / 0 / 0 | 298 326 → 1 378 250 | 4,6 |
| geclustert, n = 40 | db_lokal, Abschnitte höchstens 5 | 10,5 → 5,0 | 57 % → 81 % | 20 / 0 / 0 | 306 725 → 1 420 042 | 4,6 |

**10·n statt 2·n Störungen (db_global, 80 Instanzen):** weniger verschiedene Endpunkte in 80 Instanzen, gleich viele in 0; die Auswertungen je Lauf steigen im Median je Zelle auf das 4,6- bis 4,7-Fache.

**10·n statt 2·n Störungen (db_lokal mit Abschnitten höchstens 5, 80 Instanzen):** weniger verschiedene Endpunkte in 79 Instanzen, gleich viele in 1; die Auswertungen je Lauf steigen im Median je Zelle auf das 4,6-Fache.

### 6. Der Abschnittstausch der Vormessung (keine Double-Bridge)

Die Vormessung nannte den Zug „aus A B C D wird A C B D“ Double-Bridge. Er setzt nur drei neue Kanten (der Übergang von D zu A bleibt) und ist ein Abschnittstausch. Zum Anschluss an die Vormessung ist er mitgemessen (`tausch_global`: drei gleichverteilte Schnitte; `tausch_lokal`: zwei Nachbarabschnitte der Länge höchstens 5); in der App kommt er nicht vor.

| Zelle | tausch_global: verschiedene Endpunkte | tausch_lokal: verschiedene Endpunkte | tausch_lokal geteilt durch tausch_global (Median) | Vertrauensbereich | mehr / gleich / weniger | tausch_global geteilt durch db_global (Median) | kick_2opt geteilt durch tausch_global (Median) |
|---|---|---|---|---|---|---|---|
| gleichverteilt, n = 30 | 3,0 [1,0; 9,0] | 7,5 [3,0; 17,0] | 2,50 | [2,00; 3,00] | 19 / 1 / 0 | 0,50 | 1,67 |
| geclustert, n = 30 | 4,0 [1,0; 9,0] | 6,5 [3,0; 13,0] | 1,65 | [1,50; 2,00] | 18 / 2 / 0 | 0,55 | 1,00 |
| gleichverteilt, n = 40 | 8,0 [2,0; 18,0] | 24,0 [6,0; 34,0] | 2,63 | [2,14; 3,43] | 20 / 0 / 0 | 0,53 | 1,88 |
| geclustert, n = 40 | 5,5 [2,0; 14,0] | 8,5 [5,0; 20,0] | 1,83 | [1,40; 2,50] | 20 / 0 / 0 | 0,45 | 1,21 |

<!-- BEFUNDE:ENDE -->

### Handbeispiel (5 Orte, exakt)

Erfundene ganzzahlige Entfernungen d(0,1) = 12, d(0,2) = 11, d(0,3) = 15, d(0,4) = 6, d(1,2) = 4, d(1,3) = 1, d(1,4) = 3, d(2,3) = 9, d(2,4) = 3, d(3,4) = 12. Das ist ein Spielmodell, keine Messung.

| Größe | Wert |
|---|---|
| Touren, Nachbarn je Tour | 12, 5 |
| Längen der 12 Touren | 43, 46, 31, 39, 42, 47, 34, 45, 30, 33, 29, 37 |
| Touren im Kantenabstand 0 / 2 / 3 / 4 / 5 von jeder Tour | 1 / 5 / 5 / 0 / 1 |
| lokale Optima | Länge 29 (kürzeste Tour) und Länge 30, Kantenabstand 3 |
| Einzugsgebiete des steilsten Abstiegs | 10 und 2 Starttouren, Erfolg 5/6 |
| FDC über alle 12 Touren | r² = 243/590, r = +0,6418 |
| mittlere Länge im Abstand 0 / 2 / 3 / 5 zur kürzesten Tour | 29 / 181/5 / 199/5 / 47 |
| Gruppen | Schwelle 3: eine Gruppe mit allen 12 Abstiegen; ohne Gruppierung zwei einzelne Optima mit 10/12 und 2/12 der Abstiege |
| Störung mit k = 1 / 2 / 3 zufälligen 2-opt-Zügen, vom schlechteren Optimum ins kürzeste | 4/5 / 4/5 / 104/125 |
| dieselbe Störung, vom kürzesten Optimum ins schlechtere | 0 / 4/25 / 4/25 |
| nach j = 1 / 2 / 3 Störungen (k = 1, Annahme „nicht länger“) im kürzesten Optimum | 4/5 / 24/25 / 124/125 |
| Auswertungen der 12 Abstiege (Zählweise voll) | 16, 11, 11, 16, 16, 11, 11, 16, 6, 11, 6, 11; zusammen 142, im Mittel 71/6 |

Was das Beispiel zeigt: Ob eine Störung stark genug ist, hängt an der Breite des Einzugsgebiets (ein einzelner Zug verlässt das Gebiet der kürzesten Tour nie). Es zeigt nicht, dass stärkere Störung besser sei (k = 2 trifft so oft wie k = 1).

## Ehrliche Grenzen

* **Ein Tal im Sinn positiver FDC ist kein Beweis für „Big Valley“.** Gemessen ist eine Korrelation über Endpunkte von Zufallsabstiegen an erfundenen Instanzen mit höchstens 61 Orten; die FDC einer einzelnen Instanz streut stark (siehe Tabelle 2).
* **„Mehrere Trichter gibt es“ steht hier ebenso wenig wie „es gibt keine“.** Die Zahl der Gruppen ist eine Eigenschaft von Schwelle und Mindestanteil. Berichte über mehrere Trichter (Hains u. a. unter 2-opt nahe dem Optimum; Ochoa und Veerapen mit Chained Lin-Kernighan und Local Optima Networks) messen anders als diese Demo: die Messungen sind nicht dieselben; ein Widerspruch ist hier nicht gezeigt.
* **Die Referenz ist über 15 Orten nicht bewiesen optimal.** FDC, Trefferanteil und Lücke beziehen sich dann auf die beste gefundene Tour.
* **Bei n = 60 sind fast alle Endpunkte verschieden** (im Median 199 von 200 gleichverteilt und 194 von 200 geclustert, Tabelle 2). Die Zahl verschiedener Endpunkte ist dort eine Untergrenze der Zahl der Optima, keine Schätzung.
* **Die Operator-Zahlen gelten für die gemessene Regel:** ILS mit Annahme „nicht länger“, 2·n oder 10·n Störungen, 60 Läufe, die drei genannten Operatoren mit ihren Abschnittslängen. Welche Störung bei gleichem Aufwand die kürzeste Tour am häufigsten liefert, ist nicht gemessen; Tabelle 4 nennt je Operator den Anteil der Läufe, die in der Referenz enden (beste gefundene Tour, ab n = 16 nicht bewiesen optimal).
* **Die live gerechnete Instanz der App ist ein Beispiel** (20 ILS-Läufe je Operator); belegt sind nur die vorgerechneten Tabellen.
* **Plattform:** Die Messdatei ist auf Windows mit Python 3.14 gerechnet. Die Tests rechnen einzelne Datensätze neu und vergleichen als Band; ob eine vollständige Neurechnung unter Linux bitgleich ist, ist nicht geprüft.

## Befunde und Korrekturen gegenüber dem Plan

1. **Störoperatoren.** Der Plan beschreibt `db_global` und `db_lokal` als Double-Bridge; der Code der Vormessung setzte „A C B D“ zusammen, das sind drei neue Kanten (Abschnittstausch). Die Demo nutzt die echte Double-Bridge („A D C B“, in der Regel vier neue Kanten) und für `db_lokal` drei statt zwei kurze Abschnitte. Der Zug der Vormessung ist zum Anschluss mitgemessen (Tabelle 6), kommt in der App aber nicht vor.
2. **Instanzen.** Statt des Generators der Vormessung gilt die gemeinsame Basis der Reihe (ganzzahlige Koordinaten, SplitMix64). Die geclusterte Familie hat dadurch andere Parameter.
3. **Instanz der hill-climbing-demo.** Statt einer wortgleichen Kopie von `hc_scenario.py` (jene Datei nutzt den Zufallsgenerator von numpy und ein eigenes Konstantenmodul) sind die Koordinaten der fünf Instanzen eingefroren (`tools/trc_make_hc.py`). Für weniger als 61 Orte gilt ein Anfangsstück; das ist dann nicht mehr die Instanz jener Demo. Ob deren Angabe „99 von 100“ an einer oder an fünf Instanzen gemessen ist, sagt ihre README nicht eindeutig; die Gegenprobe hier nennt alle fünf.
4. **Regler.** Kein Wahlregler für den Operator (die App zeigt alle drei nebeneinander), keine Wahl der Referenz (bis 15 Orte stehen beide nebeneinander), Schwelle fest von 3 bis 15 Kanten statt bis 0,25·n, Aufzählung in der App bis 9 Orte (10 Orte nur vorgerechnet), eine Instanz live und 20 je Zelle vorgerechnet statt eines Reglers für die Zahl der Instanzen.
5. **Vertrauensbereich** des Medians aus Ordnungsstatistiken statt aus einem Bootstrap (braucht keinen Zufall und ist exakt).
6. **Gruppen** per eigener Vereinigungs-Suche; `scipy` und `networkx` dienen nur in den Tests als Orakel. Die Lage im Abstandsgraphen kommt aus einer klassischen mehrdimensionalen Skalierung.
7. **Zählung.** Es gilt die Regel der Reihe: die Bewertung der Starttour zählt 1, ein Abstieg kostet 1 + (Schritte + 1) · n(n − 3)/2 Auswertungen. Das Handbeispiel des Plans rechnet ohne die Starttour (130 statt 142 Auswertungen für die 12 Abstiege); die Zahlen der Vormessung sind ebenfalls ohne sie gezählt (Unterschied je Abstieg 1, je ILS-Lauf 1 + 2·n bzw. 1 + 10·n).
8. **Zahl der Instanzen.** 20 je Zelle (Empfehlung des Plans) und 10 je Zelle als Gegenprobe; dazu n = 20 und 60 nur mit Abstiegen.
9. **Kein Experiment zur Zählweise** (wie im korrigierten Plan): die Seite hat vier Experimente, einen Abschnitt zu den Grenzen und keinen Umschalter.

## Bewusst nicht enthalten / nicht gemessen

* 🚧 **Local Optima Network** (Knoten = Optima, Kanten = Übergänge durch Störung) und Nearest-Better-Netz: nicht gemessen. Ohne sie bleibt „Trichter“ hier eine Eigenschaft eines Abstandsgraphen mit Schwelle.
* 🚧 **Größere und strukturierte Instanzen** (n ab 100, Gitter und Straßennetz in der Stichprobe): nicht gemessen.
* 🚧 **Andere Zählweisen** (Listen, Warteschlange): kein Umschalter in dieser Demo, keine Zahlen; Eigentümer der Definitionen und des Umschalters ist das Stück der Reihe zu den Nachbarschaften.
* 🚧 **Andere Nachbarschaften** (Or-opt, 3-opt, Lin-Kernighan) und **erste Verbesserung** als Abstiegsregel: nicht gemessen.
* 🚧 **ILS mit anderen Annahmeregeln**, anderen Längen als 2·n und 10·n und mehr als 60 Läufen: nicht gemessen.
* 🚧 **Nutzen der Merkmale für die Verfahrenswahl:** nicht geprüft, nicht gesichert.
* 🚧 **PDF-Export:** nicht umgesetzt.
* 🚧 **Vollständige Neurechnung der Messdatei in der CI:** zu teuer (rund 40 Minuten Rechenzeit); die CI rechnet einzelne Datensätze neu.

## Quellen

Stufe der Prüfung in Klammern: **V** = Volltext gelesen, alles andere ist **nicht im Volltext gelesen** (A = nur Zusammenfassung, S = nur Suchtreffer).

* Boese, Kahng, Muddu (1994): „A new adaptive multi-start technique for combinatorial global optimizations“, Operations Research Letters (V für die Berichtsfassung der UCLA). Kantenabstand („bond distance“ = n minus Zahl gemeinsamer Kanten), Güte gegen Abstand zum besten gefundenen Lokalminimum, Vermutung eines großen Tals für 2-opt an Instanzen mit 100 und 500 Orten.
* Jones, Forrest (1995): „Fitness distance correlation as a measure of problem difficulty for genetic algorithms“, ICGA 1995 (A, nicht gelesen). Die FDC setzt ein bekanntes globales Optimum voraus und ist dort nicht für Rundtouren gezeigt.
* Naudts, Kallel (2000): „A comparison of predictive measures of problem difficulty in evolutionary algorithms“, IEEE Transactions on Evolutionary Computation 4(1) (S, nicht gelesen). Gestichprobte FDC-Werte können unzuverlässig sein.
* Hains, Whitley, Howe (2011): „Revisiting the big valley search space structure in the TSP“, Journal of the Operational Research Society 62(2), 305–312 (A/S, Volltext nicht gelesen). Mehrere Trichter nahe dem Optimum unter 2-opt.
* Ochoa, Veerapen (2018): „Mapping the global structure of TSP fitness landscapes“, Journal of Heuristics 24(3), 265–294 (A/S, nicht gelesen). Local Optima Networks mit Chained Lin-Kernighan; die meisten Instanzen haben mehrere Trichter.
* Ochoa, Veerapen (2016): „Additional dimensions to the study of funnels in combinatorial landscapes“, GECCO 2016 (A, nicht gelesen). Eine stärkere Störung in Chained Lin-Kernighan glättet die Trichterstruktur.

## Verifikation

* **Handbeispiel exakt** (`tests/test_handbeispiel.py`: 10 Tests): alle Zeilen der Tabelle oben in Ganzzahlen und Brüchen, je über die Matrizen-Aufzählung der Demo und über eine explizite Aufzählung mit Kantenmengen.
* **Orakel, anderer Rechenweg** (`tests/test_oracle_trichter.py`: 39 Tests): lokale Optima, Einzugsgebiete und Schritte der Aufzählung gegen Kantenmengen (n = 6 bis 9); der Abstieg der Stichprobe gegen den expliziten Abstieg und die Zählformel; Held-Karp gegen die Aufzählung aller Touren (n = 4 bis 9) und gegen OR-Tools (CP-SAT mit Kreisbedingung, ganzzahlige Entfernungen, n = 8, 11, 13); FDC gegen `numpy.corrcoef`; Kantenabstand gegen Kantenmengen; Gruppen gegen `scipy.sparse.csgraph` und `networkx`; „Kantenabstand 2 heißt 2-opt-Nachbar“ per Aufzählung für n = 5 bis 9; Vertrauensbereich des Medians gegen die Binomialverteilung.
* **Einheiten und Zähltest** (`tests/test_search.py`: 24 Tests): feste Zugreihenfolge, kanonische Form, Längenänderung je Zug, **Auswertungen der 12 Abstiege des Handbeispiels gleich der Handzählung**, neue Kanten je Störoperator (Double-Bridge in der Regel vier, Abschnittstausch drei), ILS endet im lokalen Optimum und ist nie länger als der erste Abstieg.
* **Eigenschaften** (`tests/test_properties.py`: 108 Tests): Umnummerieren, Drehen und Spiegeln ändern weder Länge noch Kantenabstand; Skalieren und Verschieben der Längen ändern die FDC nicht; an 24 frischen Instanzen sind alle Endpunkte lokale Optima, die bewiesen kürzeste Tour ist nie länger als eine beobachtete, und kein Paar verschiedener Endpunkte liegt unter Kantenabstand 3; eine größere Schwelle verschmilzt Gruppen nur.
* **Randfälle** (`tests/test_edge_cases.py`: 10 Tests): 4 und 5 Orte, lauter gleiche Entfernungen (FDC nicht definiert), weniger als 4 Endpunkte, doppelte Orte (gleich lange Nachbarn werden gemeldet, nicht gruppiert), Schwelle unter 3 (abgewiesen), genau an der Grenze und über n, Mindestanteil genau an der Grenze.
* **Messdatei** (`tests/test_messung.py`: 14 Tests): Quelle, Stand und Voraussetzung je Feld, Umfang, innere Stimmigkeit aller 205 Stichproben und 200 Aufzählungen, Neurechnung zweier Instanzen (Band) und von vier Aufzählungen.
* **Claims** (`tests/test_claims.py`: 6 Tests): Befund-Block Zeile für Zeile gegen die Messdatei, Kernbefund und Spalte „Neumessung“ als Textbausteine aus der Messdatei, Handbeispiel-Tabelle, Zählformeln und Umfang.
* **Verdikte** (`tests/test_verdicts.py`: 14 Tests): jeder Zweig und jede Zahl jeder Verdikt-Zeile an handgesetzten Werten. **Zusammenfassungen und Abbildungen** (`tests/test_tabellen.py`: 10 Tests).
* **App** (`tests/test_app.py`: 15 Tests): jedes Preset mit seinen erwarteten Verdikt-Zeilen (das Preset mit 9 aufgezählten Orten meldet keine mehreren Trichter), Permalink mit Begrenzung, kein Umschalter der Zählweise, bis 15 Orte beide Referenzen.
* **Rauchtest** (`tests/test_app_smoke.py`: 3 Tests): jeder Knopf, jeder Schieberegler am Minimum und Maximum.
* **Layout** (`tests/test_layout.py`: 19 Tests): Schnellstart in der Seitenleiste, fester Kopf, Hervorhebung des aktiven Presets, jede Änderung eines Reglers hebt sie auf.
* **Presets** (`tests/test_presets.py`: 6 Tests): vollständig, in den Grenzen, paarweise verschieden, Texte passend zu den Werten.
* **Footer** (`tests/test_footer.py`: 2 Tests).
* **Laufzeit-Importe** (`tests/test_runtime_imports.py`: 1 Test).
* **Neuladen der Hilfsmodule** (`tests/test_modul_frisch.py`: 12 Tests).
* **Kopie-Test der gemeinsamen Basis** (`tests/test_basis_copy.py`: 20 Tests): Koordinaten, Längen, NK-Werte und Zufalls-Seeds gegen `tests/data/basis_eingefroren.json`, Anfangswerte von SplitMix64.
* **Nicht geprüft:** eine vollständige Neurechnung der Messdatei unter Linux; ein echter Mausklick im Browser ersetzt die AppTest-Läufe nicht.

## Tests

313 Tests in 17 Dateien; Laufzeit 53 bis 105 Sekunden mit vier Prozessen (`pytest -n 4`, drei Läufe auf einem Arbeitsplatzrechner unter wechselnder Last). Keine Mutationstests.

**Zahl → Test** (exakt oder Band):

| Zahl oder Aussage der README | Test | Art |
|---|---|---|
| Handbeispiel: Längen, Optima, Einzugsgebiete 10 und 2, r² = 243/590, Brüche der Störung, 142 Auswertungen | `tests/test_handbeispiel.py`, `tests/test_claims.py` | exakt (Ganzzahlen, Brüche) |
| (n − 1)!/2 Touren, n(n − 3)/2 Nachbarn, 5 / 405 / 740 | `tests/test_handbeispiel.py`, `tests/test_claims.py`, `tests/test_search.py` | exakt |
| Kosten eines Abstiegs 1 + (Schritte + 1) · n(n − 3)/2 | `tests/test_search.py` (Zähltest), `tests/test_oracle_trichter.py` | exakt |
| Kantenabstand 2 heißt 2-opt-Nachbar (n = 5 bis 9) | `tests/test_oracle_trichter.py` | exakt (Aufzählung) |
| Double-Bridge in der Regel vier neue Kanten (Ausnahmen bei Einerabschnitten), Abschnittstausch drei | `tests/test_search.py` | exakt (von Hand an 8 und 30 Orten), Zählung über 200 bis 400 Züge |
| Tabellen 1 bis 6 und die fett eingeleiteten Sätze des Befund-Blocks | `tests/test_claims.py` | exakt gegen `data/trc_messung.json` |
| Kernbefund (Punkte 1 bis 5) und Spalte „Neumessung“ | `tests/test_claims.py` | exakt gegen `data/trc_messung.json` |
| die Messdatei selbst | `tests/test_messung.py` | Neurechnung zweier Instanzen als Band (Zählungen ±25 %, FDC ±0,1), vier Aufzählungen auf 1e-9; `tools/trc_make_messung.py --check` rechnet ganze Teile neu |
| kein Paar verschiedener Endpunkte unter Kantenabstand 3 | `tests/test_messung.py` (alle Stichproben der Datei), `tests/test_properties.py` (24 frische Instanzen) | exakt |
| 6. bis 15. Wert als Vertrauensbereich bei 20 Instanzen | `tests/test_oracle_trichter.py`, `tests/test_claims.py` | exakt gegen die Binomialverteilung |
| Umfang der Messung (80, 40, 80, 5, 200 Instanzen; 200 Abstiege; 60 Läufe) | `tests/test_claims.py`, `tests/test_messung.py` | exakt |
| Verdikt-Zeilen der App | `tests/test_verdicts.py`, `tests/test_app.py` | exakt an handgesetzten Werten; je Preset die erwartete Zeile |
| Zusammenfassungen (Median, kleinster, größter Wert, gepaarte Zählungen) | `tests/test_tabellen.py` | exakt an handgesetzten Datensätzen |
| Instanzen der gemeinsamen Basis | `tests/test_basis_copy.py` | exakt (Koordinaten), 1e-9 (Längen) |
| Aufbau der Seite, Presets, Layout, Footer, Importe, Neuladen der Module | `tests/test_app.py`, `tests/test_app_smoke.py`, `tests/test_layout.py`, `tests/test_presets.py`, `tests/test_footer.py`, `tests/test_runtime_imports.py`, `tests/test_modul_frisch.py` | AppTest |
| Invarianzen und Randfälle | `tests/test_properties.py`, `tests/test_edge_cases.py` | exakt oder 1e-9 bis 1e-12 |

**Messung dieser README, nicht im Test:** die Rechenzeiten (Suite, Messung, Live-Rechnung der App), die Zahlen der Spalte „Aussage der Planung“ (aus den Planungsunterlagen der Reihe zitiert), die Angabe 74 % und „99 von 100“ (aus der README der `hill-climbing-demo` zitiert) und die Quellenangaben.

**Rechenzeiten** (ein Arbeitsplatzrechner unter Last durch parallele Arbeiten, ungenau): die vorgerechnete Messung rund 40 Minuten Rechenzeit in 20 Teilen (die vier großen Zellen je 150 bis 250 Sekunden je zehn Instanzen); live je Einstellung 0,1 bis 1,2 Sekunden für die Abstiege, rund 1 Sekunde für die drei ILS-Serien bei n = 30 mit 2·n Störungen, 3 Sekunden bei n = 61 und 14 Sekunden bei n = 61 mit 10·n Störungen (mit Laufanzeige und Zeitangabe).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App: Kopf, Handbeispiel, Ergebnis, drei Kernfragen, vier Experimente, Grenzen, Formeln |
| `trc_basis.py` | unveränderte Kopie der gemeinsamen Basis der Reihe (Instanzfamilien, Zufalls-Seeds, Abstände, Tourlänge, NK-Modell) |
| `trc_rng.py` | unveränderte Kopie des Zufallsgenerators SplitMix64 (plattformgleich) |
| `trc_tour.py` | Touren, kanonische Form, 2-opt-Züge, Kantenabstand, Aufzählung aller Touren, Handbeispiel |
| `trc_search.py` | steilster Abstieg mit Zählung, Störoperatoren, Iterated Local Search, Bellman-Held-Karp |
| `trc_landscape.py` | Stichproben, Kennzahlen, FDC, Gruppen, vollständige Aufzählung, exakte Störung, Median mit Vertrauensbereich |
| `trc_scenario.py` | Instanzen: Familien der Basis, Handbeispiel, eingefrorene Instanzen der hill-climbing-demo |
| `trc_messung.py` | Datensätze je Instanz und Teile der vorgerechneten Messung |
| `trc_tabellen.py` | Zusammenfassungen über die Instanzen einer Zelle |
| `trc_evaluation.py` | Auswertung der Instanz der Seite, Zahlformate, alle Verdikte als reine Funktionen |
| `trc_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `trc_constants.py`, `trc_presets.py`, `trc_layout.py` | Regler-Grenzen und Presets, Permalink und Hervorhebung, fester Kopf |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `data/trc_messung.json` | vorgerechnete Messreihen, je Feld mit Quelle, Stand und Voraussetzung |
| `data/trc_hc_instanzen.json` | Koordinaten der fünf Instanzen der hill-climbing-demo |
| `tools/trc_make_messung.py` | rechnet die Messreihen in Teilen, fügt sie zusammen, `--check` rechnet Teile neu |
| `tools/trc_make_hc.py` | friert die Instanzen der hill-climbing-demo ein (`--check`) |
| `tools/trc_readme_block.py` | schreibt den Befund-Block dieser README aus der Messdatei (`--write`, `--check`) |
| `tests/` | siehe Abschnitt Tests; `tests/data/basis_eingefroren.json` sind die Prüfwerte der gemeinsamen Basis |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
