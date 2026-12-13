"""Module 16 – Alertes et recommandations (18 règles déterministes – pas d'IA)."""
import plotly.graph_objects as go
from dash import html, dcc, Input, Output
from components.ui import *
from services import data_service as dsv
from models import rules as RL
ID, TITLE = "alerts", "16. Alertes"


def fmtx(x, f): return pc(x) if "%" in f else fr(x, 2)     # même format pour la valeur et les deux seuils


def fmtv(r): return fmtx(r.value, r.fmt)


def layout(R, scen, theme):
    al = dsv.alerts(R); n = al.status.value_counts()
    f = go.Figure(go.Pie(labels=["CRITIQUE", "ATTENTION", "OK"], values=[int(n.get(k, 0)) for k in ("CRITIQUE", "ATTENTION", "OK")], hole=.55, marker_colors=["#EF4444", "#F59E0B", "#10B981"]))
    return section("Alertes et recommandations", html.Div([graph(f, theme, title="Répartition des statuts", height=300), kpi_row([(str(int(n.get("CRITIQUE", 0))), "critiques", "#EF4444"), (str(int(n.get("ATTENTION", 0))), "attention", "#F59E0B"), (str(int(n.get("OK", 0))), "dans la cible", "#10B981")])], className="grid2"),
                   html.Div([html.Label("Statut : "), dcc.Dropdown(id="al-st", options=["Tous", "CRITIQUE", "ATTENTION", "OK"], value="Tous", clearable=False, style={"width": "180px"}), html.Label("Domaine : "), dcc.Dropdown(id="al-dm", options=["Tous"] + sorted(al.domain.unique()), value="Tous", clearable=False, style={"width": "200px"})], className="bar"), html.Div(id="al-out"),
                   note("chaque alerte compare un indicateur à deux seuils modifiables (feuille Hypotheses) ; il ne s'agit pas d'intelligence artificielle mais de règles auditables, identiques en Excel et en Python.", "attribuer à chaque alerte critique un responsable et une échéance."))


def register(app):
    @app.callback(Output("al-out", "children"), Input("al-st", "value"), Input("al-dm", "value"))
    def _a(st, dm):
        al = dsv.alerts(dsv.get_results())
        if st != "Tous": al = al[al.status == st]
        if dm != "Tous": al = al[al.domain == dm]
        al = al.assign(valeur=[fmtv(r) for r in al.itertuples()], warn=[fmtx(r.warn, r.fmt) for r in al.itertuples()], crit=[fmtx(r.crit, r.fmt) for r in al.itertuples()]).sort_values("rank")
        return table(al[["id", "domain", "indicator", "valeur", "warn", "crit", "status", "recommendation"]], status_col="status", page_size=10)
