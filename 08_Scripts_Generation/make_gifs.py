"""Animations GIF du README (docs/img/), calculées depuis le noyau de calcul : aucune valeur saisie à la main.

Usage :  python 08_Scripts_Generation/make_gifs.py [dossier_de_sortie]
Sortie par défaut : docs/img/ à la racine du dépôt. Recalcule la simulation Monte Carlo (quelques minutes)
si le cache n'est pas déjà en mémoire ; graine fixe, donc résultats identiques d'une exécution à l'autre.
"""
import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "06_Plotly_Dash"))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from models.results import compute_all

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "img"); os.makedirs(OUT, exist_ok=True)
R = compute_all()
NAVY, BLUE, CYAN, GREEN, ORANGE, RED, GREY = "#0F172A", "#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#EF4444", "#64748B"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#CBD5E1",
                     "axes.grid": True, "grid.color": "#E2E8F0", "grid.linewidth": .7, "figure.facecolor": "white"})
fr = lambda x, d=1: f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
FPS = 12
INTRO = 14   # images finales affichées d'abord (aperçu quand le GIF est en pause)


def save(fig, upd, frames, name):
    anim = FuncAnimation(fig, upd, frames=frames, interval=1000 / FPS)
    p = os.path.join(OUT, name); anim.save(p, writer=PillowWriter(fps=FPS), dpi=80); plt.close(fig)
    print(name, round(os.path.getsize(p) / 1e6, 2), "Mo", len(frames) if hasattr(frames, "__len__") else frames, "images")


# ---------------------------------------------------------------- 1. courbes en S (EVM)
def evm_gif():
    c = R["curves"]; m = c.month.values; pv = c.pv.values / 1e6; ev = c.ev.values / 1e6; ac = c.ac.values / 1e6
    ev_m = R["evm"]; BAC = ev_m["BAC"] / 1e6; EAC = ev_m["EAC_selected"] / 1e6; M9 = 9
    sub = 4; grid = np.linspace(0, M9, M9 * sub + 1)
    f_ev = lambda t: np.interp(t, m[:M9 + 1], ev[:M9 + 1]); f_ac = lambda t: np.interp(t, m[:M9 + 1], ac[:M9 + 1]); f_pv = lambda t: np.interp(t, m, pv)
    cpi = lambda t: f_ev(t) / f_ac(t) if t > 0 else np.nan; spi = lambda t: f_ev(t) / f_pv(t) if t > 0 else np.nan
    fig, ax = plt.subplots(figsize=(9, 4.8)); fig.subplots_adjust(left=.08, right=.97, top=.86, bottom=.13)
    ax.plot(m, pv, color=GREY, ls="--", lw=1.6, label="PV – valeur planifiée"); ax.axhline(BAC, color=NAVY, lw=1, ls=":"); ax.text(.2, BAC + 1.2, f"BAC {fr(BAC,0)} M", color=NAVY, fontsize=9)
    ax.set_xlim(0, 18.3); ax.set_ylim(0, 96); ax.set_xlabel("Mois depuis le démarrage"); ax.set_ylabel("M MAD"); ax.set_xticks(range(0, 19, 3))
    lev, = ax.plot([], [], color=BLUE, lw=2.8, label="EV – valeur acquise"); lac, = ax.plot([], [], color=ORANGE, lw=2.8, label="AC – coût réel")
    dev, = ax.plot([], [], "o", color=BLUE, ms=7); dac, = ax.plot([], [], "o", color=ORANGE, ms=7)
    eac_pt, = ax.plot([], [], "D", color=RED, ms=9, label="EAC – estimation à terminaison"); eac_tx = ax.text(12.4, EAC + 4.5, "", color=RED, fontsize=10, fontweight="bold")
    ax.legend(loc="center left", frameon=False, fontsize=9, bbox_to_anchor=(0.005, 0.60))
    tit = fig.suptitle("", fontsize=13, fontweight="bold", color=NAVY, x=.08, ha="left", y=.97)
    kp = ax.text(.985, .06, "", transform=ax.transAxes, ha="right", fontsize=11, color=NAVY, bbox=dict(boxstyle="round,pad=.4", fc="#F1F5F9", ec="#CBD5E1"))
    tac = ax.text(8.85, ac[M9] + 6, "", color=ORANGE, fontsize=9.5, fontweight="bold", ha="right"); tev = ax.text(9.25, ev[M9] - 9, "", color=BLUE, fontsize=9.5, fontweight="bold")
    seq = list(grid) + [M9] * 14

    def upd(i):
        t = seq[i]; tt = grid[grid <= t + 1e-9]
        lev.set_data(tt, [f_ev(x) for x in tt]); lac.set_data(tt, [f_ac(x) for x in tt]); dev.set_data([t], [f_ev(t)]); dac.set_data([t], [f_ac(t)])
        tit.set_text(f"Pilotage par la valeur acquise – mois {t:.1f}".replace(".", ","))
        kp.set_text(f"CPI = {fr(cpi(t),2) if t>0 else '–'}    SPI = {fr(spi(t),2) if t>0 else '–'}")
        if i >= len(grid) + 4: eac_pt.set_data([18], [EAC]); eac_tx.set_text(f"EAC = {fr(EAC)} M")
        else: eac_pt.set_data([], []); eac_tx.set_text("")
        if i >= len(grid): tac.set_text(f"AC {fr(ac[M9])} M"); tev.set_text(f"EV {fr(ev[M9])} M")
    save(fig, upd, [len(seq) - 1] * INTRO + list(range(len(seq))), "evm_courbes_en_S.gif")


