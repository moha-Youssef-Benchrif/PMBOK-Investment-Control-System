"""Module 5 – Échéancier : CPM, PERT, probabilité de respect d'une date, optimisation."""
import numpy as np, pandas as pd, plotly.graph_objects as go
from scipy.stats import norm
from dash import html, dcc, Input, Output, State
from components.ui import *
from services import data_service as dsv
ID, TITLE = "schedule", "5. Échéancier"


def _gantt(R, theme):
    a = R["base_cpm"].iloc[::-1]; act = R["acts"].set_index("id")
    f = go.Figure()
    f.add_bar(y=a.id, x=a.dur, base=a.ES, orientation="h", name="Baseline", marker_color=["#EF4444" if c else "#94A3B8" for c in a.critical], opacity=.55, hovertext=a.name)
    ac = act.loc[a.id]; f.add_bar(y=a.id, x=ac.EF_act - ac.ES_act, base=ac.ES_act, orientation="h", name="Prévisionnel", marker_color="#2563EB", width=.3, hovertext=a.name)
    f.add_vline(x=39, line_dash="dash", annotation_text="date d'état (S39)"); f.update_layout(barmode="overlay"); return f


def layout(R, scen, theme):
    p = R["pert"]; cr = R["crash"]; cw = {k: v for k, v in cr["crash_weeks"].items() if v > 0}
    bc = R["base_cpm"][["id", "name", "dur", "ES", "EF", "LS", "LF", "TF", "FF", "critical"]]
    return section("Gestion de l'échéancier", kpi_row([(f"{int(R['T'])} sem.", "durée baseline (CPM)", "#2563EB"), (str(len(R["critical"])), "activités critiques", "#EF4444"), (f"{fr(p['mu'], 1)} (σ {fr(p['sd'], 1)})", "durée espérée PERT", "#F59E0B"), (pc(p["p_on_time"]), "P(fin ≤ 78 sem.)", "#EF4444"), (f"{R['state']['T_forecast']:.0f} sem.", "fin prévisionnelle", "#F59E0B"), (f"{R['leveling']['makespan']} sem.", "durée après nivellement (CP-SAT)", "#06B6D4")]),
                   graph(_gantt(R, theme), theme, title="Gantt : baseline (rouge = critique) et prévisionnel (bleu)", height=760),
                   html.Div([html.Label("Échéance D (semaines) : "), dcc.Slider(id="sch-D", min=70, max=95, step=1, value=78, marks={i: str(i) for i in range(70, 96, 5)}, tooltip={"placement": "bottom"})], className="bar"),
                   html.Div(id="sch-prob"), html.H3("Table CPM"), table(bc, page_size=10),
                   note(f"le CPM ({int(R['T'])} sem.) ignore l'incertitude : le crashing LP gagne 4 semaines en accélérant {', '.join(cw)} pour {fr(cr['cost'], 0)} MAD.", "annoncer la date P80 et protéger le chemin critique par un tampon de 4 à 6 semaines."))


def register(app):
    @app.callback(Output("sch-prob", "children"), Input("sch-D", "value"), State("theme", "data"))
    def _p(D, theme):
        R = dsv.get_results(); p = R["pert"]; pr = float(norm.cdf((D - p["mu"]) / p["sd"]))
        x = np.linspace(p["mu"] - 4 * p["sd"], p["mu"] + 4 * p["sd"], 200); f = go.Figure(go.Scatter(x=x, y=norm.pdf(x, p["mu"], p["sd"]), fill="tozeroy", line=dict(color="#2563EB")))
        f.add_vline(x=D, line_color="#EF4444", annotation_text=f"D = {D}"); f.add_vline(x=p["mu"], line_dash="dot", annotation_text="μ")
        return html.Div([kpi_row([(pc(pr), f"P(T ≤ {D} semaines)", "#10B981" if pr >= .8 else "#EF4444"), (fr(p["mu"] + .8416 * p["sd"], 1) + " sem.", "date P80", "#F59E0B")]), graph(f, theme or "light", title="Loi normale de la durée du chemin critique", height=300)])
