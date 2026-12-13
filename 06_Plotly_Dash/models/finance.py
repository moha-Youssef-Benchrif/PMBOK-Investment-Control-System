"""Modèle financier : cash-flows, VAN/TRI/IP/DRCI/ROI/ROIC, WACC, financement, DSCR.
Forme fermée vectorisée (utilisée par Monte Carlo, sensibilité et formules Excel) + tables année par année."""
import numpy as np, pandas as pd
from scipy.optimize import brentq
from .config import *

def rh(x):                      # arrondi « demi supérieur » (identique à ROUND d'Excel pour x ≥ 0)
    return np.floor(np.asarray(x, dtype=float) + 0.5)

# ---------------- WACC ----------------
def wacc_calc(kd_shift=0.0):
    t = OPS["tax_rate"]; E, D = FIN["equity_pct"], FIN["debt_pct"]
    beta_l = FIN["beta_u"] * (1 + (1 - t) * D / E)
    ke = FIN["rf"] + beta_l * FIN["erp"] + FIN["size_premium"]
    kd = FIN["kd"] + kd_shift
    w = E * ke + D * kd * (1 - t)
    return dict(beta_l=beta_l, ke=ke, kd=kd, kd_after_tax=kd * (1 - t), wacc=w)

# ---------------- Vecteurs d'exploitation (cas de base, multiplicateurs = 1) ----------------
def op_vectors():
    k = np.arange(1, OPS["horizon_years"] + 1)
    ramp = np.array(OPS["occupancy_ramp"])
    ip, ic = OPS["price_inflation"], OPS["cost_inflation"]
    A = PROJECT["area_m2"]
    R = A * ramp * (OPS["tariff_storage"] + OPS["tariff_services"]) * (1 + ip) ** (k - 1)
    F = sum(OPS["fixed_opex"].values()) * (1 + ic) ** (k - 1)
    V = A * ramp * OPS["var_cost_per_m2"] * (1 + ic) ** (k - 1)
    DR = np.diff(np.concatenate([[0.0], R]))
    return dict(k=k, ramp=ramp, R=R, F=F, V=V, DR=DR)

def capex_profile(w_m=None):
    """Poids mensuels de décaissement (courbe en S de la baseline PV), somme = 1."""
    if w_m is not None: return np.asarray(w_m)
    from .evm import build_state, curves
    c = curves(build_state())
    inc = c.pv_inc.values[1:]
    return inc / inc.sum()

DEP_RATE = BUILDING_SHARE / OPS["dep_building_years"] + EQUIP_SHARE / OPS["dep_equipment_years"]
def months_grid(): return np.arange(1, PROJECT["duration_months"] + 1)

def flows_closed(capex, delay_m, pm, vm, om, rv, w_m=None, ov=None):
    """Flux (n, 28) et instants (n, 28) en années : 18 décaissements mensuels puis 10 flux d'exploitation."""
    ov = ov or op_vectors(); w_m = capex_profile(w_m)
    capex, delay_m, pm, vm, om, rv = [np.atleast_1d(np.asarray(x, dtype=float)) for x in (capex, delay_m, pm, vm, om, rv)]
    n = max(len(x) for x in (capex, delay_m, pm, vm, om, rv))
    capex, delay_m, pm, vm, om, rv = [np.broadcast_to(x, (n,)) for x in (capex, delay_m, pm, vm, om, rv)]
    tm = rh(365 * months_grid() / 12) / 365
    tcomm = rh(365 * (PROJECT["duration_months"] + delay_m) / 12) / 365
    tk = tcomm[:, None] + ov["k"][None, :]
    t = OPS["tax_rate"]; fb = BUILDING_SHARE
    ebitda = pm[:, None] * vm[:, None] * ov["R"][None, :] - om[:, None] * (ov["F"][None, :] + vm[:, None] * ov["V"][None, :])
    dep = (capex * DEP_RATE)[:, None]
    fcf = ebitda - t * (ebitda - dep) - OPS["bfr_pct"] * pm[:, None] * vm[:, None] * ov["DR"][None, :]
    vr = rv * OPS["residual_building_pct"] * fb * capex
    fcf[:, -1] += OPS["bfr_pct"] * pm * vm * ov["R"][-1] + vr - t * (vr - OPS["nbv_building_end"] * fb * capex)
    cf = np.concatenate([-(capex[:, None] * w_m[None, :]), fcf], axis=1)
    tt = np.concatenate([np.broadcast_to(tm, (n, len(tm))), tk], axis=1)
    return tt, cf