# ---------------------------------------------------------------- 2. Monte Carlo
def mc_gif():
    npv = R["mc_df"].npv.values / 1e6; N = len(npv); bins = np.linspace(-32, 44, 77)
    full, _ = np.histogram(npv, bins); ymax = full.max() * 1.12
    ns = sorted(set(np.unique(np.geomspace(30, N, 34).astype(int)).tolist() + [N])); seq = ns + [N] * 14
    fig, ax = plt.subplots(figsize=(9, 4.8)); fig.subplots_adjust(left=.09, right=.97, top=.86, bottom=.13)
    ctr = (bins[:-1] + bins[1:]) / 2; neg = ctr < 0
    barsN = ax.bar(ctr[neg], np.zeros(neg.sum()), width=1, color=RED, alpha=.85); barsP = ax.bar(ctr[~neg], np.zeros((~neg).sum()), width=1, color=BLUE, alpha=.85)
    ax.axvline(0, color=NAVY, lw=1.2); ax.set_xlim(-32, 44); ax.set_ylim(0, ymax); ax.set_xlabel("VAN (M MAD)"); ax.set_ylabel("Nombre de simulations")
    tit = fig.suptitle("", fontsize=13, fontweight="bold", color=NAVY, x=.09, ha="left", y=.97)
    tx = ax.text(.985, .94, "", transform=ax.transAxes, ha="right", va="top", fontsize=11, color=NAVY, bbox=dict(boxstyle="round,pad=.4", fc="#F1F5F9", ec="#CBD5E1"))

    def upd(i):
        n = seq[i]; h, _ = np.histogram(npv[:n], bins)
        for b, v in zip(barsN, h[neg]): b.set_height(v)
        for b, v in zip(barsP, h[~neg]): b.set_height(v)
        tit.set_text(f"Monte Carlo : {n:,} tirages".replace(",", " ")); x = npv[:n]
        tx.set_text(f"P(VAN < 0) = {fr((x<0).mean()*100)} %\nVAN moyenne = {fr(x.mean())} M\nP10 = {fr(np.percentile(x,10))} M   P90 = {fr(np.percentile(x,90))} M")
    save(fig, upd, [len(seq) - 1] * INTRO + list(range(len(seq))), "monte_carlo_convergence.gif")


