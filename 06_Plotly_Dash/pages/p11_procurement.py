"""Module 11 – Approvisionnements : scoring multicritère à poids modifiables."""
import numpy as np, plotly.graph_objects as go
from dash import html, dcc, Input, Output, State
from components.ui import *
from models import analysis as an, dataset as ds
ID, TITLE = "procurement", "11. Approvisionnements"
CRIT = ds.SUPPLIER_CRITERIA


def layout(R, scen, theme):
    inputs = [html.Div([html.Label(c, style={"fontSize": "12px"}), dcc.Input(id=f"w-{i}", type="number", min=0, max=100, step=1, value=round(w * 100), style={"width": "64px", "marginLeft": "6px"})], style={"marginRight": "12px"}) for i, (c, w) in enumerate(zip(CRIT, ds.SUPPLIER_WEIGHTS))]
    return section("Gestion des approvisionnements", html.Div([html.B("Poids des critères (%, renormalisés à 100 %) : "), *inputs], className="bar"), html.Div(id="proc-out"),
                   note("les poids de référence somment à 100 % (prix 20, qualité 15, délais 15, fiabilité 10, risques 10, capacité 10, TCO 20) ; modifier les poids ci-dessus teste la robustesse du classement.", "attribuer au meilleur rapport valeur/prix avec garantie de bonne exécution et pénalités de retard."))


def register(app):
    @app.callback(Output("proc-out", "children"), [Input(f"w-{i}", "value") for i in range(len(CRIT))], State("theme", "data"))
    def _s(*args):
        *ws, theme = args; ws = np.array([float(w or 0) for w in ws]); tot = ws.sum()
        if tot <= 0: return note("la somme des poids est nulle : saisir au moins un poids positif.")
        s = an.score_suppliers(list(ws / tot)).sort_values("Score"); best = s.Score.idxmax()
        f = go.Figure(go.Bar(y=[i.replace(" (fictif)", "") for i in s.index], x=s.Score, orientation="h", marker_color=["#2563EB" if i == best else "#94A3B8" for i in s.index], text=[fr(v, 1) for v in s.Score], textposition="outside")); f.update_xaxes(range=[0, 100])
        return html.Div([kpi_row([(best.replace(" (fictif)", ""), "offre classée 1re", "#10B981"), (fr(s.Score.max(), 1), "score /100", "#2563EB"), (fr(tot, 0) + " %", "somme saisie (renormalisée)", "#F59E0B" if abs(tot - 100) > 0.5 else "#10B981")]), graph(f, theme or "light", title="Score pondéré /100", height=400),
                         table(s.sort_values("Rang").reset_index().rename(columns={"supplier": "fournisseur"})[["fournisseur", "price", "lead_weeks", "tco", "Score", "Rang"]], page_size=8)])
