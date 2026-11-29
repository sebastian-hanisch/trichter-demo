"""Ein Tal oder mehrere Trichter? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Wie liegen die lokalen 2-opt-Optima einer Rundtour zueinander? Güte gegen Kantenabstand (Fitness-Distanz-Korrelation),
Gruppen von Endpunkten bei einer sichtbaren Schwelle, Störoperatoren der Iterated Local Search. Zählweise voll, steilster Abstieg.

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import trc_constants as C
import trc_evaluation as EV
import trc_landscape as L
import trc_layout as LY
import trc_messung as M
import trc_presets as P
import trc_scenario as SC
import trc_search as S
import trc_tabellen as TB
import trc_tour as T
import trc_visualization as V

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Ein Tal oder mehrere Trichter? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _aufzaehlung(enum, familie, seed):
    return EV.aufzaehlung_live(enum, familie, seed)


@st.cache_data(show_spinner=False)
def _stichprobe(familie, n, seed, abstiege):
    return EV.stichprobe_live(familie, n, seed, abstiege)


@st.cache_data(show_spinner=False)
def _ils(familie, n, seed, abschnitt, laenge):
    return EV.ils_live(familie, n, seed, abschnitt, laenge)


@st.cache_data(show_spinner=False)
def _held_karp(familie, n, seed):
    return EV.held_karp_live(familie, n, seed)


@st.cache_data(show_spinner=False)
def _hand():
    inst = SC.handbeispiel()
    a = L.aufzaehlung(inst.d)
    g = a.global_index
    anderes = [o for o in a.optima if o != g][0]
    stoer = {k: (L.stoerung_exakt(a, anderes, k).get(g, 0), L.stoerung_exakt(a, g, k).get(anderes, 0)) for k in (1, 2, 3)}
    return a, g, anderes, stoer


@st.cache_data(show_spinner=False)
def _messung():
    return M.lade()


def spanne(d, stellen=2, faktor=1.0):
    """Median [kleinster; größter] als Text."""
    if d is None:
        return "nicht definiert"
    return f"{EV.de(faktor * d['median'], stellen)} [{EV.de(faktor * d['min'], stellen)}; {EV.de(faktor * d['max'], stellen)}]"


def zeige(verdikt):
    art, text = verdikt
    getattr(st, art)(text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in trc_layout.py).
st.html(LY.kopf_css(LY.dunkles_design()))
with st.container(key="kopf"):
    st.title("⛰️ Ein Tal oder mehrere Trichter?")
st.markdown(
    """
Wer eine Rundtour mit **2-opt** verbessert, bis kein Zug sie mehr verkürzt, landet in einem **lokalen Optimum**; von anderen Starttouren aus landet man in anderen. Diese Demo aus der Reihe „Landschaften, Einstellung und Vergleich“ fragt, wie diese Endpunkte **zueinander** liegen: wie in **einem Tal** (je näher an der besten Tour, desto kürzer) oder in **mehreren Trichtern** (getrennten Gruppen von Optima)? Gemessen wird mit der **Fitness-Distanz-Korrelation**, mit **Gruppen** von Endpunkten bei einer sichtbaren Schwelle und mit drei **Störoperatoren** (Perturbation, „Kick“) der **Iterated Local Search** (ILS, iterierte Lokalsuche). „Trichter“ (englisch Funnel) meint hier eine Gruppe nahe beieinanderliegender lokaler Optima, nicht das Einzugsgebiet eines einzelnen Optimums.

**Voraussetzungen aller Zahlen:** erfundene Instanzen mit Euklid-Entfernungen, Nachbarschaft 2-opt, **steilster Abstieg** (Steepest Descent, auch Best Improvement; bei Gleichstand der erste Zug in fester Reihenfolge), Zählweise **voll** (jede Bewertung eines Nachbarn zählt eine Auswertung, die Bewertung einer Starttour ebenfalls eine). Die Demo misst Merkmale der Landschaft. Ob solche Merkmale bei der Wahl eines Verfahrens helfen, prüft sie nicht; das ist nicht gesichert und Thema einer späteren Demo dieser Reihe.

Weiter unten: vier Abschnitte **🔬 Experiment**, der Abschnitt **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

