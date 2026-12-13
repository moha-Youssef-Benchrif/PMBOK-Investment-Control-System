"""Composants d'interface réutilisables (cartes KPI, graphiques, tableaux, encadrés) – thème clair / sombre."""
import numpy as np, pandas as pd
import plotly.graph_objects as go
from dash import html, dcc, dash_table

PAL = ["#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#EC4899", "#64748B"]
STATUS_COLOR = {"CRITIQUE": "#EF4444", "ATTENTION": "#F59E0B", "OK": "#10B981"}


def fr(x, d=1, unit=""):
    if x is None or (isinstance(x, float) and np.isnan(x)): return "—"
    return f"{x:,.{d}f}".replace(",", "\u202f").replace(".", ",") + unit
def mm(x, d=1): return fr(x / 1e6, d, " M")
def pc(x, d=1): return fr(100 * x, d, " %")


def style_fig(fig, theme="light", title=None, height=420, ytitle=None, xtitle=None):
    dark = theme == "dark"
    fig.update_layout(template="plotly_dark" if dark else "plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=height,
                      margin=dict(l=50, r=20, t=50 if title else 20, b=45), font=dict(family="Segoe UI, Calibri, sans-serif", size=12), colorway=PAL,
                      title=dict(text=title, x=0.01, font=dict(size=15)) if title else None, legend=dict(orientation="h", y=-0.2))
    if ytitle: fig.update_yaxes(title_text=ytitle)
    if xtitle: fig.update_xaxes(title_text=xtitle)
    return fig


def graph(fig, theme="light", **kw):
    return html.Div(dcc.Graph(figure=style_fig(fig, theme, **kw), config=dict(displaylogo=False, toImageButtonOptions=dict(format="png", scale=2))), className="card")


def kpi(value, label, color="#2563EB", sub=None):
    return html.Div([html.Div(value, className="kpi-v"), html.Div(label, className="kpi-l"), html.Div(sub, className="kpi-s", style={"color": color}) if sub else None], className="kpi", style={"borderLeftColor": color})


def kpi_row(items): return html.Div([kpi(*i) for i in items], className="kpi-row")


def note(lecture, action=None):
    kids = [html.B("Lecture : ", className="lec"), lecture]
    if action: kids += [html.Br(), html.B("Recommandation : ", className="rec"), action]
    return html.Div(kids, className="note")


def section(title, *children, sub=None):
    return html.Div([html.H2(title), html.P(sub, className="sub") if sub else None, *children], className="page")


HEADERS_FR = {"id": "Réf.", "domain": "Domaine", "indicator": "Indicateur", "value": "Valeur", "valeur": "Valeur", "status": "Statut", "recommendation": "Action recommandée", "warn": "Seuil attention", "crit": "Seuil critique",
              "name": "Libellé", "category": "Catégorie", "p_inh": "P. inhérente (%)", "p_res": "P. résiduelle (%)", "score": "Score inhérent", "score_res": "Score résiduel",
              "emv_inh": "EMV inhérente (M MAD)", "emv_res": "EMV résiduelle (M MAD)", "strategy": "Stratégie", "owner": "Responsable"}


def table(df: pd.DataFrame, page_size=12, status_col=None, id=None, fmt=None, height=None):
    df = df.copy()
    cols = [{"name": HEADERS_FR.get(str(c), str(c)), "id": str(c)} for c in df.columns]   # libellé affiché ; l'identifiant reste le nom de colonne
    data = df.round(4).astype(object).where(df.notna(), None).to_dict("records")
    cond = [{"if": {"row_index": "odd"}, "backgroundColor": "rgba(148,163,184,.12)"}]   # zébrage en premier : la dernière règle qui correspond l'emporte
    if status_col:
        for k, c in STATUS_COLOR.items():
            cond.append({"if": {"filter_query": f'{{{status_col}}} = "{k}"', "column_id": status_col}, "backgroundColor": c, "color": "white", "fontWeight": "bold", "textAlign": "center"})
    return html.Div(dash_table.DataTable(data=data, columns=cols, page_size=page_size, sort_action="native", filter_action="native", style_table={"overflowX": "auto", "maxHeight": height} if height else {"overflowX": "auto"},
                                        style_header={"backgroundColor": "#0B1220", "color": "white", "fontWeight": "bold", "border": "0"}, style_cell={"padding": "6px 8px", "fontFamily": "Segoe UI, Calibri", "fontSize": "13px", "textAlign": "left", "backgroundColor": "transparent", "color": "inherit", "border": "0", "borderBottom": "1px solid #CBD5E1", "maxWidth": "420px", "whiteSpace": "normal", "height": "auto"},
                                        style_data_conditional=cond, **({"id": id} if id else {})), className="card")
