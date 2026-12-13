"""Assemble TOUS les résultats (source unique pour Excel, PowerPoint, Word, Dash, tests)."""
import numpy as np, pandas as pd
from .config import *
from . import dataset as ds, schedule as sch, evm, finance as fin, montecarlo as mc, analysis as an, audit

def compute_all(n_sims=PROJECT["n_sims"]):
    R = {}
    st = evm.build_state(); R["state"] = st; R["acts"] = st["acts"]
    R["curves"] = evm.curves(st); R["evm"] = evm.indicators(st["acts"]); R["alerts"] = evm.alerts(R["evm"])
    a = sch.pert(ds.activities()); R["base_cpm"], R["T"] = sch.cpm(a, "M"); R["te_cpm"], R["T_te"] = sch.cpm(a, "te")
    R["critical"] = sch.critical_path(R["base_cpm"])
    cr = R["te_cpm"]; mu, sd, f = sch.pert_deadline_probability(cr)
    R["pert"] = dict(mu=mu, sd=sd, p_on_time=float(f(R["T"])), p_plus4=float(f(R["T"] + 4)), crit_te=sch.critical_path(cr))
    usage = sch.resource_usage(a); R["usage"] = usage
    R["load"] = sch.weekly_load(R["base_cpm"], usage); cap = {r[0]: r[3] for r in ds.RESOURCES}; R["capacity"] = cap
    R["leveling"] = sch.level_rcpsp(R["base_cpm"], usage, cap)
    R["crash"] = sch.crashing_lp(R["base_cpm"].merge(R["acts"][["id", "budget"]], on="id", suffixes=("", "_y")) if "budget" not in R["base_cpm"] else R["base_cpm"], R["T"] - 4)
    R["cf"], R["ind"], R["fin"] = {}, {}, {}
    for sc in SCENARIOS:
        df, ind, f_ = fin.cashflow_table(sc); R["cf"][sc], R["ind"][sc], R["fin"][sc] = df, ind, f_
    R["wacc"] = fin.wacc_calc()
    R["mc_df"], R["mc_meta"] = mc.run(n_sims); R["mc"] = mc.summarize(R["mc_df"], R["mc_meta"])
    R["mc0_df"], R["mc0_meta"] = mc.run(n_sims, conditioned=False); R["mc0"] = mc.summarize(R["mc0_df"], R["mc0_meta"])
    R["risks"] = ds.risks(); R["tornado"] = an.tornado()
    R["grid_pv"] = an.grid("pm", [0.90, 0.94, 0.97, 1.0, 1.03, 1.06, 1.10], "vm", [0.80, 0.85, 0.90, 0.95, 1.0, 1.05, 1.10])
    R["grid_cw"] = an.grid("wacc", [0.08, 0.09, 0.10, 0.1017, 0.11, 0.12, 0.13], "capex", [COST_BASELINE * x for x in (0.90, 0.95, 1.0, 1.05, 1.10, 1.15, 1.20)])
    R["npv_rate"] = an.npv_vs_rate(); R["reverse"] = an.reverse_stress(); R["stress"] = an.stress_tests(); R["tree"] = an.decision_tree()
    R["suppliers"] = an.score_suppliers(); R["supp_robust"] = an.supplier_robustness()
    R["stake"] = an.stakeholders(); R["pareto"] = an.pareto(); R["imr"] = an.imr_chart(); R["conf"] = an.conformity(); R["coq"] = an.coq(R["evm"]["AC"])
    R["audit_case"] = audit.original_case(); R["audit_sens"] = audit.sensitivity_corrected(); R["anomalies"] = audit.ANOMALIES
    return R
