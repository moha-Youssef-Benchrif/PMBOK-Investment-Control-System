"""Module 13 – Finance : scénarios, flux, DSCR, coût du capital."""
import numpy as np, pandas as pd, plotly.graph_objects as go
from dash import html
from components.ui import *
ID, TITLE = "finance", "13. Finance"


def layout(R, scen, theme):
    i = R["ind"][scen]; cf = R["cf"][scen]; w = R["wacc"]; sc = list(R["ind"])
    op = cf[cf.kind != "capex"]
    f1 = go.Figure([go.Bar(x=[f"A{k + 1}" for k in range(len(op))], y=op.fcf / 1e6, name="FCF annuel"), go.Scatter(x=[f"A{k + 1}" for k in range(len(op))], y=(cf.cum.iloc[len(cf) - len(op):] / 1e6).values, name="Cumul", line=dict(color="#F59E0B", width=3))])
    f2 = go.Figure(); [f2.add_scatter(x=[f"A{k + 1}" for k in range(len(R["fin"][s]["dscr"]))], y=R["fin"][s]["dscr"], name=s, mode="lines+markers") for s in sc]; f2.add_hline(y=1.2, line_dash="dash", line_color="#EF4444", annotation_text="covenant 1,20")
    f3 = go.Figure(go.Bar(x=sc, y=[R["ind"][s]["npv"] / 1e6 for s in sc], marker_color=["#EF4444", "#2563EB", "#10B981"], text=[fr(R["ind"][s]["npv"] / 1e6, 1) for s in sc], textposition="outside"))
    tab = pd.DataFrame({s: {"CAPEX (M)": R["ind"][s]["capex"] / 1e6, "WACC": R["ind"][s]["wacc"], "VAN (M)": R["ind"][s]["npv"] / 1e6, "TRI": R["ind"][s]["irr"], "IP": R["ind"][s]["pi"], "Récup. (ans)": R["ind"][s]["payback"], "DSCR min": R["ind"][s]["dscr_min"], "TRI actionnaires": R["ind"][s]["irr_equity"]} for s in sc}).round(4).reset_index(names="indicateur")
    return section(f"Finance d'investissement – scénario {scen}", kpi_row([(mm(i["npv"], 2), "VAN (M MAD)", "#10B981" if i["npv"] > 0 else "#EF4444"), (pc(i["irr"]), "TRI", "#2563EB"), (pc(i["wacc"], 2), "WACC appliqué", "#2563EB"), (fr(i["pi"], 2), "indice de profitabilité", "#2563EB"), (fr(i["payback"], 1) + " ans", "récupération simple", "#F59E0B"), (fr(i["dscr_min"], 2), "DSCR minimal", "#10B981" if i["dscr_min"] >= 1.2 else "#EF4444"), (pc(i["irr_equity"]), "TRI actionnaires", "#2563EB"), (mm(i["debt0"]), "dette à la mise en service", "#64748B")]),
                   html.Div([graph(f1, theme, title="Flux d'exploitation et cumul (M MAD)", height=380), graph(f3, theme, title="VAN par scénario (M MAD)", height=380)], className="grid2"), graph(f2, theme, title="DSCR annuel par scénario", height=360),
                   html.H3("Comparaison des scénarios"), table(tab), html.P(f"Coût du capital : ke = {pc(w['ke'])}, kd après IS = {pc(w['kd_after_tax'])}, β levier = {fr(w['beta_l'], 2)}, WACC de base = {pc(w['wacc'], 2)}."),
                   note(f"au scénario pessimiste le DSCR tombe à {fr(R['ind']['Pessimiste']['dscr_min'], 2)} : le risque est financier avant d'être économique.", "négocier un différé plus long et un soutien des actionnaires."))
