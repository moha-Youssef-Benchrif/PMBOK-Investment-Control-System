"""Ouvre le classeur dans Excel (COM), recalcule et compare avec le modèle Python (source de vérité)."""
import sys, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "06_Plotly_Dash"))
import numpy as np, win32com.client as w32
from models.results import compute_all
from models.config import *

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "03_Excel", "Investment_Control_System.xlsx")
R = compute_all()
import time, pythoncom
for _i in range(8):
    try:
        xl = w32.gencache.EnsureDispatch("Excel.Application") if False else w32.DispatchEx("Excel.Application"); break
    except Exception as e:
        print("retry", _i, e); time.sleep(6)
xl.Visible = False; xl.DisplayAlerts = False
wb = xl.Workbooks.Open(path)
xl.CalculateFull()
def nm(n):
    try: return wb.Names(n).RefersToRange.Value
    except Exception as e: return f"ERR:{e}"
rows = []
def chk(label, excel, py, tol=1e-6, rel=True):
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
sb = wb.Worksheets("Scenarios"); S = {}
for j, s in enumerate(["Pessimiste", "Central", "Optimiste"]):
    ind = R["ind"][s]; f = R["fin"][s]
    col = 3 + j
    def cell(r): return sb.Cells(r, col).Value
    chk(f"VAN {s}", cell(5), ind["npv"], 1e-7); chk(f"TRI {s}", cell(6), ind["irr"], 1e-6); chk(f"WACC {s}", cell(7), ind["wacc"], 1e-9); chk(f"IP {s}", cell(9), ind["pi"], 1e-7)
    chk(f"Payback {s}", cell(10), ind["payback"], 1e-6); chk(f"PaybackAct {s}", cell(11), ind["payback_disc"], 1e-6); chk(f"ROI {s}", cell(12), ind["roi_total"], 1e-7); chk(f"ROIC {s}", cell(13), ind["roic_y4"], 1e-7)
    chk(f"Chk closed form {s}", cell(15), 0, 1e-3, rel=False)
chk("DSCRmin", nm("DSCRmin"), fin["dscr_min"] if "dscr_min" in fin else c["dscr_min"]); chk("TRIeq", nm("TRIeq"), c["irr_equity"], 1e-6); chk("Dette0", nm("Dette0"), c["debt0"]); chk("IDC", nm("IDC"), c["idc"]); chk("ChkFin", nm("ChkFin"), 0, 1e-3, rel=False)
chk("MC_mean", nm("MC_mean"), mcd.npv.mean(), 1e-6); chk("MC_p10", nm("MC_p10"), np.percentile(mcd.npv, 10), 1e-6); chk("MC_pneg", nm("MC_pneg"), (mcd.npv < 0).mean(), 1e-9); chk("MC_c80", nm("MC_c80"), np.percentile(mcd.final_cost, 80), 1e-9)
chk("MC_chk (écart max VAN)", nm("MC_chk"), 0, 1.0, rel=False)
# charge des ressources
ws = wb.Worksheets("Ressources")
errs = 0
for sh in wb.Worksheets:
    ur = sh.UsedRange; v = ur.Value
    if v is None: continue
    if not isinstance(v, tuple): continue
    n = 0
    for r_ in v:
        for x in r_:
            if isinstance(x, int) and x < 0 and x in (-2146826281, -2146826259, -2146826246, -2146826252, -2146826265, -2146826288, -2146826273):  # codes d'erreur COM
                n += 1
    if n: print("ERREURS", sh.Name, n); errs += n
print("cellules en erreur :", errs)
nfail = sum(1 for r in rows if not r[4]); print("RÉSUMÉ :", len(rows) - nfail, "OK /", nfail, "FAIL")
json.dump([(a, str(b), str(c_), str(d), e) for a, b, c_, d, e in rows], open(os.path.join(ROOT, "07_Documentation", "verif_excel_python.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
wb.Close(False); xl.Quit()
