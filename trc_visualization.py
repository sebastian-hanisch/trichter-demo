"""Plotly-Abbildungen (alle Achsen gesperrt, damit Wischen auf dem Telefon die Seite scrollt)."""

import numpy as np
import plotly.graph_objects as go

import trc_constants as C

_LAYOUT = dict(margin=dict(l=10, r=10, t=40, b=10), height=380, legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
_FEST = dict(fixedrange=True)
_VOLL = dict(marker=dict(opacity=1))


def _fertig(fig, titel, xtitel, ytitel, **extra):
    fig.update_layout(title=titel, **{**_LAYOUT, **extra})
    fig.update_xaxes(title=xtitel, **_FEST)
    fig.update_yaxes(title=ytitel, **_FEST)
    return fig


def build_streu(abstaende, laengen, haeufigkeit, ref_laenge, marken=None, grosse=()):
    """Güte gegen Abstand: jeder verschiedene Endpunkt ein Punkt (Größe = Zahl der Abstiege), Länge in Prozent über der Referenz."""
    x = np.asarray(abstaende)
    y = 100.0 * (np.asarray(laengen, dtype=float) / ref_laenge - 1.0)
    h = np.asarray(haeufigkeit, dtype=float)
    groesse = 7.0 + 22.0 * np.sqrt(h / max(1.0, h.max()))
    ref = x == 0
    farben = [C.COLOR_MAIN] * len(x)
    if marken is not None:
        farbe_von = {g: C.GRUPPEN_FARBEN[k % len(C.GRUPPEN_FARBEN)] for k, g in enumerate(grosse)}
        farben = [farbe_von.get(g, C.COLOR_OTHER) for g in marken]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x[~ref], y=y[~ref], mode="markers", name="Endpunkt",
        marker=dict(size=groesse[~ref], color=[f for f, r in zip(farben, ref) if not r], line=dict(width=0.5, color="white")),
        customdata=h[~ref], hovertemplate="Abstand %{x} Kanten<br>%{y:.2f} % über der Referenz<br>%{customdata:.0f} Abstiege<extra></extra>",
        selected=_VOLL, unselected=_VOLL))
    if ref.any():
        fig.add_trace(go.Scatter(
            x=x[ref], y=y[ref], mode="markers", name="Referenz", marker=dict(size=groesse[ref] + 4, color=C.COLOR_REF, symbol="star"),
            customdata=h[ref], hovertemplate="Referenz<br>%{customdata:.0f} Abstiege<extra></extra>", selected=_VOLL, unselected=_VOLL))
    return _fertig(fig, "Güte gegen Abstand", "Kantenabstand zur Referenz", "Länge über der Referenz in %")


def build_aufzaehlung(abstand, laengen, ziel, optima, global_index):
    """Alle Touren: Länge gegen Kantenabstand zur kürzesten Tour, gefärbt nach dem Optimum, in dem der steilste Abstieg endet."""
    abstand = np.asarray(abstand)
    laengen = np.asarray(laengen, dtype=float)
    ziel = np.asarray(ziel)
    reihenfolge = sorted(optima, key=lambda o: (o != global_index, laengen[o]))
    fig = go.Figure()
    art = go.Scattergl if len(laengen) > 3000 else go.Scatter
    for k, o in enumerate(reihenfolge):
        maske = ziel == o
        versatz = (k - (len(reihenfolge) - 1) / 2.0) * min(0.12, 0.6 / max(1, len(reihenfolge)))
        fig.add_trace(art(
            x=abstand[maske] + versatz, y=laengen[maske], mode="markers",
            name=f"endet im Optimum der Länge {laengen[o]:.0f}".replace(".", ",") + (" (kürzeste Tour)" if o == global_index else ""),
            marker=dict(size=5 if len(laengen) > 3000 else 9, color=C.GRUPPEN_FARBEN[k % len(C.GRUPPEN_FARBEN)], opacity=0.55 if len(laengen) > 3000 else 0.9),
            hovertemplate="Abstand %{x:.0f} Kanten<br>Länge %{y:.1f}<extra></extra>"))
    fig.add_trace(go.Scatter(
        x=abstand[reihenfolge], y=laengen[reihenfolge], mode="markers", name="lokales Optimum",
        marker=dict(size=15, symbol="diamond-open", color="black", line=dict(width=2)),
        hovertemplate="lokales Optimum<br>Abstand %{x} Kanten<br>Länge %{y:.1f}<extra></extra>", selected=_VOLL, unselected=_VOLL))
    return _fertig(fig, "Alle Touren: Länge gegen Abstand zur kürzesten Tour", "Kantenabstand zur kürzesten Tour", "Tourlänge", height=420)


