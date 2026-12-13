"""Module 9 – Communications."""
import pandas as pd, plotly.graph_objects as go
from dash import html, dcc, Input, Output, State
from components.ui import *
from models import dataset as ds
ID, TITLE = "comm", "9. Communications"


def layout(R, scen, theme):
    n = len(R["stake"])
    return section("Gestion des communications", kpi_row([(str(n), "parties prenantes", "#2563EB"), (str(n * (n - 1) // 2), "canaux potentiels n(n−1)/2", "#F59E0B"), (str(len(ds.COMM_PLAN)), "flux du plan de communication", "#10B981")]),
                   html.Div([html.Label("Nombre d'acteurs n : "), dcc.Slider(id="com-n", min=3, max=30, step=1, value=n, marks={i: str(i) for i in (3, 8, 12, 15, 20, 25, 30)}, tooltip={"placement": "bottom"})], className="bar"), html.Div(id="com-chart"),
                   html.H3("Plan de communication"), table(pd.DataFrame(ds.COMM_PLAN, columns=["information", "destinataires", "frequence", "canal", "responsable"])),
                   note("le nombre de canaux croît comme n²/2 : 15 acteurs → 105 canaux.", "centraliser le reporting via le PMO et alerter sous 24 h dès que CPI ou SPI < 0,90."))


def register(app):
    @app.callback(Output("com-chart", "children"), Input("com-n", "value"), State("theme", "data"))
    def _c(n, theme):
        xs = list(range(3, 31)); f = go.Figure(go.Scatter(x=xs, y=[k * (k - 1) // 2 for k in xs], mode="lines", line=dict(color="#F59E0B", width=3))); f.add_scatter(x=[n], y=[n * (n - 1) // 2], mode="markers+text", text=[f"n={n} : {n * (n - 1) // 2}"], textposition="top left", marker=dict(size=14, color="#EF4444"))
        return graph(f, theme or "light", title="Explosion des canaux de communication", xtitle="nombre d'acteurs", ytitle="canaux", height=340)
