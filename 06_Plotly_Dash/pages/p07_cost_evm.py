"""Module 7 – Coûts et valeur acquise (EVM)."""
import plotly.graph_objects as go
from dash import html
from components.ui import *
ID, TITLE = "evm", "7. Coûts – EVM"


def layout(R, scen, theme):
    ev, cv = R["evm"], R["curves"]; m = cv.month <= 9
    f1 = go.Figure([go.Scatter(x=cv.month, y=cv.pv / 1e6, name="PV", line=dict(width=3)), go.Scatter(x=cv.month[m], y=cv.ev[m] / 1e6, name="EV", line=dict(width=3)), go.Scatter(x=cv.month[m], y=cv.ac[m] / 1e6, name="AC", line=dict(width=3))])
    f2 = go.Figure([go.Scatter(x=cv.month[m], y=cv.cpi[m], name="CPI", mode="lines+markers"), go.Scatter(x=cv.month[m], y=cv.spi[m], name="SPI", mode="lines+markers")]); f2.add_hline(y=1, line_dash="dash"); f2.add_hline(y=.9, line_dash="dot", line_color="#EF4444", annotation_text="seuil critique 0,90")
    meth = {"BAC / CPI": ev["EAC_typical"], "AC + BAC − EV": ev["EAC_atypical"], "AC + (BAC−EV)/(CPI·SPI)": ev["EAC_cpi_spi"], "Ascendante (retenue)": ev["EAC_bottom_up"]}
    f3 = go.Figure(go.Bar(x=list(meth), y=[v / 1e6 for v in meth.values()], marker_color=["#06B6D4"] * 3 + ["#2563EB"], text=[fr(v / 1e6, 1) for v in meth.values()], textposition="outside")); f3.add_hline(y=80, annotation_text="BAC 80 M"); f3.add_hline(y=88, line_dash="dash", annotation_text="baseline 88 M"); f3.update_yaxes(range=[0, 100])
    return section("Gestion des coûts et valeur acquise", kpi_row([(mm(ev["PV"]), "PV (M MAD)", "#2563EB"), (mm(ev["EV"]), "EV", "#10B981"), (mm(ev["AC"]), "AC", "#EF4444"), (fr(ev["CPI"], 3), "CPI", "#F59E0B"), (fr(ev["SPI"], 3), "SPI", "#F59E0B"), (mm(ev["EAC_selected"]), "EAC retenu", "#2563EB"), (fr(ev["TCPI_BAC"], 2), "TCPI / BAC", "#2563EB"), (mm(ev["contingency_left"]), "contingence restante", "#F59E0B")]),
                   html.Div([graph(f1, theme, title="PV, EV, AC cumulés (M MAD)", xtitle="mois", height=380), graph(f2, theme, title="CPI et SPI mensuels", xtitle="mois", height=380)], className="grid2"), graph(f3, theme, title="Estimations à l'achèvement (M MAD)", height=380),
                   note(f"à M9, CPI = {fr(ev['CPI'], 3)} et SPI = {fr(ev['SPI'], 3)} ; l'EAC retenu ({mm(ev['EAC_selected'])} M) dépasse le BAC de {mm(-ev['VAC_selected'])} M mais reste sous la baseline de 88 M.", "déclencher le plan correctif si l'EAC dépasse 88 M MAD ou si le CPI passe sous 0,90."))
