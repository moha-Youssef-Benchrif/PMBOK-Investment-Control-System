"""Earned Value Management : courbes PV/EV/AC, indicateurs, prévisions (4 variantes d'EAC), seuils d'alerte."""
import numpy as np, pandas as pd
from .config import *
from .dataset import activities
from .schedule import pert, cpm

def clip01(x): return np.clip(x, 0.0, 1.0)

def month_weeks(m): return m * WEEKS_PER_MONTH

def build_state():
    """Planning de référence + 'réel' reconstruit : durées réelles = M + delta, facteur de coût réel k_act.
    Renvoie dictionnaire avec tables par activité et séries mensuelles."""
    a = pert(activities())
    base, T0 = cpm(a, "M")                                           # baseline
    act = a.copy(); act["M_act"] = act.M + act.delta
    actc, Tf = cpm(act.assign(M=act.M_act), "M")                      # planning réel / prévisionnel (CPM sur durées réelles)
    t = PROJECT["status_week"]
    d = base[["id","name","phase","cat","wbs","budget","ES","EF","dur","TF","FF","critical","preds","res","O","M","P","te","var","k_act","k_fc","delta"]].copy()
    d["ES_act"] = actc.ES.values; d["EF_act"] = actc.EF.values; d["dur_act"] = actc.dur.values
    d["pv"] = d.budget * clip01((t - d.ES) / d.dur)
    d["pct"] = clip01((t - d.ES_act) / d.dur_act)                      # avancement physique réel (linéaire)
    d["pct"] = np.round(d.pct, 3)
    d["ev"] = d.budget * d.pct
    d["ac"] = d.ev * d.k_act
    d["etc_fc"] = d.budget * (1 - d.pct) * d.k_fc                      # reste à faire ré-estimé (bottom-up)
    return dict(acts=d, T_base=T0, T_forecast=Tf)

def curves(state, months=PROJECT["duration_months"]):
    d = state["acts"]; rows = []
    for m in range(0, months + 1):
        t = month_weeks(m)
        pv = (d.budget * clip01((t - d.ES) / d.dur)).sum()
        ev = (d.budget * np.round(clip01((t - d.ES_act) / d.dur_act), 3)).sum()
        ac = (d.budget * np.round(clip01((t - d.ES_act) / d.dur_act), 3) * d.k_act).sum()
        rows.append(dict(month=m, week=t, pv=pv, ev=ev, ac=ac))
    c = pd.DataFrame(rows)
    st = PROJECT["status_month"]
    c.loc[c.month > st, ["ev", "ac"]] = np.nan
    c["cpi"] = c.ev / c.ac; c["spi"] = c.ev / c.pv
    c["pv_inc"] = c.pv.diff().fillna(0)
    return c

def indicators(d, bac=PMB, status_week=PROJECT["status_week"]):
    PV, EV, AC = d.pv.sum(), d.ev.sum(), d.ac.sum()
    CPI, SPI = EV / AC, EV / PV
    ETC_re = d.etc_fc.sum()
    out = dict(BAC=bac, PV=PV, EV=EV, AC=AC, CV=EV - AC, SV=EV - PV, CPI=CPI, SPI=SPI,
               pct_planned=PV / bac, pct_complete=EV / bac, pct_spent=AC / bac,
               EAC_typical=bac / CPI,                         # tendance CPI (écarts typiques)
               EAC_atypical=AC + (bac - EV),                   # écart atypique
               EAC_cpi_spi=AC + (bac - EV) / (CPI * SPI),
               EAC_bottom_up=AC + ETC_re)
    for k in ("typical", "atypical", "cpi_spi", "bottom_up"):
        e = out["EAC_" + k]; out["ETC_" + k] = e - AC; out["VAC_" + k] = bac - e
    out["TCPI_BAC"] = (bac - EV) / (bac - AC)
    out["TCPI_EAC"] = (bac - EV) / (out["EAC_bottom_up"] - AC)
    out["EAC_selected"] = out["EAC_bottom_up"]               # hypothèse retenue : ré-estimation ascendante
    out["VAC_selected"] = bac - out["EAC_selected"]
    out["contingency_used"] = max(out["EAC_selected"] - bac, 0)
    out["contingency_left"] = CONTINGENCY - out["contingency_used"]
    out["EAC_vs_baseline_cost"] = out["EAC_selected"] - COST_BASELINE
    return out

def alerts(ind, thr=THRESHOLDS):
    a = []
    def lv(v, w, c, lower=True):
        return "CRITIQUE" if (v < c if lower else v > c) else ("ATTENTION" if (v < w if lower else v > w) else "OK")
    a.append(("CPI", ind["CPI"], lv(ind["CPI"], thr["cpi_warn"], thr["cpi_crit"]), "Analyser les dépassements par lot, geler les engagements non essentiels"))
    a.append(("SPI", ind["SPI"], lv(ind["SPI"], thr["spi_warn"], thr["spi_crit"]), "Examiner le planning, activer fast-tracking sur chemin critique"))
    r = ind["EAC_selected"] / ind["BAC"] - 1
    a.append(("EAC/BAC − 1", r, lv(r, thr["eac_over_bac_warn"], thr["eac_over_bac_crit"], lower=False), "Plan correctif et validation du CODIR si > BAC"))
    return a