def build_graph(lage, paare, schwelle, marken, haeufigkeit, grosse):
    """Abstandsgraph der Endpunkte: Kante, wenn der Kantenabstand höchstens die Schwelle ist; große Gruppen farbig, der Rest grau."""
    lage = np.asarray(lage, dtype=float)
    h = np.asarray(haeufigkeit, dtype=float)
    fig = go.Figure()
    zeilen, spalten = np.nonzero(np.triu(np.asarray(paare) <= schwelle, 1))
    if len(zeilen):
        if len(zeilen) > 4000:   # sehr dichte Graphen: nur die kürzesten 4000 Kanten zeichnen (die Gruppen bleiben vollständig gerechnet)
            ordnung = np.argsort(np.asarray(paare)[zeilen, spalten], kind="stable")[:4000]
            zeilen, spalten = zeilen[ordnung], spalten[ordnung]
        xs = np.column_stack([lage[zeilen, 0], lage[spalten, 0], np.full(len(zeilen), np.nan)]).ravel()
        ys = np.column_stack([lage[zeilen, 1], lage[spalten, 1], np.full(len(zeilen), np.nan)]).ravel()
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(width=0.6, color="rgba(120,120,120,0.35)"), hoverinfo="skip", showlegend=False))
    farbe_von = {g: C.GRUPPEN_FARBEN[k % len(C.GRUPPEN_FARBEN)] for k, g in enumerate(grosse)}
    farben = [farbe_von.get(g, C.COLOR_OTHER) for g in marken]
    fig.add_trace(go.Scatter(
        x=lage[:, 0], y=lage[:, 1], mode="markers", showlegend=False,
        marker=dict(size=6.0 + 20.0 * np.sqrt(h / max(1.0, h.max())), color=farben, line=dict(width=0.5, color="white")),
        customdata=np.column_stack([h, np.asarray(marken)]), hovertemplate="%{customdata[0]:.0f} Abstiege<br>Gruppe %{customdata[1]:.0f}<extra></extra>",
        selected=_VOLL, unselected=_VOLL))
    fig.update_layout(title=f"Abstandsgraph der Endpunkte bei Schwelle {schwelle} Kanten", **{**_LAYOUT, "height": 420})
    fig.update_xaxes(visible=False, **_FEST)
    fig.update_yaxes(visible=False, **_FEST)
    return fig


def build_kurve(kurve, schwelle, band=None):
    """Zahl großer Gruppen und Anteil der größten Gruppe gegen die Schwelle. `band`: Liste (Schwelle, Median, Min, Max, Median des Anteils) der vorgerechneten Zelle."""
    s = [k[0] for k in kurve]
    fig = go.Figure()
    if band:
        bs = [b[0] for b in band]
        fig.add_trace(go.Scatter(x=bs + bs[::-1], y=[b[3] for b in band] + [b[2] for b in band][::-1], fill="toself", fillcolor="rgba(76,120,168,0.18)",
                                 line=dict(width=0), name="große Gruppen: kleinster bis größter Wert der Zelle", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=bs, y=[b[1] for b in band], mode="lines", line=dict(color=C.COLOR_LINE, dash="dot"), name="große Gruppen: Median der Zelle"))
        fig.add_trace(go.Scatter(x=bs, y=[b[4] for b in band], mode="lines", line=dict(color=C.COLOR_SECOND, dash="dot"), name="Anteil der größten Gruppe: Median der Zelle", yaxis="y2"))
    fig.add_trace(go.Scatter(x=s, y=[k[1] for k in kurve], mode="lines+markers", line=dict(color=C.COLOR_LINE), name="große Gruppen (Instanz der Seite)"))
    fig.add_trace(go.Scatter(x=s, y=[k[2] for k in kurve], mode="lines+markers", line=dict(color=C.COLOR_SECOND), name="Anteil der größten Gruppe (Instanz der Seite)", yaxis="y2"))
    fig.add_vline(x=schwelle, line=dict(color="gray", dash="dash"))
    hoch = max([k[1] for k in kurve] + ([b[3] for b in band] if band else []) + [1])
    fig.update_layout(title="Gruppen gegen die Schwelle",
                      yaxis2=dict(title="Anteil der größten Gruppe", overlaying="y", side="right", range=[0, 1.05], fixedrange=True, tickformat=".0%", dtick=0.25, showgrid=False),
                      **{**_LAYOUT, "height": 480, "margin": dict(l=10, r=10, t=40, b=10),
                         "legend": dict(orientation="h", yanchor="top", y=-0.22, x=0)})
    fig.update_xaxes(title="Schwelle in Kanten", dtick=1, **_FEST)
    fig.layout.yaxis.update(title="große Gruppen", range=[0, hoch + 0.4], dtick=1, fixedrange=True)
    return fig


def build_paare(global_, lokal, name_lokal):
    """Gepaarter Vergleich je Instanz: verschiedene Endpunkte unter db_global und unter db_lokal, eine Linie je Instanz."""
    fig = go.Figure()
    for a, b in zip(global_, lokal):
        fig.add_trace(go.Scatter(x=["db_global", name_lokal], y=[a, b], mode="lines+markers", showlegend=False,
                                 line=dict(color=C.COLOR_MAIN if b > a else (C.COLOR_OTHER if b == a else C.COLOR_REF), width=1.5),
                                 hovertemplate="%{x}: %{y} verschiedene Endpunkte<extra></extra>"))
    return _fertig(fig, "Verschiedene Endpunkte je Instanz (eine Linie je Instanz)", "", "verschiedene Endpunkte", height=360)


def build_operator_balken(namen, werte):
    fig = go.Figure(go.Bar(x=namen, y=werte, marker_color=[C.COLOR_LINE, C.COLOR_MAIN, C.COLOR_SECOND][: len(namen)],
                           hovertemplate="%{x}: %{y} verschiedene Endpunkte<extra></extra>"))
    return _fertig(fig, "Verschiedene Endpunkte an der Instanz der Seite", "", "verschiedene Endpunkte", height=320)
