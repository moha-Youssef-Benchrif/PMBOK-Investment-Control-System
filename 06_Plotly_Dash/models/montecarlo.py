"""Simulation Monte Carlo intégrée : durées (Beta-PERT corrélées), événements du registre des risques (Bernoulli × triangulaire),
incertitudes continues (matériaux, productivité, change, marché, taux) via copule gaussienne ; CPM vectorisé ; VAN/TRI.
Conditionnement possible sur l'état d'avancement (M9) : travaux terminés = valeurs réelles."""
import numpy as np, pandas as pd
from scipy.stats import norm
from .config import *
from .dataset import risks
from .evm import build_state
from .schedule import pert, simulate_durations, cpm_vectorized
from .finance import npv_closed, flows_closed, irr_vectorized, wacc_calc, op_vectors, capex_profile

VARS = ["dmat","go","so","eqp","vol","price","opex","d_int","e_ke","rv","zd"]
TRI = {  # (min, mode, max) — justification dans le rapport
    "dmat": (-0.05, 0.04, 0.25), "go": (0.95, 1.02, 1.18), "so": (0.96, 1.01, 1.12), "eqp": (0.97, 1.01, 1.10),
    "vol": (0.86, 1.00, 1.05), "price": (0.93, 1.00, 1.04), "opex": (0.96, 1.01, 1.10), "rv": (0.80, 1.00, 1.12)}
def corr_matrix():
    C = np.eye(len(VARS)); ix = {v: i for i, v in enumerate(VARS)}
    for a, b, r in [("dmat","go",.5),("go","so",.6),("go","eqp",.3),("so","eqp",.3),("dmat","opex",.3),("vol","price",.4),
                    ("d_int","e_ke",.5),("zd","go",.4),("zd","so",.3),("opex","go",.2),("vol","rv",.4),("price","rv",.3)]:
        C[ix[a], ix[b]] = C[ix[b], ix[a]] = r
    ev = np.linalg.eigvalsh(C); assert ev.min() > 0, "matrice non définie positive"
    return C

def tri_ppf(u, a, c, b):
    fc = (c - a) / (b - a)
    return np.where(u < fc, a + np.sqrt(u * (b - a) * (c - a)), b - np.sqrt((1 - u) * (b - a) * (b - c)))

