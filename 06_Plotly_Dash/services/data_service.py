"""Accès unique aux résultats du modèle (mêmes règles de calcul que le classeur Excel) avec cache mémoire."""
import os, pickle, threading
from functools import lru_cache
from models import config as cfg
from models.results import compute_all
from models import rules as RL

SCENARIOS = list(cfg.SCENARIOS)
_LOCK = threading.Lock()
_CACHE_FILE = os.environ.get("PMIS_RESULTS_CACHE", os.path.join(os.path.dirname(__file__), "..", "..", "tools", "R.pkl"))


def get_results(n_sims: int | None = None) -> dict:
    """n_sims=None → taille par défaut (10 000) ; utilise le cache disque s'il est présent et cohérent."""
    n = n_sims or cfg.PROJECT["n_sims"]
    return _compute(n)


@lru_cache(maxsize=4)
def _compute(n: int) -> dict:
    with _LOCK:
        if n == cfg.PROJECT["n_sims"] and os.path.exists(_CACHE_FILE) and not os.environ.get("PMIS_NO_CACHE"):
            try:
                R = pickle.load(open(_CACHE_FILE, "rb"))
                if R["mc"]["n"] == n: return R
            except Exception:
                pass
        return compute_all(n)


def alerts(R): return RL.evaluate(R)


def kpis(R, scenario):
    """Cartes KPI de l'accueil (identiques aux cartes de la feuille Accueil)."""
    i, ev, mc = R["ind"][scenario], R["evm"], R["mc"]
    return dict(npv=i["npv"], irr=i["irr"], wacc=i["wacc"], pi=i["pi"], payback=i["payback"], dscr_min=i["dscr_min"], capex=i["capex"],
                cpi=ev["CPI"], spi=ev["SPI"], eac=ev["EAC_selected"], p_on_time=R["pert"]["p_on_time"], p_npv_neg=mc["p_npv_neg"])