def npv_closed(capex, delay_m, pm, vm, om, wacc, rv, w_m=None, ov=None):
    """VAN (MAD) à t0 = début du projet, forme fermée vectorisée."""
    tt, cf = flows_closed(capex, delay_m, pm, vm, om, rv, w_m, ov)
    wacc = np.broadcast_to(np.atleast_1d(np.asarray(wacc, dtype=float)), (cf.shape[0],))
    return (cf * (1 + wacc[:, None]) ** (-tt)).sum(axis=1)

def irr_vectorized(tt, cf, lo=-0.3, hi=0.8, iters=70):
    lo = np.full(cf.shape[0], lo); hi = np.full(cf.shape[0], hi)
    f = lambda r: (cf * (1 + r[:, None]) ** (-tt)).sum(axis=1)
    flo, fhi = f(lo), f(hi); ok = (flo > 0) & (fhi < 0)
    for _ in range(iters):
        mid = (lo + hi) / 2; fm = f(mid); up = fm > 0
        lo = np.where(up, mid, lo); hi = np.where(up, hi, mid)
    r = (lo + hi) / 2; r[~ok] = np.nan
    return r

def scenario_params(name=None, **over):
    s = dict(SCENARIOS[name or "Central"]); s.update(over); return s

def cashflow_table(scn="Central", capex_base=COST_BASELINE, **over):
    """Tableau détaillé : mois 1..18 (capex) puis années 1..10. Renvoie (df, indicateurs, financement)."""
    s = scenario_params(scn, **over); ov = op_vectors(); w_m = capex_profile()
    capex = capex_base * s["capex_mult"]; delay = s["delay_m"]
    wc = wacc_calc(s["kd_shift"]); r = wc["wacc"] + s["wacc_shift"]
    t = OPS["tax_rate"]; fb = BUILDING_SHARE
    # --- phase construction
    rows = []
    for m in months_grid():
        d = int(rh(365 * m / 12)); rows.append(dict(period=f"M{m}", kind="capex", days=d, t=d / 365, ebitda=0.0, tax=0.0, dbfr=0.0, capex=-capex * w_m[m - 1], terminal=0.0))
    # --- exploitation
    dcomm = int(rh(365 * (PROJECT["duration_months"] + delay) / 12))
    for i, k in enumerate(ov["k"]):
        rev = s["price_mult"] * s["vol_mult"] * ov["R"][i]
        opex = s["opex_mult"] * (ov["F"][i] + s["vol_mult"] * ov["V"][i])
        eb = rev - opex; dep = capex * DEP_RATE
        tax = t * (eb - dep); dbfr = OPS["bfr_pct"] * s["price_mult"] * s["vol_mult"] * ov["DR"][i]
        term = 0.0
        if i == len(ov["k"]) - 1:
            vr = s["rv_mult"] * OPS["residual_building_pct"] * fb * capex
            term = OPS["bfr_pct"] * s["price_mult"] * s["vol_mult"] * ov["R"][-1] + vr - t * (vr - OPS["nbv_building_end"] * fb * capex)
        rows.append(dict(period=f"Y{k}", kind="op", days=dcomm + 365 * int(k), t=(dcomm + 365 * int(k)) / 365, revenue=rev, opex=opex, ebitda=eb,
                         dep=dep, tax=tax, dbfr=dbfr, capex=0.0, terminal=term))
    df = pd.DataFrame(rows).fillna(0.0)
    df["fcf"] = df.ebitda - df.tax - df.dbfr + df.capex + df.terminal
    df["df"] = (1 + r) ** (-df.t); df["pv"] = df.fcf * df["df"]; df["cum"] = df.fcf.cumsum(); df["cum_pv"] = df.pv.cumsum()
    npv = df.pv.sum()
    ind = dict(scenario=scn, capex=capex, wacc=r, wacc_base=wc["wacc"], **{k: v for k, v in wc.items() if k != "wacc"}, npv=npv)
    ind["irr"] = irr_xirr(df.t.values, df.fcf.values)
    pv_cap = -df[df.kind == "capex"].pv.sum(); pv_op = df[df.kind == "op"].pv.sum()
    ind.update(pv_capex=pv_cap, pv_op=pv_op, pi=pv_op / pv_cap)
    op = df[df.kind == "op"].reset_index(drop=True)
    # délais de récupération (années depuis la mise en service) : cumul des flux d'exploitation vs capex (non actualisé / actualisé)
    ind["payback"] = _payback(op.fcf.values, capex)
    ind["payback_disc"] = _payback(op.pv.values, pv_cap)
    tot_fcf = op.fcf.sum()
    ind["roi_total"] = (tot_fcf - capex) / capex; ind["roi_annual"] = ind["roi_total"] / OPS["horizon_years"]
    st = 3  # année 4 : régime de croisière
    nopat = (op.ebitda[st] - op.dep[st]) * (1 - t); ind["roic_y4"] = nopat / (capex + OPS["bfr_pct"] * op.revenue[st])
    ind["ebitda_y4"] = op.ebitda[st]; ind["revenue_y4"] = op.revenue[st]; ind["ebitda_margin_y4"] = op.ebitda[st] / op.revenue[st]
    # seuil de rentabilité d'exploitation (occupation) en année 4 : EBITDA = 0
    A = PROJECT["area_m2"]; ramp4 = ov["ramp"][st]
    vm_be = s["opex_mult"] * ov["F"][st] / (s["price_mult"] * ov["R"][st] - s["opex_mult"] * ov["V"][st])
    ind["breakeven_occupancy_y4"] = vm_be * ramp4
    n0 = float(npv_closed(capex, delay, s["price_mult"], 0.0, s["opex_mult"], r, s["rv_mult"])[0]); n1 = float(npv_closed(capex, delay, s["price_mult"], 1.0, s["opex_mult"], r, s["rv_mult"])[0])
    ind["npv_breakeven_vol_mult"] = -n0 / (n1 - n0); ind["npv_breakeven_occupancy_ss"] = ind["npv_breakeven_vol_mult"] * ramp4
    ind["npv_closed_check"] = float(npv_closed(capex, delay, s["price_mult"], s["vol_mult"], s["opex_mult"], r, s["rv_mult"])[0])
    fin = financing(capex, w_m, s["kd_shift"], op, df)
    ind.update({k: fin[k] for k in ("debt0","equity","idc","fee","dscr_min","dscr_avg","irr_equity","uses","kd_eff")})
    return df, ind, fin

