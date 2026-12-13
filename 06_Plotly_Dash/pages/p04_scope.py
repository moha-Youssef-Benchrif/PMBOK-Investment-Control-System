"""Module 4 – Périmètre : WBS / CBS / traçabilité."""
import pandas as pd, plotly.express as px
from dash import html, dcc, Input, Output
from components.ui import *
from models import dataset as ds
from services import data_service as dsv
ID, TITLE = "scope", "4. Périmètre"


def layout(R, scen, theme):
    a = R["acts"].copy(); a["projet"] = "Entrepôt 15 000 m²"
    f = px.treemap(a, path=["projet", "phase", "id"], values="budget", color="phase", color_discrete_sequence=PAL)
    req = pd.DataFrame(ds.REQUIREMENTS, columns=["id", "exigence", "source", "lots", "verification"])
    return section("Gestion du périmètre", kpi_row([("40", "lots de travail (WBS)", "#2563EB"), ("6", "phases", "#06B6D4"), (str(len(req)), "exigences tracées", "#10B981"), (mm(a.budget.sum(), 1) + " MAD", "budget des lots (BAC)", "#2563EB")]),
                   graph(f, theme, title="Treemap du budget (MAD)", height=480),
                   html.H3("Matrice de traçabilité des exigences"), html.Div([html.Label("Source : "), dcc.Dropdown(id="scope-src", options=["Toutes"] + sorted(req.source.unique()), value="Toutes", clearable=False, style={"width": "240px"})], className="bar"), html.Div(id="scope-req"),
                   note("chaque exigence est reliée à au moins un lot et à un test de réception ; aucun lot n'est orphelin.", "geler le périmètre après l'APD et tout traiter par demande de changement."))


def register(app):
    @app.callback(Output("scope-req", "children"), Input("scope-src", "value"))
    def _r(src):
        df = pd.DataFrame(ds.REQUIREMENTS, columns=["id", "exigence", "source", "lots", "verification"])
        return table(df if src == "Toutes" else df[df.source == src], page_size=10)
