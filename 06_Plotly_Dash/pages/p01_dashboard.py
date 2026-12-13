"""Module 1 – Tableau de bord exécutif."""
import numpy as np, plotly.graph_objects as go
from dash import html
from components.ui import *
from services import data_service as dsv
ID, TITLE = "dashboard", "1. Tableau de bord"


def layout(R, scen, theme):
    k = dsv.kpis(R, scen); al = dsv.alerts(R); cv = R["curves"]
    nc = int((al.status == "CRITIQUE").sum())
    cards = kpi_row([(mm(k["npv"], 2) + " MAD", f"VAN – scénario {scen}", "#10B981" if k["npv"] > 0 else "#EF4444"), (pc(k["irr"]), f"TRI (WACC {pc(k['wacc'])})", "#2563EB"), (f"{fr(k['cpi'], 3)} / {fr(k['spi'], 3)}", "CPI / SPI au mois 9", "#F59E0B"),
                     (mm(k["eac"]) + " MAD", "EAC ascendant (BAC 80 M)", "#2563EB"), (pc(k["p_on_time"]), "P(fin ≤ 78 sem.) – PERT", "#EF4444"), (pc(k["p_npv_neg"], 0), "P(VAN<0) – Monte Carlo", "#F59E0B"), (fr(k["dscr_min"], 2), "DSCR minimal (covenant 1,20)", "#10B981" if k["dscr_min"] >= 1.2 else "#EF4444"), (str(nc), "alertes critiques / 18", "#EF4444" if nc else "#10B981")])
    f1 = go.Figure([go.Scatter(x=cv.month, y=cv.pv / 1e6, name="PV", line=dict(color="#2563EB", width=3)), go.Scatter(x=cv.month[cv.month <= 9], y=(cv.ev / 1e6)[cv.month <= 9], name="EV", line=dict(color="#10B981", width=3)), go.Scatter(x=cv.month[cv.month <= 9], y=(cv.ac / 1e6)[cv.month <= 9], name="AC", line=dict(color="#EF4444", width=3))])
    f2 = go.Figure(go.Bar(x=list(R["ind"]), y=[R["ind"][s]["npv"] / 1e6 for s in R["ind"]], marker_color=["#EF4444", "#2563EB", "#10B981"], text=[fr(R["ind"][s]["npv"] / 1e6, 1) for s in R["ind"]], textposition="outside"))
    top = al.sort_values("rank").head(6)[["id", "domain", "indicator", "status"]]
    return section("Tableau de bord exécutif", cards, html.Div([graph(f1, theme, title="Courbes en S (M MAD)", height=360), graph(f2, theme, title="VAN par scénario (M MAD)", height=360)], className="grid2"),
                   html.H3("Six alertes les plus graves"), table(top, status_col="status", page_size=6),
                   note(f"le projet est rentable au scénario {scen} mais la probabilité de tenir 78 semaines n'est que de {pc(k['p_on_time'])} et {nc} indicateurs sont critiques.", "traiter d'abord les alertes critiques (module 16) avant le prochain comité."),
                   sub="Synthèse identique à la feuille Accueil du classeur Excel (mêmes règles de calcul). Données fictives.")
