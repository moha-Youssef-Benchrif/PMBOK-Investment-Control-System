"""Sensibilité, stress tests, arbre de décision, scoring fournisseurs, qualité, parties prenantes, communications."""
import numpy as np, pandas as pd
from scipy.optimize import brentq
from .config import *
from .dataset import *
from .finance import npv_closed, wacc_calc, cashflow_table, irr_xirr

def central_params():
    s = SCENARIOS["Central"]; r = wacc_calc()["wacc"] + s["wacc_shift"]
    return dict(capex=COST_BASELINE * s["capex_mult"], delay_m=s["delay_m"], pm=s["price_mult"], vm=s["vol_mult"], om=s["opex_mult"], wacc=r, rv=s["rv_mult"])
def NPV(**kw):
    p = central_params(); p.update(kw); return float(npv_closed(p["capex"], p["delay_m"], p["pm"], p["vm"], p["om"], p["wacc"], p["rv"])[0])

def tornado():
    c = central_params(); base = NPV()
    cases = [("CAPEX ±10 %", dict(capex=c["capex"]*1.10), dict(capex=c["capex"]*0.90), "+10 %", "−10 %"),
             ("Volume / occupation ±10 %", dict(vm=c["vm"]*0.90), dict(vm=c["vm"]*1.10), "−10 %", "+10 %"),
             ("Prix de vente ±10 %", dict(pm=c["pm"]*0.90), dict(pm=c["pm"]*1.10), "−10 %", "+10 %"),
             ("Coûts d'exploitation ±10 %", dict(om=c["om"]*1.10), dict(om=c["om"]*0.90), "+10 %", "−10 %"),
             ("WACC ±1 point", dict(wacc=c["wacc"]+0.01), dict(wacc=c["wacc"]-0.01), "+1 pt", "−1 pt"),
             ("Retard de mise en service (+3 / −1 mois)", dict(delay_m=c["delay_m"]+3), dict(delay_m=max(c["delay_m"]-1, 0)), "+3 mois", "−1 mois"),
             ("Valeur résiduelle ±20 %", dict(rv=c["rv"]*0.8), dict(rv=c["rv"]*1.2), "−20 %", "+20 %")]
    rows = [dict(variable=n, low_label=ll, high_label=hl, npv_low=NPV(**lo), npv_high=NPV(**hi)) for n, lo, hi, ll, hl in cases]
    df = pd.DataFrame(rows); df["swing"] = (df.npv_high - df.npv_low).abs(); df["base"] = base
    return df.sort_values("swing", ascending=False).reset_index(drop=True)

def grid(xname, xs, yname, ys):
    return pd.DataFrame([[NPV(**{xname: x, yname: y}) for x in xs] for y in ys], index=ys, columns=xs)

def npv_vs_rate(rates=np.arange(0.04, 0.1601, 0.01)):
    c = central_params()
    return pd.DataFrame(dict(rate=rates, npv=[NPV(wacc=r) for r in rates]))

def reverse_stress():
    c = central_params(); out = {}
    out["price_mult_for_NPV0"] = brentq(lambda x: NPV(pm=x), 0.5, 1.2)
    out["volume_mult_for_NPV0"] = brentq(lambda x: NPV(vm=x), 0.3, 1.2)
    out["occupancy_ss_for_NPV0"] = out["volume_mult_for_NPV0"] * OPS["occupancy_ramp"][3]
    out["capex_for_NPV0"] = brentq(lambda x: NPV(capex=x), 50e6, 200e6)
    out["capex_overrun_pct_for_NPV0"] = out["capex_for_NPV0"] / c["capex"] - 1
    out["opex_mult_for_NPV0"] = brentq(lambda x: NPV(om=x), 0.8, 2.0)
    out["wacc_for_NPV0"] = brentq(lambda x: NPV(wacc=x), 0.02, 0.4)
    out["delay_months_for_NPV0"] = brentq(lambda x: NPV(delay_m=x), 0, 60)
    return out

def stress_tests():
    c = central_params(); S = []
    S.append(("Choc de coût matière +25 % sur 30 % du GO+SO", NPV(capex=c["capex"] + 0.25 * MATERIAL_EXPOSURE * (PMB * (CBS_SHARE["GO"] + CBS_SHARE["SO"])))))
    S.append(("Retard de 6 mois + surcoût 0,35 M/mois", NPV(delay_m=7, capex=c["capex"] + 6 * DELAY_COST_PER_MONTH)))
    S.append(("Récession logistique : volume −15 % et prix −5 %", NPV(vm=0.85, pm=0.95)))
    S.append(("Choc de taux : WACC +2 points", NPV(wacc=c["wacc"] + 0.02)))
    S.append(("Scénario combiné sévère", NPV(capex=c["capex"] * 1.12, delay_m=5, vm=0.88, pm=0.95, om=1.08, wacc=c["wacc"] + 0.015, rv=0.85)))
    return pd.DataFrame(S, columns=["stress", "npv"])