# ---------------------------------------------------------------- 3. VAN cumulée des 3 scénarios
def scen_gif():
    cols = {"Pessimiste": RED, "Central": BLUE, "Optimiste": GREEN}; data = {}
    for s in cols:
        d = R["cf"][s]; t = np.where(d.kind == "capex", d.period.str[1:].astype(float) / 12, 1.5 + d.period.str[1:].astype(float))
        data[s] = (np.r_[0, t], np.r_[0, d.cum_pv.values / 1e6])
    T = data["Central"][0]; sub = 5; grid = np.linspace(0, T.max(), (len(T) - 1) * sub + 1); seq = list(range(len(grid))) + [len(grid) - 1] * 16
    fig, ax = plt.subplots(figsize=(9, 4.8)); fig.subplots_adjust(left=.09, right=.80, top=.86, bottom=.13)
    ax.axhline(0, color=NAVY, lw=1.2); ax.axvline(1.5, color=GREY, ls=":", lw=1.2); ax.text(1.62, 36, "mise en service", color=GREY, fontsize=9)
    ax.set_xlim(0, 11.6); ax.set_ylim(-95, 45); ax.set_xlabel("Années depuis le démarrage"); ax.set_ylabel("Flux cumulés actualisés (M MAD)")
    lines = {}; tags = {}
    for s, col in cols.items():
        lines[s], = ax.plot([], [], color=col, lw=2.8, label=s); tags[s] = ax.text(11.75, 0, "", color=col, fontsize=10, fontweight="bold", va="center", clip_on=False)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    tit = fig.suptitle("Création de valeur : VAN cumulée selon le scénario", fontsize=13, fontweight="bold", color=NAVY, x=.09, ha="left", y=.97)

    def upd(i):
        k = seq[i]; tg = grid[k]
        for s in cols:
            x, y = data[s]; xs = grid[:k + 1]; ys = np.interp(xs, x, y); lines[s].set_data(xs, ys)
            tags[s].set_position((tg + .12, ys[-1])); tags[s].set_text(f"{fr(ys[-1])} M" if k == len(grid) - 1 else "")
    save(fig, upd, [len(seq) - 1] * INTRO + list(range(len(seq))), "van_scenarios.gif")


# ---------------------------------------------------------------- 4. tornado
def tornado_gif():
    t = R["tornado"].copy(); base = t.base.iloc[0] / 1e6; t = t.iloc[::-1].reset_index(drop=True)
    lo = (t.npv_low.values / 1e6 - base); hi = (t.npv_high.values / 1e6 - base); lab = [v.replace(" (+3 / −1 mois)", "") for v in t.variable]
    steps = 22; seq = [k / steps for k in range(steps + 1)] + [1] * 16
    fig, ax = plt.subplots(figsize=(9, 4.8)); fig.subplots_adjust(left=.30, right=.96, top=.86, bottom=.13)
    y = np.arange(len(t)); bl = ax.barh(y, np.zeros(len(t)), left=base, color=RED, height=.62); bh = ax.barh(y, np.zeros(len(t)), left=base, color=GREEN, height=.62)
    ax.axvline(base, color=NAVY, lw=1.4); ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=9); ax.set_xlim(base - 26, base + 30); ax.grid(axis="y", visible=False)
    ax.set_xlabel("VAN (M MAD)"); ax.text(base + .5, len(t) - .45, f"VAN centrale {fr(base,2)} M", color=NAVY, fontsize=9)
    fig.suptitle("Sensibilité de la VAN : une variable à la fois", fontsize=13, fontweight="bold", color=NAVY, x=.04, ha="left", y=.97)
    tl = [ax.text(0, k, "", fontsize=8.5, va="center") for k in range(len(t))]; th = [ax.text(0, k, "", fontsize=8.5, va="center") for k in range(len(t))]

    def upd(i):
        f = seq[i]
        for k in range(len(t)):
            a, b = lo[k] * f, hi[k] * f; bl[k].set_width(a); bh[k].set_width(b)
            tl[k].set_position((base + min(a, 0) - .4, k)); tl[k].set_ha("right"); tl[k].set_text(f"{fr(base+lo[k],1)}" if f == 1 else "")
            th[k].set_position((base + max(b, 0) + .4, k)); th[k].set_text(f"{fr(base+hi[k],1)}" if f == 1 else "")
    save(fig, upd, [len(seq) - 1] * INTRO + list(range(len(seq))), "tornado_sensibilite.gif")


if __name__ == "__main__":
    for fn in (evm_gif, mc_gif, scen_gif, tornado_gif): fn()
