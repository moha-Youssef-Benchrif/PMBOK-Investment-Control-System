"""Module 3 – Intégration : changements, décisions, bénéfices."""
import pandas as pd, plotly.graph_objects as go
from dash import html
from components.ui import *
from models import dataset as ds
from models.config import CONTINGENCY
ID, TITLE = "integration", "3. Intégration"


def layout(R, scen, theme):
    chg = pd.DataFrame(ds.CHANGES, columns=["id", "semaine", "objet", "cout_MAD", "delai_sem", "statut", "decideur"]); ap = chg[chg.statut == "Approuvé"]
    f = go.Figure(go.Bar(y=chg.id + " – " + chg.objet.str[:40], x=chg.cout_MAD, orientation="h", marker_color=["#10B981" if s == "Approuvé" else "#F59E0B" for s in chg.statut])); f.update_yaxes(autorange="reversed")
    cum = ap.sort_values("semaine"); f2 = go.Figure(go.Scatter(x=cum.semaine, y=cum.cout_MAD.cumsum() / CONTINGENCY * 100, mode="lines+markers", line_shape="hv", line=dict(color="#F59E0B", width=3))); f2.add_hline(y=60, line_dash="dash", line_color="#EF4444", annotation_text="seuil d'alerte 60 %")
    return section("Intégration du projet", kpi_row([(str(len(chg)), "demandes de changement", "#2563EB"), (str(len(ap)), "approuvées", "#10B981"), (mm(ap.cout_MAD.sum(), 2) + " MAD", "impact coût approuvé", "#F59E0B"), (pc(ap.cout_MAD.sum() / CONTINGENCY, 0), "contingence absorbée", "#F59E0B")]),
                   html.Div([graph(f, theme, title="Impact coût des changements (MAD)", height=380), graph(f2, theme, title="Contingence absorbée par les changements (cumul, %)", height=380)], className="grid2"),
                   html.H3("Journal des changements"), table(chg), html.H3("Journal des décisions"), table(pd.DataFrame(ds.DECISIONS, columns=["id", "semaine", "decision", "decideur"])),
                   html.H3("Plan de gestion des bénéfices"), table(pd.DataFrame(ds.BENEFITS, columns=["benefice", "cible", "unite", "valeur_actuelle", "horizon"])),
                   note(f"{fr(100 * ap.cout_MAD.sum() / CONTINGENCY, 0)} % de la contingence est déjà absorbée par des changements approuvés.", "instaurer un seuil d'escalade : tout changement > 250 kMAD passe en CCB."))
