"""Module 6 – Ressources : charge, capacité, RACI."""
import numpy as np, pandas as pd, plotly.graph_objects as go
from dash import html, dcc, Input, Output, State
from components.ui import *
from models import dataset as ds
from services import data_service as dsv
ID, TITLE = "resources", "6. Ressources"


def layout(R, scen, theme):
    cap = R["capacity"]; load = R["load"]
    names = {r[0]: r[1] for r in ds.RESOURCES}
    peak = {k: float(np.max(v)) / cap[k] for k, v in load.items()}
    over = [k for k, v in peak.items() if v > 1]
    return section("Gestion des ressources", kpi_row([(str(len(cap)), "profils de ressources", "#2563EB"), (str(len(over)), "ressources en surcharge", "#EF4444" if over else "#10B981"), (f"{R['leveling']['makespan']} sem.", "durée après nivellement", "#F59E0B"), (R["leveling"]["status"], "statut du solveur CP-SAT", "#10B981")]),
                   html.Div([html.Label("Ressource : "), dcc.Dropdown(id="res-sel", options=[{"label": f"{k} – {names[k]}", "value": k} for k in cap], value=max(peak, key=peak.get), clearable=False, style={"width": "340px"})], className="bar"), html.Div(id="res-chart"),
                   html.H3("Pic de charge / capacité"), table(pd.DataFrame(dict(id=list(peak), ressource=[names[k] for k in peak], capacite=[cap[k] for k in peak], pic=[float(np.max(load[k])) for k in peak], taux=[round(peak[k], 2) for k in peak]))),
                   note(f"{len(over)} ressource(s) dépassent leur capacité ({', '.join(over) or 'aucune'}) : le nivellement sous contraintes allonge le projet à {R['leveling']['makespan']} semaines.", "déléguer l'approbation des lots techniques à la MOE pour décharger le chef de projet."))


def register(app):
    @app.callback(Output("res-chart", "children"), Input("res-sel", "value"), State("theme", "data"))
    def _c(rid, theme):
        R = dsv.get_results(); v = np.asarray(R["load"][rid], float); cap = R["capacity"][rid]
        f = go.Figure(go.Bar(x=np.arange(len(v)), y=v, marker_color=["#EF4444" if y > cap else "#2563EB" for y in v], name="charge")); f.add_hline(y=cap, line_dash="dash", annotation_text=f"capacité = {cap}")
        return graph(f, theme or "light", title="Charge hebdomadaire (unités)", xtitle="semaine", height=360)
