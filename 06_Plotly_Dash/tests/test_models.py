"""Tests du noyau de calcul (source unique des livrables)."""
import numpy as np, pytest
from models import config as cfg, montecarlo as mcm, rules as RL, analysis as an, dataset as ds


def test_cpm_and_critical_path(R):
    assert R["T"] == 78 and len(R["critical"]) == 15
    assert (R["base_cpm"].TF >= 0).all()
    assert set(R["base_cpm"].id[R["base_cpm"].critical == 1]) == set(R["critical"])


def test_pert_probability_is_a_probability(R):
    p = R["pert"]; assert 0 < p["p_on_time"] < 0.2 and p["mu"] > R["T"] and p["sd"] > 0


def test_evm_identities(R):
    e = R["evm"]
    assert e["CV"] == pytest.approx(e["EV"] - e["AC"]) and e["SV"] == pytest.approx(e["EV"] - e["PV"])
    assert e["CPI"] == pytest.approx(e["EV"] / e["AC"]) and e["SPI"] == pytest.approx(e["EV"] / e["PV"])
    assert e["EAC_typical"] == pytest.approx(e["BAC"] / e["CPI"])
    assert e["EAC_atypical"] == pytest.approx(e["AC"] + e["BAC"] - e["EV"])
    assert e["EAC_cpi_spi"] == pytest.approx(e["AC"] + (e["BAC"] - e["EV"]) / (e["CPI"] * e["SPI"]))
    assert e["VAC_bottom_up"] == pytest.approx(e["BAC"] - e["EAC_bottom_up"])
    assert e["BAC"] == cfg.PMB


def test_budget_levels():
    assert cfg.COST_BASELINE == cfg.PMB + cfg.CONTINGENCY and cfg.FUNDING == cfg.COST_BASELINE + cfg.MGMT_RESERVE
    assert sum(cfg.CBS_SHARE.values()) == pytest.approx(1.0)


def test_activity_budgets_sum_to_bac(R):
    assert R["acts"].budget.sum() == pytest.approx(cfg.PMB, abs=1)


def test_wacc(R):
    w = R["wacc"]; assert w["wacc"] == pytest.approx(0.1016725, abs=1e-7)
    assert w["wacc"] == pytest.approx(0.45 * w["ke"] + 0.55 * w["kd_after_tax"], abs=1e-9)


def test_scenarios_are_ordered_and_consistent(R):
    i = R["ind"]; assert i["Pessimiste"]["npv"] < i["Central"]["npv"] < i["Optimiste"]["npv"]
    assert i["Central"]["npv"] == pytest.approx(8_962_606, abs=1_000)
    for s in i.values():
        assert abs(s["npv"] - s["npv_closed_check"]) < 1.0           # forme fermée = tableau détaillé
        assert s["irr"] > s["wacc"] if s["npv"] > 0 else s["irr"] < s["wacc"]


def test_closed_form_matches_central(R):
    assert an.NPV() == pytest.approx(R["ind"]["Central"]["npv"], abs=1.0)


def test_montecarlo_is_reproducible():
    a, ma = mcm.run(400); b, mb = mcm.run(400)
    assert np.allclose(a.npv, b.npv) and ma["seed"] == mb["seed"] == cfg.PROJECT["seed"]


def test_montecarlo_stats(R):
    m = R["mc"]; assert m["n"] == 10000 and 0.3 < m["p_npv_neg"] < 0.7
    assert R["mc_df"].final_cost.quantile(.8) - cfg.PMB == pytest.approx(m["contingency_p80"], rel=1e-6)
    assert R["mc0"]["contingency_p80"] > R["mc"]["contingency_p80"]       # l'ex ante est plus incertain


def test_risks(R):
    rk = R["risks"]; assert len(rk) == 25 and (rk.emv_res <= rk.emv_inh + 1e-9).all()
    assert (rk.emv_inh - rk.p_inh * rk.c_mean).abs().max() < 1e-6 * rk.emv_inh.max() + 1


def test_supplier_weights_sum_to_one():
    assert sum(ds.SUPPLIER_WEIGHTS) == pytest.approx(1.0)


def test_supplier_ranking(R):
    s = R["suppliers"]; assert sorted(s.Rang) == list(range(1, 9)) and s.Score.idxmax().startswith("EuroSteel")


def test_rules_contract(R):
    assert len(RL.RULES) == 18
    al = RL.evaluate(R); assert set(al.status) <= {"CRITIQUE", "ATTENTION", "OK"} and len(al) == 18
    assert (al.status == "CRITIQUE").sum() == 4 and al.value.notna().all()


def test_rules_thresholds_monotone():
    for r in RL.RULES:
        warn, crit, mode = r[4], r[5], r[3]
        assert (crit <= warn) if mode == "lower" else (crit >= warn)


def test_audit_detects_wrong_npvs(R):
    assert (R["audit_sens"].status == "Erroné").sum() == 3 and len(R["anomalies"]) == 13
    assert R["audit_case"]["npv"] == pytest.approx(289485.94, abs=0.01)
