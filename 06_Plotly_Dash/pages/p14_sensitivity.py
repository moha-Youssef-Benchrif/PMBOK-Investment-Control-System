"""Module 14 – Sensibilité, stress tests et simulateur de VAN."""
import numpy as np, plotly.graph_objects as go
from dash import html, dcc, Input, Output, State
from components.ui import *
from models import analysis as an
from services import data_service as dsv
ID, TITLE = "sensitivity", "14. Sensibilité & stress"


def layout(R, scen, theme):
    tn = R["tornado"].sort_values("swing"); base = tn.base.iloc[0]
    f = go.Figure([go.Bar(y=tn.variable, x=(tn.npv_low - base) / 1e6, orientation="h", name="défavorable", marker_color="#EF4444"), go.Bar(y=tn.variable, x=(tn.npv_high - base) / 1e6, orientation="h", name="favorable", marker_color="#10B981")]); f.update_layout(barmode="overlay")
    g = R["grid_pv"]; f2 = go.Figure(go.Heatmap(z=g.values / 1e6, x=[f"{c - 1:+.0%}" for c in g.columns], y=[f"{r:.0%}" for r in g.index], colorscale="RdYlGn", zmid=0, text=np.round(g.values / 1e6, 1), texttemplate="%{text}")); f2.update_xaxes(title="volume / occupation"); f2.update_yaxes(title="prix de vente")
    st = R["stress"]; f3 = go.Figure(go.Bar(y=st.stress.str[:50], x=st.npv / 1e6, orientation="h", marker_color="#F59E0B", text=[fr(v / 1e6, 1) for v in st.npv], textposition="outside")); f3.update_yaxes(autorange="reversed")
    rv = R["reverse"]; sl = lambda i, lo, hi, v, st_: html.Div([html.Label(i[1]), dcc.Slider(id=f"sn-{i[0]}", min=lo, max=hi, step=st_, value=v, tooltip={"placement": "bottom"}, marks=None)], style={"minWidth": "220px", "flex": 1})
    return section("Sensibilité, stress tests et analyse inverse", html.Div([html.B("Simulateur de VAN (scénario central, forme fermée) "), sl(("pm", "Prix ×"), .8, 1.2, 1, .01), sl(("vm", "Volume ×"), .7, 1.2, 1, .01), sl(("om", "Opex ×"), .8, 1.3, 1, .01), sl(("cx", "CAPEX ×"), .8, 1.3, 1, .01), sl(("dw", "ΔWACC (pt)"), -2, 3, 0, .25)], className="bar"), html.Div(id="sn-out"),
                   graph(f, theme, title="Tornado : écart de VAN vs base (M MAD)", height=420), html.Div([graph(f2, theme, title="VAN (M MAD) : prix × occupation", height=420), graph(f3, theme, title="Stress tests – VAN (M MAD)", height=420)], className="grid2"),
                   html.H3("Seuils de VAN = 0 (analyse inverse)"), table(__import__("pandas").DataFrame([dict(seuil="Prix de location", valeur=f"−{(1 - rv['price_mult_for_NPV0']) * 100:.1f} %"), dict(seuil="Volume / occupation", valeur=f"−{(1 - rv['volume_mult_for_NPV0']) * 100:.1f} %"), dict(seuil="Dépassement de CAPEX", valeur=f"+{rv['capex_overrun_pct_for_NPV0'] * 100:.1f} %"), dict(seuil="Coûts d'exploitation", valeur=f"+{(rv['opex_mult_for_NPV0'] - 1) * 100:.1f} %"), dict(seuil="WACC (= TRI)", valeur=pc(rv["wacc_for_NPV0"])), dict(seuil="Retard de mise en service", valeur=f"{rv['delay_months_for_NPV0']:.0f} mois")])),
                   note("une baisse de 5 % du prix suffit à annuler la VAN ; le projet supporte en revanche un dépassement de CAPEX de 15,9 %.", "contractualiser les loyers (indexation, durée ferme) avant l'engagement des gros lots."))


def register(app):
    @app.callback(Output("sn-out", "children"), [Input(f"sn-{k}", "value") for k in ("pm", "vm", "om", "cx", "dw")])
    def _n(pm, vm, om, cx, dw):
        c = an.central_params(); v = an.NPV(pm=c["pm"] * pm, vm=c["vm"] * vm, om=c["om"] * om, capex=c["capex"] * cx, wacc=c["wacc"] + dw / 100); b = an.NPV()
        return kpi_row([(mm(v, 2) + " MAD", "VAN simulée", "#10B981" if v > 0 else "#EF4444"), (mm(v - b, 2) + " MAD", "écart vs base (" + mm(b, 2) + ")", "#F59E0B")])
