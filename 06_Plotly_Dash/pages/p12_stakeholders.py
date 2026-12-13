"""Module 12 – Parties prenantes."""
import plotly.graph_objects as go, plotly.express as px
from dash import html
from components.ui import *
ID, TITLE = "stakeholders", "12. Parties prenantes"


def layout(R, scen, theme):
    s = R["stake"]
    f = px.scatter(s, x="interest", y="power", text="id", color="quadrant", size="priority", size_max=30, hover_name="name", color_discrete_sequence=PAL); f.update_traces(textposition="top center"); f.update_xaxes(range=[0, 6], title="Intérêt"); f.update_yaxes(range=[0, 6], title="Pouvoir")
    f.add_vline(x=3, line_dash="dot"); f.add_hline(y=3, line_dash="dot")
    s2 = s.sort_values("gap"); f2 = go.Figure([go.Bar(y=s2.id + " " + s2.name.str[:26], x=s2.current, orientation="h", name="Actuel", marker_color="#94A3B8"), go.Bar(y=s2.id + " " + s2.name.str[:26], x=s2.desired - s2.current, base=s2.current, orientation="h", name="Écart", marker_color="#EF4444")]); f2.update_layout(barmode="overlay")
    return section("Gestion des parties prenantes", kpi_row([(str(len(s)), "parties prenantes", "#2563EB"), (fr(s.gap.mean(), 2), "écart moyen d'engagement", "#F59E0B"), (str(int((s.gap >= 2).sum())), "écarts ≥ 2 niveaux", "#EF4444")]),
                   html.Div([graph(f, theme, title="Matrice pouvoir / intérêt (taille = priorité)", height=460), graph(f2, theme, title="Engagement actuel et écart (niveaux 1–5)", height=460)], className="grid2"),
                   table(s[["id", "name", "power", "interest", "current", "desired", "gap", "quadrant", "strategy"]], page_size=8),
                   note("riverains et futurs locataires présentent un écart d'engagement de 2 niveaux.", "plan d'engagement dédié (réunions publiques, charte chantier propre) avant les terrassements."))
