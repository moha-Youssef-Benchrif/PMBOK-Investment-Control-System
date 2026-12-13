"""Module 2 – Audit des documents existants."""
import plotly.graph_objects as go, pandas as pd
from dash import html, dcc, Input, Output
from components.ui import *
from services import data_service as dsv
ID, TITLE = "audit", "2. Audit initial"


def layout(R, scen, theme):
    sd = R["audit_sens"]
    f = go.Figure([go.Bar(x=sd.scenario, y=sd.doc_van, name="VAN publiée", marker_color="#64748B"), go.Bar(x=sd.scenario, y=sd.van, name="VAN recalculée", marker_color="#2563EB")]); f.update_layout(barmode="group")
    c = R["audit_case"]
    return section("Audit des documents existants", kpi_row([(str(len(R["anomalies"])), "anomalies relevées", "#EF4444"), (fr(c["npv"], 0) + " DH", "VAN du cas d'origine (5 M DH)", "#2563EB"), (pc(c["irr"]), "TRI du cas d'origine", "#2563EB"), (str(int((sd.status == "Erroné").sum())) + " / 6", "VAN fausses dans le tableau d'origine", "#EF4444")]),
                   html.Div([html.Label("Filtrer par gravité : "), dcc.Dropdown(id="audit-sev", options=["Toutes", "Critique", "Majeure", "Moyenne", "Mineure"], value="Toutes", clearable=False, style={"width": "220px"})], className="bar"),
                   html.Div(id="audit-table"), graph(f, theme, title="VAN du tableau de sensibilité : publiée vs recalculée (DH)"),
                   note("le recalcul indépendant montre que trois VAN sur six sont fausses : le cas d'origine est plus robuste au taux mais plus fragile aux flux.", "ne publier aucune sensibilité sans recalcul indépendant."))


def register(app):
    @app.callback(Output("audit-table", "children"), Input("audit-sev", "value"))
    def _t(sev):
        R = dsv.get_results(); df = pd.DataFrame(R["anomalies"], columns=["id", "gravite", "source", "constat", "correction"])
        if sev != "Toutes": df = df[df.gravite == sev]
        return table(df, page_size=8)
