"""Investment Project Control System – PMBOK Intelligence (Plotly Dash).
Lancement :  python app.py   puis http://127.0.0.1:8050  (variables : PMIS_PORT, PMIS_DEBUG, PMIS_RESULTS_CACHE)."""
import os, sys, base64, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dash
from dash import html, dcc, Input, Output, State, no_update
from components.ui import table, kpi_row, fr
from services import data_service as dsv, export_service as exs, excel_import as xim
import pandas as pd

PAGE_MODULES = ["p01_dashboard", "p02_audit", "p03_integration", "p04_scope", "p05_schedule", "p06_resources", "p07_cost_evm", "p08_quality", "p09_comm", "p10_risks", "p11_procurement", "p12_stakeholders", "p13_finance", "p14_sensitivity", "p15_montecarlo", "p16_alerts"]
PAGES = {m.ID: m for m in (importlib.import_module(f"pages.{n}") for n in PAGE_MODULES)}


def create_app() -> dash.Dash:
    app = dash.Dash(__name__, suppress_callback_exceptions=True, title="Investment Project Control System – PMBOK Intelligence")
    nav = html.Div([html.H1("PMBOK Intelligence"), html.Div("Investment Project Control System", className="tag"), html.Div(id="nav")], className="side")
    bar = html.Div([html.Label("Scénario"), dcc.Dropdown(id="scen", options=dsv.SCENARIOS, value="Central", clearable=False, style={"width": "170px"}),
                    html.Label("Thème"), dcc.RadioItems(id="theme-radio", options=[{"label": " Clair", "value": "light"}, {"label": " Sombre", "value": "dark"}], value="light", inline=True, inputStyle={"marginLeft": "10px"}),
                    html.Button("Exporter Excel", id="btn-xlsx", className="btn"), html.Button("Exporter CSV (zip)", id="btn-csv", className="btn"),
                    dcc.Upload(id="upload", children=html.Div(["Importer un classeur PMIS (.xlsx)"], className="btn"), accept=".xlsx"), dcc.Download(id="dl")], className="bar")
    app.layout = html.Div([dcc.Location(id="url"), dcc.Store(id="theme", data="light", storage_type="local"), nav,
                           html.Div([bar, html.Div(id="import-out"), dcc.Loading(html.Div(id="content"), type="circle"),
                                     html.Div("Données fictives à visée pédagogique – PMBOK® est une marque du Project Management Institute. Mêmes règles de calcul que le classeur Excel PMIS.", className="footer")], className="main")], id="root", className="app")

    @app.callback(Output("theme", "data"), Output("root", "className"), Input("theme-radio", "value"))
    def _theme(t): return t, "app dark" if t == "dark" else "app"

    @app.callback(Output("nav", "children"), Input("url", "pathname"))
    def _nav(path):
        cur = (path or "/").strip("/") or "dashboard"
        return [dcc.Link(m.TITLE, href=f"/{k}", className="active" if k == cur else "", style={"display": "block"}) for k, m in PAGES.items()]

    @app.callback(Output("content", "children"), Input("url", "pathname"), Input("scen", "value"), Input("theme", "data"))
    def _page(path, scen, theme):
        key = (path or "/").strip("/") or "dashboard"
        if key not in PAGES: return html.Div([html.H2("Page introuvable"), html.P(f"Module « {key} » inconnu.")])
        return PAGES[key].layout(dsv.get_results(), scen or "Central", theme or "light")

    @app.callback(Output("dl", "data"), Input("btn-xlsx", "n_clicks"), Input("btn-csv", "n_clicks"), State("scen", "value"), prevent_initial_call=True)
    def _export(_x, _c, scen):
        R = dsv.get_results(); trig = dash.ctx.triggered_id
        if trig == "btn-xlsx": return dcc.send_bytes(exs.to_excel_bytes(R, scen), f"PMIS_export_{scen}.xlsx")
        return dcc.send_bytes(exs.to_csv_zip(R, scen), f"PMIS_export_{scen}_csv.zip")

    @app.callback(Output("import-out", "children"), Input("upload", "contents"), State("upload", "filename"), prevent_initial_call=True)
    def _import(contents, name):
        try:
            names = xim.read_pmis(base64.b64decode(contents.split(",", 1)[1]))
            rows, scen = xim.reconcile(names, dsv.get_results())
        except Exception as e:  # fichier illisible ou non conforme
            return html.Div(f"Import impossible : {e}", className="note", style={"borderColor": "#EF4444"})
        ok = sum(r["statut"] == "OK" for r in rows)
        df = pd.DataFrame(rows).assign(ecart_rel=lambda d: d.ecart_rel.map(lambda v: None if v is None else f"{v:.1e}"))
        return html.Div([html.H3(f"Réconciliation : {name} (scénario du classeur : {scen}) – {ok}/{len(rows)} indicateurs concordants"), table(df, page_size=20, status_col=None)], className="card")

    for m in PAGES.values():
        if hasattr(m, "register"): m.register(app)
    return app


app = create_app(); server = app.server

if __name__ == "__main__":
    app.run(host=os.environ.get("PMIS_HOST", "127.0.0.1"), port=int(os.environ.get("PMIS_PORT", "8050")), debug=os.environ.get("PMIS_DEBUG", "0") == "1")