hand, hand_g, hand_anderes, hand_stoer = _hand()
with st.expander("So funktioniert die Messung: Abstieg, Kantenabstand, Gruppen", expanded=True):
    st.markdown(
        f"""
1. **Abstieg.** Ein 2-opt-Zug kehrt einen Abschnitt der Tour um und ersetzt damit zwei Kanten. Der steilste Abstieg nimmt immer den Zug mit der größten Verkürzung, bis keiner mehr verkürzt. Die Tour am Ende heißt hier **Endpunkt**.
2. **Kantenabstand** (bei Boese u. a. „bond distance“). Zwei Touren durch n Orte haben den Abstand n minus die Zahl ihrer gemeinsamen Kanten. Zwei 2-opt-Nachbarn haben Abstand 2, und umgekehrt sind zwei Touren im Abstand 2 immer 2-opt-Nachbarn.
3. **Fitness-Distanz-Korrelation (FDC).** Die Korrelation zwischen der Länge der Endpunkte und ihrem Kantenabstand zur **Referenz** (der kürzesten bekannten Tour). Positiv heißt: näher an der Referenz ist im Mittel kürzer.
4. **Gruppen.** Zwei Endpunkte gelten als verbunden, wenn ihr Kantenabstand höchstens eine Schwelle ist; die zusammenhängenden Teile sind die Gruppen. Eine Gruppe heißt groß, wenn ein Mindestanteil der Abstiege in ihr endet.

**Handbeispiel mit 5 Orten** (erfundene ganzzahlige Entfernungen, alles von Hand nachrechenbar): Es gibt {len(hand.touren)} Touren mit je {T.zahl_nachbarn(5)} Nachbarn. Ihre Längen sind {", ".join(str(int(x)) for x in hand.laengen)}. Lokale Optima sind die Tour der Länge {int(hand.laengen[hand_g])} (die kürzeste) und die der Länge {int(hand.laengen[hand_anderes])}; ihr Kantenabstand ist {int(hand.abstand_global[hand_anderes])}. Von den {len(hand.touren)} Starttouren führt der steilste Abstieg {hand.einzugsgebiet(hand_g)}-mal in die kürzeste Tour und {hand.einzugsgebiet(hand_anderes)}-mal in die andere (Erfolg {EV.bruch(hand.erfolg)}). Die FDC über alle {len(hand.touren)} Touren ist r = {EV.de(hand.fdc_alle, 2, vorzeichen=True)} (r² = 243/590). Alle {len(hand.touren)} Abstiege zusammen kosten {int(hand.auswertungen.sum())} Auswertungen: jeder Abstieg bewertet seine Starttour (1) und (Schritte + 1) · {T.zahl_nachbarn(5)} Nachbarn.

**Was eine Störung bewirkt** (exakt gerechnet: k zufällige 2-opt-Züge, danach steilster Abstieg):

| Störung | vom schlechteren Optimum ins kürzeste | vom kürzesten ins schlechtere |
|---|---|---|
| k = 1 | {EV.bruch(hand_stoer[1][0])} | {EV.bruch(hand_stoer[1][1])} |
| k = 2 | {EV.bruch(hand_stoer[2][0])} | {EV.bruch(hand_stoer[2][1])} |
| k = 3 | {EV.bruch(hand_stoer[3][0])} | {EV.bruch(hand_stoer[3][1])} |

Ein einzelner Zug verlässt das Einzugsgebiet der kürzesten Tour nie, weil alle ihre Nachbarn dorthin zurückführen. Ob eine Störung stark genug ist, hängt in diesem Beispiel an der Breite des Einzugsgebiets, nicht an einer festen Zahl von Zügen; dass stärkere Störung besser sei, zeigt es nicht (k = 2 trifft so oft wie k = 1).
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

P.load_permalink_settings()
P.init_session_state_defaults()

with st.sidebar:
    P.sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Aufzählung (Experiment 1)**")
    enum = st.slider("Orte der Aufzählung (5 = Handbeispiel)", *P.bounds("enum_slider"), key="enum_slider",
                     help="Bei 5 Orten das Handbeispiel mit erfundenen ganzzahligen Entfernungen; bei 6 bis 9 Orten eine Instanz der gewählten Familie, deren Touren alle aufgezählt werden.")
    st.markdown("**Instanz der Stichprobe**")
    familie = st.selectbox("Familie", C.FAMILIEN, format_func=lambda f: SC.FAMILIEN_TEXT[f], key="familie_select",
                           help="Gleichverteilt, geclustert (mindestens zwei Gruppen, je zehn Orte eine) oder die Orte der hill-climbing-demo (Depot in der Mitte, gleichverteilte Stopps).")
    n = st.slider("Orte n", *P.bounds("n_slider"), key="n_slider",
                  help="Bis 15 Orte wird die kürzeste Tour per Held-Karp bewiesen; darüber ist die Referenz die beste gefundene Tour. 61 Orte sind das Depot und die 60 Stopps der hill-climbing-demo.")
    seed = st.number_input("Zufalls-Seed der Instanz", *P.bounds("seed_input"), key="seed_input", step=1,
                           help="Laufende Nummer der Instanz; die vorgerechneten Tabellen nutzen die Nummern 0 bis 19 (Gegenprobe 20 bis 29). Bei der hill-climbing-demo wählt die Nummer einen ihrer fünf Zufalls-Seeds 100000 bis 100004 (Rest der Division durch 5).")
    abstiege = st.slider("Abstiege von Zufallstouren", *P.bounds("abstiege_slider"), step=C.ABSTIEGE_SCHRITT, key="abstiege_slider",
                         help="So viele Zufallstouren werden per steilstem Abstieg verbessert; jede endet in einem lokalen Optimum.")
    st.markdown("**Gruppen (Experiment 3)**")
    schwelle = st.slider("Schwelle in Kanten", *P.bounds("schwelle_slider"), key="schwelle_slider",
                         help="Zwei Endpunkte gelten als verbunden, wenn ihr Kantenabstand höchstens so groß ist. Der Regler beginnt bei 3: zwei Touren im Abstand 2 sind 2-opt-Nachbarn und können nicht beide lokale Optima sein.")
    anteil = st.slider("Mindestanteil einer großen Gruppe (%)", *P.bounds("anteil_slider"), key="anteil_slider",
                       help="Eine Gruppe heißt groß, wenn mindestens dieser Anteil der Abstiege in ihr endet.")
    st.markdown("**Iterated Local Search (Experiment 4)**")
    abschnitt = st.select_slider("Abschnittslänge von db_lokal (höchstens)", options=C.ABSCHNITTE, key="abschnitt_select",
                                 help="db_lokal ordnet drei aufeinanderfolgende Abschnitte der Länge 1 bis w um. Unter 25 Orten wird w auf (n − 1)/3 (abgerundet) begrenzt.")
    ils = st.radio("Störungen je Lauf", C.ILS_LAENGEN, format_func=lambda k: f"{k}·n", key="ils_radio", horizontal=True,
                   help="Länge der Iterated Local Search: 2·n (kurz) oder 10·n (lang) Störungen, jede gefolgt von einem Abstieg.")
    st.button("🎲 Neue Instanz generieren", width="stretch", on_click=P.randomize_seed)

P.sync_query_params({"enum_slider": int(enum), "familie_select": familie, "n_slider": int(n), "seed_input": int(seed), "abstiege_slider": int(abstiege),
                     "schwelle_slider": int(schwelle), "anteil_slider": int(anteil), "abschnitt_select": int(abschnitt), "ils_radio": int(ils)})

settings = EV.Settings(int(enum), familie, int(n), int(seed), int(abstiege), int(schwelle), int(anteil), int(abschnitt), int(ils))
probe = _stichprobe(settings.familie, settings.n, settings.seed, settings.abstiege)
with st.spinner(f"Iterated Local Search: 3 Störoperatoren mit je {C.LIVE_ILS_LAEUFE} Läufen, etwa {EV.ils_sekunden(settings.n, settings.ils)} s Rechenzeit …"):
    ils_proben = _ils(settings.familie, settings.n, settings.seed, settings.abschnitt, settings.ils)
exakt = _held_karp(settings.familie, settings.n, settings.seed) if settings.n <= C.HELD_KARP_BIS else None
a = EV.analyse(settings, probe, ils_proben, exakt)
daten = _messung()
grosse_gruppen = EV.grosse_marken(a.bild.marken, a.probe.haeufigkeit, settings.anteil)
neben = sum(1 for x in a.kz.abstaende if x > 0)

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
st.caption(f"Instanz der Seite: {a.inst.name}. {a.probe.laeufe} steilste Abstiege von Zufallstouren, Zählweise voll.")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("FDC", EV.fdc_text(a.kz.fdc), delta="Länge gegen Kantenabstand", delta_color="off")
m2.metric("Verschiedene Endpunkte", f"{a.kz.verschieden}", delta=f"aus {a.probe.laeufe} Abstiegen", delta_color="off")
m3.metric("Abstiege in der Referenz", EV.prozent(a.kz.treffer, 1), delta="bewiesen kürzeste Tour" if a.bewiesen else "beste gefundene Tour", delta_color="off")
m4.metric(f"Große Gruppen bei {settings.schwelle} Kanten", f"{a.bild.grosse}", delta=f"größte: {EV.prozent(a.bild.groesste)} der Abstiege", delta_color="off")
m5.metric("Auswertungen je Abstieg", EV.tsd(a.kz.auswertungen_je_lauf), delta=f"{T.zahl_nachbarn(settings.n)} Nachbarn je Schritt", delta_color="off")
st.plotly_chart(V.build_streu(a.kz.abstaende, a.probe.laengen, a.probe.haeufigkeit, a.ref_laenge, a.bild.marken, grosse_gruppen), width="stretch", key="main_chart")
st.caption("Jeder Punkt ist ein verschiedener Endpunkt, die Fläche wächst mit der Zahl der Abstiege, die dort enden. Farbig: große Gruppen bei der eingestellten Schwelle, grau: alle übrigen; der Stern ist die Referenz.")

# --- Kernfragen ----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfragen an dieser Instanz")
st.markdown("**1. Ist es ein Tal?**")
zeige(EV.verdict_tal(a.kz.fdc, neben, a.kz.verschieden, a.probe.laeufe, a.bewiesen))
st.markdown("**2. Wie viele Gruppen, und woran hängt die Zahl?**")
zeige(EV.verdict_gruppen(settings.schwelle, settings.anteil, a.bild.grosse, a.bild.groesste, a.einzel, a.kz.verschieden, EV.eine_gruppe_ab_live(a.kurve)))
st.markdown("**3. Was ändert der Störoperator?**")
zeige(EV.verdict_operator(settings.abschnitt, settings.ils, C.LIVE_ILS_LAEUFE, a.kz_ils["db_global"].verschieden, a.kz_ils["db_lokal"].verschieden, a.kz_ils["kick_2opt"].verschieden))
st.caption("Die drei Antworten gelten für die eine eingestellte Instanz. Was über viele Instanzen gemessen ist, steht in den Experimenten darunter.")

st.markdown("---")

# --- Experiment 1 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Von Hand bis aufgezählt")
enum_inst, auf = _aufzaehlung(settings.enum, settings.familie, settings.seed)
st.caption(f"{enum_inst.name}: alle {EV.tsd(len(auf.touren))} Touren, jede mit ihrem steilsten Abstieg. Einstellung: „Orte der Aufzählung“ in der Seitenleiste.")
e1, e2, e3, e4 = st.columns(4)
e1.metric("Touren", EV.tsd(len(auf.touren)), delta=f"je {T.zahl_nachbarn(auf.n)} Nachbarn", delta_color="off")
e2.metric("Lokale Optima", f"{len(auf.optima)}")
e3.metric("Abstiege in die kürzeste Tour", EV.prozent(float(auf.erfolg), 1), delta=EV.bruch(auf.erfolg) if auf.erfolg.denominator <= 1000 else "exakt gezählt", delta_color="off")
e4.metric("FDC über alle Touren", EV.fdc_text(auf.fdc_alle))
st.plotly_chart(V.build_aufzaehlung(auf.abstand_global, auf.laengen, auf.ziel, auf.optima, auf.global_index), width="stretch", key="enum_chart")
st.caption("Jeder Punkt ist eine Tour; die Farbe zeigt, in welchem lokalen Optimum ihr steilster Abstieg endet (die Punkte eines Abstands sind je Farbe leicht versetzt). Rauten: die lokalen Optima.")
zeige(EV.verdict_aufzaehlung(auf.n, len(auf.touren), len(auf.optima), auf.erfolg, auf.fdc_alle, enum_inst.familie == "hand"))
zeilen = "".join(
    f"| {k} | {z['instanzen']} | {int(z['optima']['min'])} bis {int(z['optima']['max'])} | {EV.de(z['optima_mittel'], 2)} | {z['genau_eins']} | {EV.prozent(z['erfolg_mittel'])} | {EV.de(z['fdc']['min'])} bis {EV.de(z['fdc']['max'])} |\n"
    for k, z in ((k, TB.aufzaehlung_zeile(daten, k)) for k in M.AUFZAEHLUNG))
st.markdown(
    "**Vorgerechnet: aufgezählte Instanzen** (vier Familien der Reihe: gleichverteilt, geclustert, Gitter mit Rauschen, Straßennetz)\n\n"
    "| n | Instanzen | lokale Optima je Instanz | im Mittel | Instanzen mit genau einem | Abstiege in die kürzeste Tour (Mittel) | FDC über alle Touren |\n|---|---|---|---|---|---|---|\n" + zeilen)
zeige(EV.anker_aufzaehlung(TB.aufzaehlung_zeile(daten), TB.aufzaehlung_zeile(daten, familien=("gleich", "cluster"))))

st.markdown("---")

# --- Experiment 2 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Güte gegen Abstand")
st.caption("Das Streudiagramm der Instanz steht oben unter „Ergebnis“. Hier: die Referenz und dieselbe Messung über viele Instanzen.")
if a.bewiesen:
    gleich = "dieselbe Länge: die Stichprobe hat die kürzeste Tour gefunden" if a.gefunden_ist_optimal else "die Stichprobe hat die kürzeste Tour nicht gefunden"
    st.markdown(
        f"**Zwei Referenzen an dieser Instanz (n = {settings.n}, bis {C.HELD_KARP_BIS} Orte beweisbar):**\n\n"
        "| Referenz | Länge | FDC der Abstiege | Abstiege in der Referenz |\n|---|---|---|---|\n"
        f"| Held-Karp (bewiesen kürzeste Tour) | {EV.de(a.exakt_laenge, 1)} | {EV.fdc_text(a.kz.fdc)} | {EV.prozent(a.kz.treffer, 1)} |\n"
        f"| beste gefundene Tour der Stichproben | {EV.de(a.gefunden_laenge, 1)} | {EV.fdc_text(a.kz_gefunden.fdc)} | {EV.prozent(a.kz_gefunden.treffer, 1)} |\n\n"
        f"Ergebnis: {gleich}.")
else:
    st.markdown(f"Bei n = {settings.n} ist die Referenz die **beste gefundene Tour** aller Stichproben dieser Seite (Abstiege und Iterated Local Search), "
                f"Länge {EV.de(a.ref_laenge, 1)}; sie ist nicht bewiesen optimal. Bis {C.HELD_KARP_BIS} Orte zeigt die Seite zusätzlich die per Held-Karp bewiesene kürzeste Tour.")
tal = {TB.zellname(f, k): TB.tal_zeile(TB.eintraege(daten, "zellen", f, k)) for f, k in M.ZELLEN}
gegen = {TB.zellname(f, k): TB.tal_zeile(TB.eintraege(daten, "gegenprobe", f, k)) for f, k in M.ZELLEN}
leicht = {TB.zellname(f, k): TB.tal_zeile(TB.eintraege(daten, "leicht", f, k)) for f, k in M.LEICHT}
hc_zeile = TB.tal_zeile(daten["hc"]["daten"])


def _tal_text(name, z):
    return (f"| {name} | {z['instanzen']} | {spanne(z['fdc'])} | {z['positiv']} von {z['definiert']} | {spanne(z['verschieden'], 0)} | "
            f"{spanne(z['luecke'], 2)} | {EV.tsd(z['auswertungen']['median'])} |\n")


st.markdown(
    f"**Vorgerechnet: {M.ABSTIEGE} Abstiege je Instanz** (Median [kleinster; größter Wert] über die Instanzen)\n\n"
    "| Zelle | Instanzen | FDC | FDC positiv | verschiedene Endpunkte | mittlere Endlänge über der Referenz in % | Auswertungen je Abstieg (Median) |\n|---|---|---|---|---|---|---|\n"
    + "".join(_tal_text(name, z) for name, z in tal.items())
    + "".join(_tal_text(name + " (Gegenprobe, Instanzen 20 bis 29)", z) for name, z in gegen.items())
    + "".join(_tal_text(name + " (nur Abstiege und kurze ILS)", z) for name, z in leicht.items())
    + _tal_text("hill-climbing-demo, n = 61", hc_zeile))
zeige(EV.anker_tal(tal))
st.caption(f"Gegenprobe an der hill-climbing-demo: deren README nennt für 100 Abstiege mit erster Verbesserung im Mittel 74 % gemeinsame Kanten mit der besten Tour. Hier, mit steilstem Abstieg und {M.ABSTIEGE} Abstiegen an denselben fünf Instanzen: "
           f"{spanne(hc_zeile['gem_kanten'], 0, 100.0)} % (Median [kleinster; größter Wert]). Bei n = 60 sind fast alle Endpunkte verschieden; die Zahl der Optima ist dort nur als Untergrenze zu haben.")

st.markdown("---")

# --- Experiment 3 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Wie viele Gruppen?")
zelle = TB.naechste_zelle(settings.familie, settings.n)
zell_liste = TB.eintraege(daten, "zellen", *zelle)
band = [(s, z["grosse"]["median"], z["grosse"]["min"], z["grosse"]["max"], z["groesste"]["median"]) for s, z in ((s, TB.gruppen_zeile(zell_liste, s)) for s in M.SCHWELLEN)]
st.caption(f"Einstellungen: „Schwelle in Kanten“ und „Mindestanteil“ in der Seitenleiste. Gestrichelt: die vorgerechnete Zelle {TB.zellname(*zelle)} ({len(zell_liste)} Instanzen, Mindestanteil {round(M.MINDESTANTEIL * 100)} %).")
g1, g2 = st.columns(2)
g1.plotly_chart(V.build_graph(L.mds_lage(a.paare), a.paare, settings.schwelle, a.bild.marken, a.probe.haeufigkeit, grosse_gruppen), width="stretch", key="graph_chart")
g1.caption("Jeder Punkt ist ein Endpunkt der Instanz der Seite, eine Linie verbindet zwei Endpunkte mit Kantenabstand bis zur Schwelle. Die Lage stammt aus einer mehrdimensionalen Skalierung der Abstände und dient nur dem Bild.")
g2.plotly_chart(V.build_kurve(a.kurve, settings.schwelle, band), width="stretch", key="kurve_chart")
g2.caption(f"Einzelne Endpunkte mit mindestens {settings.anteil} % der Abstiege an dieser Instanz: {a.einzel}. Das ist keine Gruppenzahl, sondern die Zählung ohne Gruppierung.")
if a.kleinster is not None:
    st.caption(f"Kleinster Kantenabstand zweier verschiedener Endpunkte an dieser Instanz: {a.kleinster} ({EV.tsd(a.paare_zahl)} Paare, davon {a.paare_bis_2} mit Abstand höchstens 2).")


def _gruppen_text(f, k):
    liste = TB.eintraege(daten, "zellen", f, k)
    teile = []
    for s in (3, 4, k // 5):
        z = TB.gruppen_zeile(liste, s)
        teile.append(f"{EV.de(z['grosse']['median'], 1)} [{int(z['grosse']['min'])}; {int(z['grosse']['max'])}], größte {EV.prozent(z['groesste']['median'])}")
    return f"| {TB.zellname(f, k)} | {spanne(TB.einzel_zeile(liste), 1)} | {teile[0]} | {teile[1]} | {teile[2]} ({k // 5} Kanten) |\n"


st.markdown(
    f"**Vorgerechnet: große Gruppen (mindestens {round(M.MINDESTANTEIL * 100)} % der {M.ABSTIEGE} Abstiege), Median [kleinster; größter Wert] über {M.INSTANZEN} Instanzen, dazu der Median des Anteils der größten Gruppe**\n\n"
    "| Zelle | einzelne Endpunkte mit mindestens 10 % (keine Gruppierung) | 3 Kanten | 4 Kanten | 0,2·n Kanten |\n|---|---|---|---|---|\n"
    + "".join(_gruppen_text(f, k) for f, k in M.ZELLEN))
zeige(EV.anker_gruppen(*EV.gruppen_stufen(daten)))

st.markdown("---")

# --- Experiment 4 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Störoperator und Länge der Iterated Local Search")
st.caption("Iterated Local Search (ILS): Abstieg, dann wiederholt Störung (Perturbation), Abstieg und Annahme, wenn die neue Tour nicht länger ist. Jede gestörte Tour zählt als Starttour ihres Abstiegs eine Auswertung. Jeder Lauf startet für alle drei Operatoren von derselben Zufallstour.")
st.markdown(
    "| Störoperator | Was er tut |\n|---|---|\n"
    "| `db_global` | Double-Bridge: drei gleichverteilte Schnitte zerlegen die Tour in die Abschnitte A B C D, zusammengesetzt wird A D C B (in der Regel vier Kanten neu, kein Abschnitt umgekehrt). |\n"
    f"| `db_lokal` | Dieselbe Bewegung in einem kurzen Stück der Tour: drei aufeinanderfolgende Abschnitte der Länge 1 bis w (hier w = {settings.abschnitt}) werden in umgekehrter Reihenfolge eingesetzt (in der Regel vier Kanten neu, alle in einem Fenster von höchstens 3·w Orten; zwei benachbarte Einerabschnitte erneuern weniger). |\n"
    f"| `kick_2opt` | {S.KICK_ZUEGE} zufällige 2-opt-Züge; der Abstieg nimmt sie leicht zurück. |\n")
o1, o2 = st.columns(2)
namen = ["db_global", f"db_lokal (w ≤ {settings.abschnitt})", "kick_2opt"]
o1.plotly_chart(V.build_operator_balken(namen, [a.kz_ils[op].verschieden for op in S.OPERATOREN]), width="stretch", key="operator_chart")
o1.markdown(
    f"**Instanz der Seite, {C.LIVE_ILS_LAEUFE} Läufe je Operator, {settings.ils}·n = {settings.ils * settings.n} Störungen je Lauf**\n\n"
    "| Operator | verschiedene Endpunkte | Läufe in der Referenz | FDC | Auswertungen je Lauf |\n|---|---|---|---|---|\n"
    + "".join(f"| {name} | {a.kz_ils[op].verschieden} | {EV.prozent(a.kz_ils[op].treffer)} | {EV.fdc_text(a.kz_ils[op].fdc)} | {EV.tsd(a.kz_ils[op].auswertungen_je_lauf)} |\n"
              for name, op in zip(namen, S.OPERATOREN)))
schl_g, schl_l = M.ils_schluessel("db_global", 5, M.KURZ), M.ils_schluessel("db_lokal", settings.abschnitt, M.KURZ)
o2.plotly_chart(V.build_paare([e["ils"][schl_g]["verschieden"] for e in zell_liste], [e["ils"][schl_l]["verschieden"] for e in zell_liste], f"db_lokal (w ≤ {settings.abschnitt})"),
                width="stretch", key="paare_chart")
o2.caption(f"Vorgerechnete Zelle {TB.zellname(*zelle)}: {len(zell_liste)} Instanzen, kurze ILS (2·n Störungen), {M.ILS_LAEUFE} Läufe je Instanz und Operator. Grün: db_lokal endet in mehr verschiedenen Touren, rot: in weniger, grau: gleich viele.")
op_zeilen = {TB.zellname(f, k): TB.operator_zeile(TB.eintraege(daten, "zellen", f, k), settings.abschnitt) for f, k in M.ZELLEN}
kick_zeilen = {TB.zellname(f, k): TB.operator_zeile(TB.eintraege(daten, "zellen", f, k), 5, gegen="kick_2opt") for f, k in M.ZELLEN}


def _bereich(z):
    return "nicht bestimmbar" if z["bereich"] is None else f"[{EV.de(z['bereich'][0])}; {EV.de(z['bereich'][1])}]"


st.markdown(
    f"**Vorgerechnet: verschiedene Endpunkte, db_lokal (w ≤ {settings.abschnitt}) geteilt durch db_global, je Instanz gepaart** (kurze ILS, {M.ILS_LAEUFE} Läufe; Vertrauensbereich des Medians aus Ordnungsstatistiken, Überdeckung mindestens 95 %)\n\n"
    "| Zelle | db_global: Endpunkte | db_lokal: Endpunkte | Verhältnis (Median) | Vertrauensbereich | db_lokal mehr / gleich / weniger | kick_2opt geteilt durch db_global (Median) |\n|---|---|---|---|---|---|---|\n"
    + "".join(f"| {name} | {spanne(z['verschieden_global'], 1)} | {spanne(z['verschieden'], 1)} | {EV.de(z['verhaeltnis']['median'])} | {_bereich(z)} | {z['mehr']} / {z['gleich']} / {z['weniger']} | {EV.de(kick_zeilen[name]['verhaeltnis']['median'])} |\n"
              for name, z in op_zeilen.items()))
zeige(EV.anker_operator(settings.abschnitt, op_zeilen))
lang_zeilen = {op: {TB.zellname(f, k): TB.laenge_zeile(TB.eintraege(daten, "zellen", f, k), op, 5) for f, k in M.ZELLEN} for op in ("db_global", "db_lokal")}
st.markdown(
    f"**Vorgerechnet: 2·n gegen 10·n Störungen** ({M.INSTANZEN} Instanzen je Zelle, {M.ILS_LAEUFE} Läufe; db_lokal mit w ≤ 5; Median über die Instanzen)\n\n"
    "| Zelle | Operator | verschiedene Endpunkte 2·n → 10·n | Läufe in der Referenz 2·n → 10·n | weniger Endpunkte in | Auswertungen je Lauf 2·n → 10·n | Faktor |\n|---|---|---|---|---|---|---|\n"
    + "".join(f"| {name} | {op} | {EV.de(z['verschieden_kurz']['median'], 1)} → {EV.de(z['verschieden_lang']['median'], 1)} | {EV.prozent(z['treffer_kurz']['median'])} → {EV.prozent(z['treffer_lang']['median'])} | "
              f"{z['weniger']} von {z['instanzen']} | {EV.tsd(z['kosten_kurz']['median'])} → {EV.tsd(z['kosten_lang']['median'])} | {EV.de(z['kostenfaktor']['median'], 1)} |\n"
              for op, zz in lang_zeilen.items() for name, z in zz.items()))
zeige(EV.anker_laenge(lang_zeilen["db_global"], "db_global"))
zeige(EV.anker_laenge(lang_zeilen["db_lokal"], "db_lokal mit Abschnitten höchstens 5"))
st.caption("Die Störung ist hier die Stellschraube der Stichprobe (welche Endpunkte man zu sehen bekommt). Welche Störung bei gleichem Aufwand die kürzeste Tour am häufigsten liefert, misst diese Demo nicht.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    f"""
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Zählweise voll** | Alle Zahlen dieser Seite gelten für die Zählweise voll: jeder bewertete Nachbar zählt eine Auswertung. Mit Listen oder Warteschlange kostet ein Abstieg weniger, und mit Listen endet er nicht immer in einem vollen 2-opt-Optimum. Zahlen dazu stehen hier nicht. | die Demo der Reihe zu Nachbarschaften (Zählweise umschalten) |
| **Steilster Abstieg** | Mit erster Verbesserung (First Improvement) hängt der Endpunkt an der Reihenfolge der Züge; die Stichprobe der Endpunkte ist dann eine andere. Nicht gemessen. | - |
| **Nachbarschaft 2-opt** | Unter Or-opt, 3-opt oder Lin-Kernighan gibt es andere lokale Optima und andere Abstände. Nicht gemessen. | die Demo der Reihe zu Nachbarschaften |
| **Referenz ist die kürzeste Tour** | Über {C.HELD_KARP_BIS} Orten ist die Referenz nur die beste gefundene Tour. Ist sie nicht optimal, messen FDC und Trefferanteil den Abstand zu einem guten lokalen Optimum. | - |
| **Gruppe = Komponente eines Abstandsgraphen** | Die Zahl der Gruppen hängt an Schwelle und Mindestanteil. Das Local Optima Network der Literatur (Kanten = Übergänge durch Störung) ist etwas anderes und hier nicht gemessen. | - |
| **n bis 61, zwei Familien** | Größere Instanzen (n ab 100), Gitter und Straßennetze sind in der Stichprobe nicht gemessen. Berichte über mehrere Trichter in der Literatur nutzen Chained Lin-Kernighan an größeren Instanzen: die Messungen sind nicht dieselben; ein Widerspruch ist hier nicht gezeigt. | - |
| **Merkmale helfen bei der Verfahrenswahl** | Nicht geprüft und nicht gesichert: FDC und Gruppenzahl sind hier Beschreibungen, keine Entscheidungsregeln. | die Demo der Reihe zum Auswählen von Verfahren |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Gegeben** sind $n$ Orte mit Entfernungen $d_{uv} = d_{vu} \ge 0$. **Gesucht** ist eine Rundtour $\pi$ (jede Stadt genau einmal, zurück zum Start) mit kleinster Länge. Zwei Touren gelten als gleich, wenn sie dieselben Kanten haben; es gibt $(n-1)!/2$ verschiedene.

| Symbol | Bedeutung |
|---|---|
| $E(\pi)$ | Menge der $n$ ungerichteten Kanten der Tour $\pi$ |
| $f(\pi)$ | Tourlänge |
| $N(\pi)$ | 2-opt-Nachbarn von $\pi$, $\lvert N(\pi)\rvert = n(n-3)/2$ |
| $\delta(\pi, \sigma)$ | Kantenabstand |
| $\pi^{*}$ | Referenztour |
| $s$ | Schwelle der Gruppierung in Kanten, $s \ge 3$ |

**Länge und Nachbarschaft.**

$$f(\pi) = \sum_{\{u,v\} \in E(\pi)} d_{uv}$$

Ein 2-opt-Zug entfernt zwei Kanten $\{a,b\}$ und $\{c,e\}$ der Tour (in Tourrichtung $a \to b \dots c \to e$) und setzt $\{a,c\}$ und $\{b,e\}$ ein; die Längenänderung ist

$$\Delta = (d_{ac} + d_{be}) - (d_{ab} + d_{ce}).$$

$\pi$ ist ein **lokales Optimum**, wenn kein Nachbar strikt kürzer ist. Der **steilste Abstieg** geht immer zum Nachbarn mit dem kleinsten $\Delta$, solange $\Delta < 0$. In der Zählweise voll kostet ein Abstieg mit $k$ Schritten

$$1 + (k + 1) \cdot \frac{n(n-3)}{2}$$

Auswertungen: 1 für die Bewertung der Starttour, dann je Durchgang alle Nachbarn (der letzte Durchgang stellt nur fest, dass kein Zug mehr verkürzt).

**Kantenabstand.**

$$\delta(\pi, \sigma) = n - \lvert E(\pi) \cap E(\sigma) \rvert$$

Er liegt zwischen 0 und $n$, ist symmetrisch und genau für gleiche Touren 0. Zwei 2-opt-Nachbarn haben Abstand 2. Umgekehrt: teilen zwei Touren $n-2$ Kanten, so bleiben zwei Wege, die sich außer mit den alten zwei Kanten nur auf eine Art zu einer Rundtour schließen lassen, und das ist der 2-opt-Zug (für $n = 5$ bis $9$ zusätzlich aufgezählt, siehe Tests). Zwei verschiedene lokale Optima verschiedener Länge haben darum nie Abstand 2, und bei paarweise verschiedenen Tourlängen gruppiert eine Schwelle unter 3 nichts.

**Fitness-Distanz-Korrelation.** Für die verschiedenen Endpunkte $\pi_1, \dots, \pi_m$ ohne die Referenz, mit $x_i = \delta(\pi_i, \pi^{*})$ und $y_i = f(\pi_i)$:

$$r = \frac{\sum_i (x_i - \bar{x})(y_i - \bar{y})}{\sqrt{\sum_i (x_i - \bar{x})^2 \, \sum_i (y_i - \bar{y})^2}}$$

Mit $m < 4$ oder ohne Streuung in $x$ oder $y$ ist $r$ nicht definiert. Jeder verschiedene Endpunkt zählt einmal, unabhängig davon, wie viele Abstiege in ihm enden.

**Gruppen.** Der Graph $G_s$ hat die verschiedenen Endpunkte als Knoten und eine Kante zwischen $\pi_i$ und $\pi_j$, wenn $\delta(\pi_i, \pi_j) \le s$. Die Gruppen sind seine Zusammenhangskomponenten. Eine Gruppe ist groß, wenn mindestens der Mindestanteil der Abstiege in ihren Endpunkten endet.

**Iterated Local Search.** Start: steilster Abstieg von einer Zufallstour zu $\pi$. Dann $L$-mal: $\pi' = \text{Abstieg}(\text{Störung}(\pi))$; ist $f(\pi') \le f(\pi)$, wird $\pi \leftarrow \pi'$. Hier ist $L = 2n$ oder $L = 10n$.

