import sys, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "06_Plotly_Dash"))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter
NAVY, BLUE, TURQ, GREEN, ORANGE, RED, WHITE = "#0B1220", "#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#EF4444", "#FFFFFF"
GREY, LGREY, MGREY = "#64748B", "#E2E8F0", "#94A3B8"
FONT = "Segoe UI" if any("Segoe UI" in f.name for f in fm.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({"font.family": FONT, "font.size": 10, "axes.edgecolor": MGREY, "axes.labelcolor": NAVY, "axes.titleweight": "bold", "axes.titlesize": 12,
    "axes.spines.top": False, "axes.spines.right": False, "xtick.color": GREY, "ytick.color": GREY, "svg.fonttype": "none", "figure.dpi": 100,
    "axes.titlecolor": NAVY, "legend.frameon": False, "axes.grid": True, "grid.color": LGREY, "grid.linewidth": .6, "axes.axisbelow": True})
OUT = os.path.join(ROOT, "05_Visualisations"); CATALOG = []
def fr(x, d=1):
    return f"{x:,.{d}f}".replace(",", "\u202f").replace(".", ",")
def mfmt(d=0): return FuncFormatter(lambda v, p: fr(v / 1e6, d))
def pct(x, d=1): return fr(100 * x, d) + " %"
def save(fig, cid, title, unit, legend, interp, reco, source="Modèle PMBOK Investment Control System (données fictives)", data=""):
    fig.savefig(f"{OUT}/SVG/{cid}.svg", bbox_inches="tight", facecolor="white")
    fig.savefig(f"{OUT}/PNG/{cid}.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    CATALOG.append(dict(id=cid, title=title, unit=unit, legend=legend, interpretation=interp, recommendation=reco, source=source, data=data))
def box(ax, x, y, w, h, text, fc=BLUE, tc="white", fs=9, ec=None, bold=False, r=0.02, alpha=1.0, va="center"):
    from matplotlib.patches import FancyBboxPatch
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec or fc, lw=1, alpha=alpha); ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va=va, color=tc, fontsize=fs, fontweight="bold" if bold else "normal", wrap=True)
def arrow(ax, x0, y0, x1, y1, c=GREY, lw=1.2, style="-|>", rad=0.0):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle=style, color=c, lw=lw, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))
def blank(figsize=(11, 6)):
    fig, ax = plt.subplots(figsize=figsize); ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(0, 1); return fig, ax
def finish_catalog():
    json.dump(CATALOG, open(f"{OUT}/chart_catalog.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
