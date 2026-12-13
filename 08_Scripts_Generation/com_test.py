import sys, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "06_Plotly_Dash"))
import win32com.client as w, numpy as np
from models.results import compute_all
R = compute_all()
xl = w.GetActiveObject("Excel.Application"); wb = xl.ActiveWorkbook
N = lambda n: wb.Names(n).RefersToRange.Value
out = {}
for s in ["Pessimiste", "Optimiste", "Central"]:
    wb.Worksheets("Accueil").Range("B4").Value = s; xl.Calculate()
    ind = R["ind"][s]
    r = dict(van=N("VAN_Sel"), tri=N("TRI_Sel"), wacc=N("WACC_Sel"), ip=N("IP_Sel"), dscr=N("DSCRmin"), eq=N("TRIeq"), chk=N("ChkVAN"), crit=N("N_AlertCrit"), glob=N("CheckGlobal"))
    py = dict(van=ind["npv"], tri=ind["irr"], wacc=ind["wacc"], ip=ind["pi"], dscr=ind["dscr_min"], eq=ind["irr_equity"])
    print(s, {k: (round(r[k], 6) if isinstance(r[k], float) else r[k]) for k in r}, "\n   écarts vs Python:", {k: float(abs(r[k] - py[k]) / abs(py[k])) for k in py})
    out[s] = dict(excel=r, python=py)
# erreurs dans toutes les feuilles
errs = {}
for ws in wb.Worksheets:
    ur = ws.UsedRange; vals = ur.Value
    if vals is None or not isinstance(vals, tuple): continue
    n = 0; ex = []
    for i, row in enumerate(vals):
        for j, v in enumerate(row):
            if isinstance(v, int) and v < -2146826000:   # codes d'erreur COM
                n += 1
                if len(ex) < 4: ex.append((i + ur.Row, j + ur.Column, v))
    if n: errs[ws.Name] = (n, ex)
print("cellules en erreur par feuille :", errs)
print("graphiques :", {ws.Name: ws.ChartObjects().Count for ws in wb.Worksheets if ws.ChartObjects().Count})
json.dump(out, open(os.path.join(ROOT, "07_Documentation", "test_scenarios_excel_com.json"), "w", encoding="utf-8"), indent=1, default=str)
