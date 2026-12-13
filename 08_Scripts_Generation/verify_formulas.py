"""Ouvre le classeur dans Excel (COM), recalcule et compare avec le modèle Python (source de vérité)."""
import sys, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "06_Plotly_Dash"))
import numpy as np
from models.results import compute_all
from models.config import *

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "03_Excel", "Investment_Control_System.xlsx")
NMC = int(os.environ.get("XL_MC_ROWS", 10000)); R = compute_all()
import openpyxl, formulas, time
base = os.path.basename(path)
wbo = openpyxl.load_workbook(path, read_only=False)
xlm = formulas.ExcelModel().loads(path).finish(); sol = xlm.calculate()
def cellv(sheet, addr):
    k = f"'[{base}]{sheet.upper()}'!{addr.replace('$','')}"
    v = sol[k].value
    return v[0][0] if hasattr(v, "__getitem__") and not isinstance(v, str) else v
def nm(n):
    dn = wbo.defined_names[n]; ref = dn.attr_text; sh, addr = ref.split("!"); sh = sh.strip("'")
    return cellv(sh, addr)
rows = []
def chk(label, excel, py, tol=1e-6, rel=True):
    if (isinstance(excel, str) and excel.startswith("#N/A") and (py is None or (isinstance(py, float) and np.isnan(py)))):
        rows.append((label, "#N/A", "nan", 0, True)); print("OK  ", label, "indéfini des deux côtés"); return
    try:
        e = float(excel); p = float(py); d = abs(e - p) / (abs(p) if rel and abs(p) > 1e-12 else 1)
        ok = d <= tol
    except Exception: e, p, d, ok = excel, py, None, False
    rows.append((label, e, p, d, ok)); print(("OK  " if ok else "FAIL"), label, e, p, d)

ev = R["evm"]; c = R["ind"]["Central"]; fin = R["fin"]["Central"]; mc = R["mc"]; mcd = R["mc_df"]
chk("CtrlBudget", nm("CtrlBudget"), 0, 1e-9, rel=False); chk("CtrlParts", nm("CtrlParts"), 1.0, 1e-9)
chk("T_Base", nm("T_Base"), R["T"]); chk("T_TE", nm("T_TE"), R["T_te"]); chk("T_Prev", nm("T_Prev"), R["state"]["T_forecast"]); chk("N_Crit", nm("N_Crit"), len(R["critical"]))
chk("PERT_mu", nm("PERT_mu"), R["pert"]["mu"]); chk("PERT_sd", nm("PERT_sd"), R["pert"]["sd"] if "sd" in R["pert"] else np.sqrt(R["pert"]["var"])); chk("PERT_p78", nm("PERT_p78"), R["pert"]["p_on_time"])
for k, n in [("PV", "EV_PV"), ("EV", "EV_EV"), ("AC", "EV_AC"), ("CPI", "EV_CPI"), ("SPI", "EV_SPI"), ("EAC_typical", "EAC_typ"), ("EAC_atypical", "EAC_aty"), ("EAC_cpi_spi", "EAC_cs"), ("EAC_bottom_up", "EAC_bu"), ("TCPI_BAC", "TCPI_BAC"), ("TCPI_EAC", "TCPI_EAC"), ("contingency_left", "Cont_Rest")]:
    chk(n, nm(n), ev[k])
chk("WACC0", nm("WACC0"), R["wacc"]["wacc"]); chk("CtrlPoids", nm("CtrlPoids"), 1.0, 1e-9)
S = {}
for j, s in enumerate(["Pessimiste", "Central", "Optimiste"]):
    ind = R["ind"][s]; f = R["fin"][s]
    col = 3 + j
    def cell(r): return cellv('Scenarios', f'{chr(64+col)}{r}')
    chk(f"VAN {s}", cell(5), ind["npv"], 1e-7); chk(f"TRI {s}", cell(6), ind["irr"], 1e-6); chk(f"WACC {s}", cell(7), ind["wacc"], 1e-9); chk(f"IP {s}", cell(9), ind["pi"], 1e-7)
    chk(f"Payback {s}", cell(10), ind["payback"], 1e-6); chk(f"PaybackAct {s}", cell(11), ind["payback_disc"], 1e-6); chk(f"ROI {s}", cell(12), ind["roi_total"], 1e-7); chk(f"ROIC {s}", cell(13), ind["roic_y4"], 1e-7)
    chk(f"Chk closed form {s}", cell(15), 0, 1.0, rel=False)
chk("DSCRmin", nm("DSCRmin"), fin["dscr_min"] if "dscr_min" in fin else c["dscr_min"]); chk("TRIeq", nm("TRIeq"), c["irr_equity"], 1e-6); chk("Dette0", nm("Dette0"), c["debt0"]); chk("IDC", nm("IDC"), c["idc"]); chk("ChkFin", nm("ChkFin"), 0, 1e-3, rel=False)
chk("MC_mean", nm("MC_mean"), mcd.npv.head(NMC).mean(), 1e-6); chk("MC_p10", nm("MC_p10"), np.percentile(mcd.npv.head(NMC), 10), 1e-6); chk("MC_pneg", nm("MC_pneg"), (mcd.npv.head(NMC) < 0).mean(), 1e-9); chk("MC_c80", nm("MC_c80"), np.percentile(mcd.final_cost.head(NMC), 80), 1e-9)
chk("MC_chk (écart max VAN)", nm("MC_chk"), 0, 1.0, rel=False)

