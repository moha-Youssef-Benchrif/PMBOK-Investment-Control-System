"""Tests de l'application : disposition de chaque module, callbacks via le client HTTP de Flask."""
import json, pytest
import app as A
from services import data_service as dsv


def test_sixteen_modules(dash_app):
    assert len(A.PAGES) == 16 and all(hasattr(m, "layout") for m in A.PAGES.values())
    # régression du composant tableau : la couleur de statut doit venir APRÈS le zébrage (la dernière règle qui correspond l'emporte)
    import pandas as pd
    from components.ui import table
    t = table(pd.DataFrame({"id": ["a", "b"], "status": ["CRITIQUE", "OK"]}), status_col="status").children
    rules = t.style_data_conditional
    zebra = [i for i, c in enumerate(rules) if c["if"].get("row_index") == "odd"]
    status = [i for i, c in enumerate(rules) if "filter_query" in c["if"]]
    assert zebra and status and max(zebra) < min(status)
    assert [c["id"] for c in t.columns] == ["id", "status"] and [c["name"] for c in t.columns] == ["Réf.", "Statut"]


@pytest.mark.parametrize("scen", dsv.SCENARIOS)
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_every_page_renders(R, scen, theme):
    for k, m in A.PAGES.items():
        assert m.layout(R, scen, theme) is not None, k


def _s(x):
    return json.dumps(x, ensure_ascii=False)


def _call(client, out, inputs, state=()):
    oid, prop = out.split(".")
    body = dict(output=out, outputs=dict(id=oid, property=prop), inputs=[dict(id=i, property=p, value=v) for i, p, v in inputs], state=[dict(id=i, property=p, value=v) for i, p, v in state],
                changedPropIds=[f"{inputs[0][0]}.{inputs[0][1]}"])
    r = client.post("/_dash-update-component", data=_s(body), content_type="application/json")
    assert r.status_code == 200, r.get_data(as_text=True)[:300]
    return r.get_json()


@pytest.fixture(scope="module")
def client(dash_app):
    dash_app.server.config["TESTING"] = True
    return dash_app.server.test_client()


def test_theme_callback(client):
    j = _call(client, "..theme.data...root.className..", [("theme-radio", "value", "dark")]) if False else None
    # callback à deux sorties : appelée directement par sa clé multi-sortie
    body = dict(output="..theme.data...root.className..", outputs=[dict(id="theme", property="data"), dict(id="root", property="className")], inputs=[dict(id="theme-radio", property="value", value="dark")], changedPropIds=["theme-radio.value"])
    r = client.post("/_dash-update-component", data=_s(body), content_type="application/json"); assert r.status_code == 200
    assert r.get_json()["response"]["root"]["className"] == "app dark"


def test_page_router_callback(client):
    j = _call(client, "content.children", [("url", "pathname", "/finance"), ("scen", "value", "Pessimiste"), ("theme", "data", "light")])
    assert "Finance d'investissement" in _s(j) and "Pessimiste" in _s(j)


def test_unknown_page(client):
    j = _call(client, "content.children", [("url", "pathname", "/nope"), ("scen", "value", "Central"), ("theme", "data", "light")]); assert "Page introuvable" in _s(j)


def test_audit_filter(client):
    j = _call(client, "audit-table.children", [("audit-sev", "value", "Critique")]); s = _s(j)
    assert s.count("A01") >= 1 and "A13" not in s


def test_schedule_probability(client):
    j = _call(client, "sch-prob.children", [("sch-D", "value", 90)], [("theme", "data", "light")]); assert "90 semaines" in _s(j)


def test_procurement_reweighting(client):
    ws = [(f"w-{i}", "value", v) for i, v in enumerate([100, 0, 0, 0, 0, 0, 0])]
    j = _call(client, "proc-out.children", ws, [("theme", "data", "light")]); s = _s(j)
    assert "Rif Acier" in s or "Oriental" in s        # 100 % prix : l'offre la moins chère gagne


def test_sensitivity_simulator(client, R):
    ins = [("sn-pm", "value", 1), ("sn-vm", "value", 1), ("sn-om", "value", 1), ("sn-cx", "value", 1), ("sn-dw", "value", 0)]
    s = _s(_call(client, "sn-out.children", ins)); assert "8,96 M MAD" in s
    ins[0] = ("sn-pm", "value", 0.9); assert "-" in _s(_call(client, "sn-out.children", ins))


def test_risk_view(client):
    s = _s(_call(client, "rk-out.children", [("rk-view", "value", "res"), ("rk-cat", "value", "Toutes")], [("theme", "data", "light")])); assert "Registre filtré" in s


def test_alerts_filter(client):
    s = _s(_call(client, "al-out.children", [("al-st", "value", "CRITIQUE"), ("al-dm", "value", "Tous")])); assert "AL06" in s and "AL03" not in s


def test_montecarlo_rerun(client):
    s = _s(_call(client, "mc-out.children", [("mc-run", "n_clicks", 1)], [("mc-n", "value", 1000), ("mc-cond", "value", 1), ("theme", "data", "light")])); assert "1 000" in s


def test_export_download(client):
    body = dict(output="dl.data", outputs=dict(id="dl", property="data"), inputs=[dict(id="btn-xlsx", property="n_clicks", value=1), dict(id="btn-csv", property="n_clicks", value=None)], state=[dict(id="scen", property="value", value="Central")], changedPropIds=["btn-xlsx.n_clicks"])
    r = client.post("/_dash-update-component", data=_s(body), content_type="application/json"); assert r.status_code == 200 and "PMIS_export_Central.xlsx" in r.get_data(as_text=True)
