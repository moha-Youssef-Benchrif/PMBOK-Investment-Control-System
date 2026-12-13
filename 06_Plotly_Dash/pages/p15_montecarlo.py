"""Module 15 – Monte Carlo : distribution de la VAN et du coût, relance paramétrable."""
import numpy as np, plotly.graph_objects as go
from dash import html, dcc, Input, Output, State
from components.ui import *
from models import montecarlo as mcm
from services import data_service as dsv
ID, TITLE = "montecarlo", "15. Monte Carlo"


def _figs(df, summ, theme):
    v = df.npv / 1e6; f1 = go.Figure(go.Histogram(x=v, nbinsx=60, marker_color="#2563EB")); [f1.add_vline(x=float(np.percentile(v, q)), line_dash="dash", annotation_text=f"P{q}") for q in (10, 50, 90)]; f1.add_vline(x=0, line_color="#EF4444")
    c = np.sort(df.final_cost.values) / 1e6; f2 = go.Figure(go.Scatter(x=c, y=np.arange(1, len(c) + 1) / len(c), line=dict(color="#F59E0B", width=3))); f2.add_vline(x=88, line_dash="dash", annotation_text="baseline 88 M", annotation_position="top left"); f2.add_vline(x=90, line_dash="dot", annotation_text="enveloppe 90 M", annotation_position="top right")
    kp = kpi_row([(pc(summ["p_npv_neg"], 1), "P(VAN < 0)", "#EF4444"), (mm(df.npv.mean(), 2), "VAN moyenne (M MAD)", "#2563EB"), (mm(float(np.percentile(df.npv, 10)), 2), "VAN P10", "#EF4444"), (pc(summ["p_cost_gt_baseline"], 1), "P(coût > 88 M)", "#F59E0B"), (mm(summ["contingency_p80"], 2), "contingence P80 (M)", "#F59E0B"), (mm(summ["contingency_p90"], 2), "contingence P90 (M)", "#F59E0B"), (pc(summ["p_delay_gt3m"], 0), "P(retard > 3 mois)", "#F59E0B"), (f"{summ['n']:,}".replace(",", " "), "tirages (graine " + str(summ["seed"]) + ")", "#64748B")])
    return html.Div([kp, html.Div([graph(f1, theme, title="Distribution de la VAN (M MAD)", height=400), graph(f2, theme, title="Fonction de répartition du coût final (M MAD)", height=400)], className="grid2")])


def layout(R, scen, theme):
    return section("Simulation de Monte Carlo (copule gaussienne, graine fixe)", html.Div([html.Label("Tirages : "), dcc.Dropdown(id="mc-n", options=[1000, 2000, 5000, 10000], value=R["mc"]["n"], clearable=False, style={"width": "120px"}), html.Label("Version : "), dcc.RadioItems(id="mc-cond", options=[{"label": " conditionnée au mois 9", "value": 1}, {"label": " ex ante", "value": 0}], value=1, inline=True, inputStyle={"marginLeft": "12px"}), html.Button("Relancer la simulation", id="mc-run", className="btn")], className="bar"),
                   dcc.Loading(html.Div(id="mc-out")), note("la version conditionnée intègre les 9 mois de coûts déjà réalisés ; la version ex ante correspond au comité d'investissement initial.", "porter la contingence au niveau P80 et ne pas engager toute la dette avant 60 % de pré-commercialisation."))


def register(app):
    @app.callback(Output("mc-out", "children"), Input("mc-run", "n_clicks"), State("mc-n", "value"), State("mc-cond", "value"), State("theme", "data"))
    def _run(_, n, cond, theme):
        R = dsv.get_results()
        if n == R["mc"]["n"]: df, summ = (R["mc_df"], R["mc"]) if cond else (R["mc0_df"], R["mc0"])
        else:
            df, meta = mcm.run(int(n), conditioned=bool(cond)); summ = mcm.summarize(df, meta)
        return _figs(df, summ, theme or "light")
