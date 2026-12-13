"""Module 8 – Qualité : Pareto, carte I-MR, conformité, coût de la qualité."""
import numpy as np, plotly.graph_objects as go
from plotly.subplots import make_subplots
from dash import html
from components.ui import *
ID, TITLE = "quality", "8. Qualité"


def layout(R, scen, theme):
    p, im, cf, coq = R["pareto"], R["imr"], R["conf"], R["coq"]
    f1 = make_subplots(specs=[[{"secondary_y": True}]]); f1.add_bar(x=p.cause, y=p.n, name="Nombre", secondary_y=False); f1.add_scatter(x=p.cause, y=p.cum * 100, name="% cumulé", mode="lines+markers", secondary_y=True, line=dict(color="#EF4444"))
    x = np.asarray(im["x"], float); f2 = go.Figure(go.Scatter(y=x, mode="lines+markers", name="résistance")); [f2.add_hline(y=v, line_dash="dash", line_color=c, annotation_text=t) for v, c, t in ((im["mean"], "#10B981", "X̄"), (im["ucl"], "#EF4444", "LCS"), (im["lcl"], "#EF4444", "LCI"), (im["lsl"], "#F59E0B", "LSL"))]
    f3 = go.Figure(go.Bar(y=cf.controle, x=cf.taux, orientation="h", marker_color=["#EF4444" if t < .9 else "#10B981" for t in cf.taux], text=[pc(t, 0) for t in cf.taux])); f3.add_vline(x=.95, line_dash="dash", annotation_text="cible 95 %"); f3.update_xaxes(range=[.7, 1])
    f4 = go.Figure(go.Pie(labels=["Prévention", "Évaluation", "Défaillances internes", "Défaillances externes"], values=[coq["prevention"], coq["appraisal"], coq["internal_failure"], coq["external_failure"]], hole=.5))
    conf = cf.conformes.sum() / cf.inspections.sum()
    return section("Gestion de la qualité", kpi_row([(pc(conf), "conformité au 1er contrôle (cible 95 %)", "#EF4444" if conf < .9 else "#F59E0B"), (fr(im["cpk"], 2), "Cpk béton (cible 1,33)", "#EF4444" if im["cpk"] < 1 else "#10B981"), (pc(coq["pct_of_ac"]), "coût de la qualité / AC", "#F59E0B"), (pc(coq["failure_pct_of_ac"]), "coût de la non-qualité / AC", "#EF4444")]),
                   html.Div([graph(f1, theme, title="Pareto des non-conformités", height=380), graph(f2, theme, title="Carte de contrôle individuelle – béton à 28 jours (MPa)", height=380)], className="grid2"),
                   html.Div([graph(f3, theme, title="Conformité par nature de contrôle", height=380), graph(f4, theme, title="Répartition du coût de la qualité", height=380)], className="grid2"),
                   note(f"conformité {pc(conf)} et Cpk {fr(im['cpk'], 2)} : le béton est stable mais non capable ; {im['below_lsl']} lot(s) sous la spécification.", "renforcer les points d'arrêt béton / dallage et investir en prévention."))