def decision_tree():
    """Étude géotechnique complémentaire : faut-il dépenser 0,35 M DH ? (EMV en M DH)."""
    cost_survey = 0.35e6; p = 0.30                     # probabilité d'un sol défavorable (valeur de réf. de R01 entre inhérent et résiduel)
    dl_cost = DELAY_COST_PER_MONTH / WEEKS_PER_MONTH   # coût par semaine de retard
    bad_no_survey = 3.0e6 + 8 * dl_cost                # surcoût fondations non anticipé + 8 sem. de retard
    bad_survey = 1.2e6 + 2 * dl_cost                   # solution anticipée au stade conception + 2 sem.
    emv_no = p * bad_no_survey
    emv_yes = cost_survey + p * bad_survey
    return dict(p_bad=p, cost_survey=cost_survey, bad_no_survey=bad_no_survey, bad_survey=bad_survey, emv_no=emv_no, emv_yes=emv_yes,
                value_of_information=emv_no - emv_yes, decision="Réaliser l'étude" if emv_yes < emv_no else "Ne pas la réaliser")

# ---------------- Fournisseurs ----------------
def score_suppliers(weights=SUPPLIER_WEIGHTS):
    assert abs(sum(weights) - 1) < 1e-9
    df = suppliers()
    sc = pd.DataFrame(dict(supplier=df.supplier))
    sc["Prix"] = 100 * df.price.min() / df.price
    sc["Qualité"] = df.quality * 10
    sc["Délais"] = 100 * df.lead_weeks.min() / df.lead_weeks
    sc["Fiabilité"] = df.reliability * 10
    sc["Risques"] = df.risk * 10
    sc["Capacité technique"] = df.capacity * 10
    sc["TCO"] = 100 * df.tco.min() / df.tco
    sc["Score"] = (sc[SUPPLIER_CRITERIA].values * np.array(weights)).sum(axis=1)
    sc["Rang"] = sc.Score.rank(ascending=False, method="min").astype(int)
    return pd.concat([df[["price", "lead_weeks", "tco"]], sc.drop(columns="supplier")], axis=1).set_index(df.supplier)

def supplier_robustness(n=2000, seed=11):
    """Stabilité du classement sous perturbation Dirichlet des pondérations."""
    rng = np.random.default_rng(seed); base = score_suppliers(); wins = {s: 0 for s in base.index}
    for _ in range(n):
        w = rng.dirichlet(np.array(SUPPLIER_WEIGHTS) * 40)
        sc = (base[SUPPLIER_CRITERIA].values * w).sum(axis=1); wins[base.index[int(np.argmax(sc))]] += 1
    return {k: v / n for k, v in wins.items()}

# ---------------- Parties prenantes ----------------
def stakeholders():
    df = pd.DataFrame(STAKEHOLDERS, columns=["id", "name", "power", "interest", "current", "desired", "expectations", "strategy"])
    q = lambda r: ("Gérer de près" if r.power >= 4 and r.interest >= 4 else "Maintenir satisfait" if r.power >= 4 else "Informer" if r.interest >= 4 else "Surveiller")
    df["quadrant"] = df.apply(q, axis=1); df["gap"] = df.desired - df.current; df["priority"] = df.power * df.interest * (1 + df.gap)
    return df

# ---------------- Qualité ----------------
def pareto():
    df = pd.DataFrame(NCR_CAUSES, columns=["cause", "n"]).sort_values("n", ascending=False)
    df["pct"] = df.n / df.n.sum(); df["cum"] = df.pct.cumsum(); return df.reset_index(drop=True)
def imr_chart(x=None, lsl=30.0):
    x = concrete_samples() if x is None else x
    mr = np.abs(np.diff(x)); mrb = mr.mean(); xb = x.mean(); sig = mrb / 1.128
    ucl, lcl = xb + 2.66 * mrb, xb - 2.66 * mrb
    cpk = (xb - lsl) / (3 * sig)
    return dict(x=x, mean=xb, mr_bar=mrb, sigma=sig, ucl=ucl, lcl=lcl, cpk=cpk, ooc=[int(i) + 1 for i in np.where((x > ucl) | (x < lcl))[0]], below_lsl=int((x < lsl).sum()), lsl=lsl)
INSPECTIONS = [("Béton (RC28, slump)", 46, 41), ("Soudures charpente", 54, 49), ("Étanchéité toiture", 22, 19), ("Dallage (planéité)", 18, 15),
               ("Réseaux incendie", 16, 15), ("Électricité", 20, 19), ("Finitions", 25, 23), ("Documentation / DOE", 30, 26)]
def conformity():
    df = pd.DataFrame(INSPECTIONS, columns=["controle", "inspections", "conformes"]); df["taux"] = df.conformes / df.inspections
    df["defauts_par_100"] = 100 * (1 - df.taux); return df
def coq(ac_to_date):
    c = dict(COQ); tot = sum(c.values()); c["total"] = tot; c["conformance"] = c["prevention"] + c["appraisal"]; c["non_conformance"] = c["internal_failure"] + c["external_failure"]
    c["pct_of_ac"] = tot / ac_to_date; c["failure_pct_of_ac"] = c["non_conformance"] / ac_to_date; return c

# ---------------- Communication ----------------
def channels(n): return n * (n - 1) // 2
def channel_table(ns=(5, 8, 12, 15, 20, 25)): return pd.DataFrame(dict(n=ns, channels=[channels(n) for n in ns]))
