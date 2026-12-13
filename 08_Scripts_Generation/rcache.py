"""Cache du dictionnaire de résultats (source unique) pour les générateurs PPTX / DOCX / Dash : évite de relancer Monte Carlo."""
import os, sys, pickle
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "06_Plotly_Dash"))
def load(force=False):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "R.pkl")   # cache à côté du script (ignoré par git)
    if os.path.exists(p) and not force:
        return pickle.load(open(p, "rb"))
    from models.results import compute_all
    R = compute_all(); pickle.dump(R, open(p, "wb")); return R
if __name__ == "__main__":
    R = load(True); print("cache ok", len(R))