def run(n=PROJECT["n_sims"], seed=PROJECT["seed"], conditioned=True, return_draws=False):
    rng = np.random.default_rng(seed)
    st = build_state(); d = st["acts"].reset_index(drop=True)
    C = corr_matrix(); L = np.linalg.cholesky(C)
    Z = rng.standard_normal((n, len(VARS))) @ L.T; U = norm.cdf(Z); ix = {v: i for i, v in enumerate(VARS)}
    X = {v: tri_ppf(U[:, ix[v]], *TRI[v]) for v in TRI}
    d_int = 0.010 * Z[:, ix["d_int"]]; e_ke = 0.005 * Z[:, ix["e_ke"]]; zd = Z[:, ix["zd"]]
    wc = wacc_calc(); t = OPS["tax_rate"]; E, D = FIN["equity_pct"], FIN["debt_pct"]
    dwacc = D * (1 - t) * d_int + E * (1.2 * d_int + e_ke)
    # --- Durées
    pct = d.pct.values if conditioned else np.zeros(len(d)); tnow = PROJECT["status_week"] if conditioned else 0.0
    base = d[["id", "O", "M", "P", "preds", "cat", "budget", "k_act"]].copy()
    D_s = simulate_durations(base, n, rng, z_common=zd, rho=0.3)
    es_act = d.ES_act.values; dur_act = d.dur_act.values
    D_tot = np.empty_like(D_s)
    for k in range(len(d)):
        if not conditioned or pct[k] == 0: D_tot[:, k] = D_s[:, k]
        elif pct[k] >= 1.0: D_tot[:, k] = dur_act[k]
        else: D_tot[:, k] = (tnow - es_act[k]) + (1 - pct[k]) * D_s[:, k]
    # --- Événements de risque (probabilités résiduelles) — uniquement sur activités non terminées
    rk = risks(); rk = rk[rk.mc_mode == "event"]
    idx = {i: k for k, i in enumerate(d.id)}
    ev_cost = np.zeros(n); ev_count = np.zeros(n); ev_hit = {}
    for r in rk.itertuples():
        k = idx[r.activity]
        if conditioned and pct[k] >= 1.0: continue
        occ = rng.random(n) < r.p_res
        c = tri_ppf(rng.random(n), r.c_min, r.c_mode, r.c_max); dl = tri_ppf(rng.random(n), r.d_min, r.d_mode, r.d_max)
        D_tot[:, k] += np.where(occ, dl, 0.0); ev_cost += np.where(occ, c, 0.0); ev_count += occ; ev_hit[r.id] = occ.mean()
    T, crit = cpm_vectorized(base.assign(O=base.O), D_tot)
    T_base = st["T_base"]
    delay_w = np.maximum(T - T_base, 0.0); delay_m = delay_w / WEEKS_PER_MONTH
    # --- Coûts : réel à date + reste à faire échantillonné
    b = d.budget.values; ac_done = (d.ev.values * d.k_act.values) if conditioned else np.zeros(len(d))
    rem = (1 - pct) * b
    cat = d.cat.values
    mult = {"GO": X["go"], "SO": X["so"], "EQP": X["eqp"], "ETU": X["so"]}
    remaining = np.zeros(n)
    for c in ("ETU", "GO", "SO", "EQP"):
        rc = rem[cat == c].sum()
        remaining += rc * mult[c]
        if c in ("GO", "SO"): remaining += MATERIAL_EXPOSURE * rc * X["dmat"]
    final_cost = ac_done.sum() + remaining + ev_cost + DELAY_COST_PER_MONTH * delay_m
    # --- Finance
    r_w = wc["wacc"] + dwacc
    tt, cf = flows_closed(final_cost, delay_m, X["price"], X["vol"], X["opex"], X["rv"])
    npv = (cf * (1 + r_w[:, None]) ** (-tt)).sum(axis=1)
    irr = irr_vectorized(tt, cf)
    out = pd.DataFrame(dict(final_cost=final_cost, finish_weeks=T, delay_months=delay_m, event_cost=ev_cost, n_events=ev_count,
        price=X["price"], vol=X["vol"], opex=X["opex"], rv=X["rv"], dwacc=dwacc, dmat=X["dmat"], go=X["go"], so=X["so"], eqp=X["eqp"], npv=npv, irr=irr))
    meta = dict(critical_index=pd.Series(crit, index=d.id), event_freq=ev_hit, seed=seed, n=n, conditioned=conditioned, T_base=T_base,
                ac_done=float(ac_done.sum()), corr=C)
    return (out, meta)

def summarize(df, meta):
    q = lambda s, p: float(np.percentile(s, p))
    res = dict(n=len(df), seed=meta["seed"])
    for nm in ("npv", "final_cost", "finish_weeks", "delay_months", "irr"):
        s = df[nm].dropna()
        res[nm] = dict(mean=float(s.mean()), median=float(s.median()), std=float(s.std()), min=float(s.min()), max=float(s.max()),
                       **{f"P{p}": q(s, p) for p in (5, 10, 20, 50, 80, 90, 95)})
    res["p_npv_neg"] = float((df.npv < 0).mean())
    res["p_cost_gt_bac"] = float((df.final_cost > PMB).mean())
    res["p_cost_gt_baseline"] = float((df.final_cost > COST_BASELINE).mean())
    res["p_cost_gt_funding"] = float((df.final_cost > FUNDING).mean())
    res["p_late_gt0"] = float((df.finish_weeks > meta["T_base"] + 1e-9).mean())
    res["p_delay_gt3m"] = float((df.delay_months > 3).mean())
    res["p_irr_lt_wacc"] = float((df.irr < wacc_calc()["wacc"]).mean())
    res["contingency_p80"] = max(res["final_cost"]["P80"] - PMB, 0); res["contingency_p90"] = max(res["final_cost"]["P90"] - PMB, 0)
    res["expected_exposure"] = float(df.final_cost.mean() - PMB)
    res["es_npv_p10"] = float(df.npv[df.npv <= np.percentile(df.npv, 10)].mean())   # CVaR/Expected shortfall 10 %
    res["corr_npv"] = df[["final_cost", "delay_months", "price", "vol", "opex", "dwacc", "rv", "dmat", "npv"]].corr()["npv"].to_dict()
    return res