def _payback(flows, invest):
    cum = -invest
    for i, f in enumerate(flows):
        if cum + f >= 0: return i + (-cum) / f
        cum += f
    return np.nan

def irr_xirr(t, cf):
    f = lambda r: np.sum(cf * (1 + r) ** (-t))
    try: return brentq(f, -0.5, 1.5)
    except ValueError: return np.nan

def financing(capex, w_m, kd_shift, op, df):
    kd = FIN["kd"] + kd_shift; E, D = FIN["equity_pct"], FIN["debt_pct"]
    draws = D * capex * w_m; bal = 0.0; idc = 0.0
    sched = []
    for m, dr in enumerate(draws, 1):
        interest = bal * kd / 12; bal += interest + dr; idc += interest
        sched.append(dict(month=m, draw=dr, interest=interest, balance=bal))
    debt0 = bal; fee = FIN["upfront_fee"] * D * capex
    uses = capex + idc + fee; equity = E * capex + fee
    n = len(op); pay = np.zeros(n); intr = np.zeros(n); bal_y = np.zeros(n); b = debt0
    amort = debt0 * kd / (1 - (1 + kd) ** (-(FIN["debt_years"] - 1)))     # 1 an de différé + annuités constantes sur 9 ans
    for i in range(n):
        intr[i] = b * kd
        princ = 0.0 if i == 0 else amort - intr[i]
        pay[i] = intr[i] + princ; b -= princ; bal_y[i] = b
    cfads = (op.ebitda - op.tax - op.dbfr).values
    dscr = cfads / pay
    # flux actionnaires : apports (mois) puis (FCF − service de la dette)
    eq_flows = list(-(E * capex * w_m)); eq_flows[0] -= fee
    t_eq = list(df[df.kind == "capex"].t.values) + list(op.t.values)
    eq_flows += list(op.fcf.values - pay)
    return dict(debt0=debt0, equity=equity, idc=idc, fee=fee, uses=uses, kd_eff=kd, schedule=pd.DataFrame(sched),
                debt_service=pay, interest=intr, balance=bal_y, cfads=cfads, dscr=dscr, dscr_min=float(dscr.min()), dscr_avg=float(dscr.mean()),
                irr_equity=irr_xirr(np.array(t_eq), np.array(eq_flows)), eq_flows=np.array(eq_flows), t_eq=np.array(t_eq))
