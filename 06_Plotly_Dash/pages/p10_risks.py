"""Module 10 – Risques : registre, matrice 5×5, EMV."""
import numpy as np, plotly.graph_objects as go
from dash import html, dcc, Input, Output, State
from components.ui import *
from services import data_service as dsv
ID, TITLE = "risks", "10. Risques"


def layout(R, scen, theme):
    rk = R["risks"]
    return section("Gestion des risques", kpi_row([(str(len(rk)), "risques au registre", "#2563EB"), (mm(rk.emv_inh.sum(), 2), "EMV inhérente (M MAD)", "#EF4444"), (mm(rk.emv_res.sum(), 2), "EMV résiduelle (M MAD)", "#F59E0B"), (str(int((rk.score >= 15).sum())) + " → " + str(int((rk.score_res >= 15).sum())), "risques critiques (avant → après)", "#EF4444"), (fr(rk.emv_res.sum() / R["evm"]["contingency_left"], 2) + " ×", "EMV résiduelle / contingence restante", "#EF4444")]),
                   html.Div([html.Label("Vue : "), dcc.RadioItems(id="rk-view", options=[{"label": " Inhérent", "value": "inh"}, {"label": " Résiduel", "value": "res"}], value="inh", inline=True, inputStyle={"marginLeft": "12px"}),
                             html.Label("   Catégorie : "), dcc.Dropdown(id="rk-cat", options=["Toutes"] + sorted(rk.category.unique()), value="Toutes", clearable=False, style={"width": "220px"})], className="bar"), html.Div(id="rk-out"),
                   note(f"l'EMV résiduelle ({mm(rk.emv_res.sum())} M) dépasse la contingence restante ({mm(R['evm']['contingency_left'])} M).", "renforcer la contingence ou transférer les risques de prix par des contrats à prix ferme."))


def register(app):
    @app.callback(Output("rk-out", "children"), Input("rk-view", "value"), Input("rk-cat", "value"), State("theme", "data"))
    def _r(view, cat, theme):
        rk = dsv.get_results()["risks"]; d = rk if cat == "Toutes" else rk[rk.category == cat]
        p, i, e = ("P_score", "I_score", "emv_inh") if view == "inh" else ("P_score_res", "I_score", "emv_res"); sc = "score" if view == "inh" else "score_res"
        z = np.outer(np.arange(1, 6), np.arange(1, 6)); f = go.Figure(go.Heatmap(z=z, x=[1, 2, 3, 4, 5], y=[1, 2, 3, 4, 5], colorscale=[[0, "#D1FAE5"], [.4, "#FEF3C7"], [.7, "#FED7AA"], [1, "#FCA5A5"]], showscale=False, hoverinfo="skip"))
        for (pp, ii), g in d.groupby([p, i]): f.add_annotation(x=ii, y=pp, text=" ".join(g.id.str[1:]), showarrow=False, font=dict(size=11, color="#0B1220"))
        f.update_xaxes(title="Impact (1–5)", dtick=1); f.update_yaxes(title="Probabilité (1–5)", dtick=1)
        top = d.sort_values(e, ascending=False).head(10); fb = go.Figure(go.Bar(y=(top.id + " " + top.name.str[:34]), x=top[e] / 1e6, orientation="h", marker_color="#EF4444" if view == "inh" else "#10B981")); fb.update_yaxes(autorange="reversed")
        return html.Div([html.Div([graph(f, theme or "light", title="Matrice 5 × 5 (numéros = identifiants)", height=440), graph(fb, theme or "light", title="Top 10 par EMV (M MAD)", height=440)], className="grid2"),
                         html.H3("Registre filtré"), table(d[["id", "name", "category", "p_inh", "p_res", "score", "score_res", "emv_inh", "emv_res", "strategy", "owner"]], page_size=8)])