# ---- feuilles C/D/E : risques, achats, qualité, parties prenantes, registres, alertes, audit, contrôles
from models import rules as RL, audit as AU, dataset as ds
rk = R["risks"]; sp = R["suppliers"]; cf = R["conf"]; stk = R["stake"]; im = R["imr"]; cq = R["coq"]
chk("EMV_Inh", nm("EMV_Inh"), rk.emv_inh.sum(), 1e-9); chk("EMV_Res", nm("EMV_Res"), rk.emv_res.sum(), 1e-9)
chk("N_RisqCrit", nm("N_RisqCrit"), (rk.score >= 15).sum(), 0, rel=False); chk("N_RisqCritRes", nm("N_RisqCritRes"), (rk.score_res >= 15).sum(), 0, rel=False)
chk("TauxConf", nm("TauxConf"), cf.conformes.sum() / cf.inspections.sum(), 1e-9); chk("Cpk", nm("Cpk"), im["cpk"], 1e-6); chk("XBar", nm("XBar"), im["mean"], 1e-9); chk("LCS_X", nm("LCS_X"), im["ucl"], 1e-9)
chk("COQ_Total", nm("COQ_Total"), cq["total"], 1e-9); chk("COQ_NC_pct", nm("COQ_NC_pct"), cq["failure_pct_of_ac"], 1e-9)
chk("EcartEngagement", nm("EcartEngagement"), stk.gap.mean(), 1e-9)
chg = sum(x[3] for x in ds.CHANGES if x[5] == "Approuvé"); chk("Chg_Cout", nm("Chg_Cout"), chg, 1e-9); chk("Chg_PctCont", nm("Chg_PctCont"), chg / CONTINGENCY, 1e-9)
best = sp["Score"].idxmax(); chk("AO_Gagnant", 1.0 if nm("AO_Gagnant") == best else 0.0, 1.0, 0, rel=False)
for i, (sname, row) in enumerate(ds.suppliers().iterrows() if False else enumerate(ds.suppliers().supplier)):
    chk(f"Score offre {i+1}", cellv("Approvisionnements", f"S{8+i}"), sp.loc[row, "Score"], 1e-9); chk(f"Rang offre {i+1}", cellv("Approvisionnements", f"T{8+i}"), sp.loc[row, "Rang"], 0, rel=False)
chk("CtrlPMBOK", 1.0 if nm("CtrlPMBOK") == "OK" else 0.0, 1.0, 0, rel=False); chk("CtrlRACI", 1.0 if nm("CtrlRACI") == "OK" else 0.0, 1.0, 0, rel=False)
chk("CtrlPoidsAO", 1.0 if str(nm("CtrlPoidsAO")).startswith("OK") else 0.0, 1.0, 0, rel=False)
# règles d'alerte (valeurs et statuts) : Python = Excel (indicateurs Monte Carlo : sur les NMC premiers tirages)
rv = RL.values(R); import pandas as pd
mcn = R["mc_df"].head(NMC)
rv["AL12"] = float((mcn.npv < 0).mean()); rv["AL13"] = float((mcn.final_cost > COST_BASELINE).mean())
ws_ = wbo["Alertes"]; ids = [ws_.cell(row=6 + i, column=1).value for i in range(len(RL.RULES))]
nc = 0
for i, rule in enumerate(RL.RULES):
    rid = rule[0]; xv = cellv("Alertes", f"D{6+i}"); xs = cellv("Alertes", f"H{6+i}")
    if rid in ("AL12", "AL13") and NMC != 10000: chk(f"Règle {rid} valeur", xv, rv[rid], 0.05); continue
    chk(f"Règle {rid} valeur", xv, rv[rid], 1e-6); ps = RL.status(rv[rid], rule[3], rule[4], rule[5]); chk(f"Règle {rid} statut", 1.0 if xs == ps else 0.0, 1.0, 0, rel=False); nc += (ps == "CRITIQUE")
if NMC == 10000: chk("N_AlertCrit", nm("N_AlertCrit"), nc, 0, rel=False)
# audit du cas d'origine
a0 = R["audit_case"]
chk("AuVAN", nm("AuVAN"), a0["npv"], 1e-9); chk("AuTRI", nm("AuTRI"), a0["irr"], 1e-6); chk("AuPB", nm("AuPB"), a0["payback"], 1e-9); chk("AuPBD", nm("AuPBD"), a0["payback_disc"], 1e-9); chk("AuIP", nm("AuIP"), a0["pi"], 1e-9)
chk("AuCPI", nm("AuCPI"), a0["evm"]["CPI"], 1e-9); chk("AuEAC", nm("AuEAC"), a0["evm"]["EAC_typical"], 1e-9)
chk("AuNbErr (VAN fausses du doc)", nm("AuNbErr"), int((R["audit_sens"].status == "Erroné").sum()), 0, rel=False)
# contrôles d'intégrité
wc = wbo["Controles"]; nerr = 0; nchk = 0
for r in range(5, 5 + 16):
    s_ = cellv("Controles", f"E{r}")
    if s_ in ("OK", "ERREUR"): nchk += 1; nerr += (s_ == "ERREUR")
    if s_ == "ERREUR": print("   contrôle en erreur :", wc.cell(row=r, column=2).value)
chk(f"Contrôles d'intégrité en erreur (sur {nchk})", nerr, 0, 0, rel=False)
nfail = sum(1 for r in rows if not r[4]); print("RÉSUMÉ :", len(rows) - nfail, "OK /", nfail, "FAIL")
json.dump([(a, str(b), str(c_), str(d), e) for a, b, c_, d, e in rows], open(os.path.join(ROOT, "07_Documentation", "verif_excel_python.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