Das ist ein vollständiges Modell der Messung, kein ganzzahliges Programm der Rundtour: die Demo sucht nicht die kürzeste Tour, sondern beschreibt die Lage der lokalen Optima. Bis 15 Orte liefert die dynamische Programmierung über Teilmengen (Bellman-Held-Karp) die kürzeste Tour als Beweis.

**Literatur** (Stufe der Prüfung in Klammern; nichts hier ist neu, neu ist nur die Vorführung mit Zähleinheiten):
- Boese, Kahng, Muddu (1994), „A new adaptive multi-start technique for combinatorial global optimizations“, Operations Research Letters: Kantenabstand und die Vermutung eines großen Tals für 2-opt (Berichtsfassung gelesen).
- Jones, Forrest (1995), „Fitness distance correlation as a measure of problem difficulty for genetic algorithms“, ICGA: die Fitness-Distanz-Korrelation; sie setzt ein bekanntes globales Optimum voraus (nur Zusammenfassung gelesen).
- Hains, Whitley, Howe (2011), „Revisiting the big valley search space structure in the TSP“, Journal of the Operational Research Society 62: mehrere Trichter nahe dem Optimum unter 2-opt (nur Zusammenfassung gelesen, Volltext nicht gelesen).
- Ochoa, Veerapen (2018), „Mapping the global structure of TSP fitness landscapes“, Journal of Heuristics 24(3): mehrere Trichter bei den meisten Instanzen, gemessen mit Chained Lin-Kernighan und Local Optima Networks (nur Zusammenfassung gelesen).
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Landschaften: Rauigkeit bis Verfahrenswahl](https://sebastianhanisch.net/konzepte-landschaften-einstellung-vergleich.html)."
)
