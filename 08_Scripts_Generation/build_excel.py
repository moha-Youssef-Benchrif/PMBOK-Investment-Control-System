"""Génère 03_Excel/Investment_Control_System.xlsx à partir du modèle unique (models/)."""
import sys, os, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "06_Plotly_Dash")); sys.path.insert(0, os.path.dirname(__file__))
from models.results import compute_all
from xl_core import *
import xl_a, xl_b

try:
    import xl_c
except ImportError:
    xl_c = None

OUT = os.environ.get("XL_OUT") or os.path.join(ROOT, "03_Excel", "Investment_Control_System.xlsx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
t0 = time.time(); R = compute_all()
B = Book(OUT)
if xl_c: xl_c.build_home(B, R)
else:
    ws = B.sheet("Accueil", "Accueil (provisoire)", "", BLUE, [30, 20, 20])
    ws.write(4, 0, "Scénario actif", B.F("lbl")); ws.write(4, 1, "Central", B.F("inp")); B.name("Scenario", "'Accueil'!$B$5")
    ws.data_validation(4, 1, 4, 1, {"validate": "list", "source": ["Pessimiste", "Central", "Optimiste"]})
xl_a.build_hypotheses(B, R); xl_a.build_wbs(B, R); xl_a.build_schedule(B, R); xl_a.build_gantt(B, R); xl_a.build_resources(B, R); xl_a.build_evm(B, R); xl_a.build_evm_monthly(B, R)
xl_b.build_flux(B, R); xl_b.build_financement(B, R); xl_b.build_scenarios(B, R); xl_b.build_sensitivity(B, R); xl_b.build_mc(B, R)
if xl_c: xl_c.build_rest(B, R); xl_c.finalize(B)
B.wb.close()
print("OK", OUT, round(time.time() - t0, 1), "s", round(os.path.getsize(OUT) / 1e6, 2), "Mo")
