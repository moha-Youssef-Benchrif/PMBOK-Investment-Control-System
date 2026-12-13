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


# ---------------------------------------------------------------- 5. tableau de bord mensuel (mois 1 → 9)
def dashboard_gif():
    from matplotlib.patches import FancyBboxPatch
    c = R["curves"]; m = c.month.values; M9 = 9; BAC = R["evm"]["BAC"] / 1e6
    pv = c.pv.values / 1e6; ev = c.ev.values / 1e6; ac = c.ac.values / 1e6; cpi_m = c.cpi.values; spi_m = c.spi.values
    from models.rules import T as THR; WARN, CRIT = float(THR["cpi_warn"]), float(THR["cpi_crit"])      # seuils CPI/SPI des règles d'alerte (AL01, AL02)
    col_of = lambda v: GREEN if v >= WARN else (ORANGE if v >= CRIT else RED)
    grid = np.linspace(1, M9, (M9 - 1) * 3 + 1); seq = list(range(len(grid))) + [len(grid) - 1] * 12
    f = lambda arr, t: float(np.interp(t, m, arr))
    fig = plt.figure(figsize=(11, 6.0)); gs = fig.add_gridspec(2, 3, width_ratios=[1.2, 1.1, .8], left=.06, right=.98, top=.85, bottom=.10, hspace=.6, wspace=.34)
    a1 = fig.add_subplot(gs[0, 0]); a2 = fig.add_subplot(gs[0, 1]); a3 = fig.add_subplot(gs[1, 0:2]); a4 = fig.add_subplot(gs[:, 2]); a4.axis("off")
    a1.plot(m, pv, color=GREY, ls="--", lw=1.4, label="PV"); a1.set_xlim(0, 18); a1.set_ylim(0, 85); a1.set_title("Courbes en S (M MAD)", fontsize=10, color=NAVY, loc="left"); a1.set_xticks(range(0, 19, 3))
    l_ev, = a1.plot([], [], color=BLUE, lw=2.4, label="EV"); l_ac, = a1.plot([], [], color=ORANGE, lw=2.4, label="AC"); a1.legend(frameon=False, fontsize=8, loc="upper left")
    a2.axhline(WARN, color=ORANGE, ls="--", lw=1); a2.axhline(CRIT, color=RED, ls=":", lw=1.2); a2.text(.2, WARN + .002, f"attention {fr(WARN,2)}", fontsize=7.5, color=ORANGE); a2.text(.2, CRIT + .002, f"critique {fr(CRIT,2)}", fontsize=7.5, color=RED)
    a2.set_xlim(0, 9.6); a2.set_ylim(.86, 1.03); a2.set_title("CPI et SPI mensuels", fontsize=10, color=NAVY, loc="left")
    l_cpi, = a2.plot([], [], color=BLUE, lw=2.2, label="CPI"); l_spi, = a2.plot([], [], color=CYAN, lw=2.2, label="SPI"); a2.legend(frameon=False, fontsize=8, loc="lower right")
    cv = (ev - ac)[:M9 + 1]; sv = (ev - pv)[:M9 + 1]
    a3.axhline(0, color=NAVY, lw=1); a3.set_xlim(.4, 9.6); a3.set_ylim(min(cv.min(), sv.min()) * 1.35, 1.0); a3.set_xticks(range(1, 10)); a3.set_title("Écarts cumulés (M MAD) : coût CV = EV − AC, délai SV = EV − PV", fontsize=10, color=NAVY, loc="left")
    b_cv = a3.bar(range(1, 10), np.zeros(9), width=.38, align="edge", color=BLUE, label="CV (coût)"); b_sv = a3.bar(np.arange(1, 10) - .38, np.zeros(9), width=.38, align="edge", color=CYAN, label="SV (délai)"); a3.legend(frameon=False, fontsize=8, loc="lower left"); a3.set_xlabel("Mois")
    tiles = []; names = ["CPI", "SPI", "Avancement réel", "Budget consommé"]
    for k, nm in enumerate(names):
        y0 = .76 - k * .25; a4.add_patch(FancyBboxPatch((0, y0), 1, .21, boxstyle="round,pad=0.01,rounding_size=0.03", fc="#F8FAFC", ec="#CBD5E1", transform=a4.transAxes))
        bar = a4.add_patch(FancyBboxPatch((0, y0), .045, .21, boxstyle="round,pad=0,rounding_size=0.02", fc=GREY, ec="none", transform=a4.transAxes))
        a4.text(.09, y0 + .15, nm, transform=a4.transAxes, fontsize=9, color=GREY); tv = a4.text(.09, y0 + .04, "", transform=a4.transAxes, fontsize=19, fontweight="bold", color=NAVY); tiles.append((bar, tv))
    tit = fig.suptitle("", fontsize=13, fontweight="bold", color=NAVY, x=.06, ha="left", y=.97)

    def upd(i):
        t = grid[seq[i]]; tt = np.r_[m[(m >= 1) & (m <= t)], t] if t not in m else m[(m >= 1) & (m <= t)]; xs = np.linspace(0, t, int(t * 4) + 1)
        l_ev.set_data(xs, [f(ev, x) for x in xs]); l_ac.set_data(xs, [f(ac, x) for x in xs])
        xm = np.linspace(1, t, int((t - 1) * 4) + 1); l_cpi.set_data(xm, [f(cpi_m, x) for x in xm]); l_spi.set_data(xm, [f(spi_m, x) for x in xm])
        for k in range(9):
            fr_ = np.clip(t - (k + 1) + 1, 0, 1); b_cv[k].set_height(cv[k + 1] * fr_); b_sv[k].set_height(sv[k + 1] * fr_)
        cp, sp = f(cpi_m, t), f(spi_m, t); vals = [(f"{fr(cp,2)}", col_of(cp)), (f"{fr(sp,2)}", col_of(sp)), (f"{fr(f(ev,t)/BAC*100,1)} %", BLUE), (f"{fr(f(ac,t)/BAC*100,1)} %", BLUE)]
        for (bar, tv), (txt, col) in zip(tiles, vals): tv.set_text(txt); bar.set_facecolor(col)
        tit.set_text(f"Tableau de bord mensuel – mois {t:.1f}".replace(".", ","))
    save(fig, upd, [len(seq) - 1] * INTRO + list(range(len(seq))), "dashboard_mensuel.gif")


# ---------------------------------------------------------------- 6. chemin critique (Gantt qui se construit)
def gantt_gif():
    a = R["acts"].sort_values(["ES", "id"]).reset_index(drop=True); n = len(a); T = float(a.EF.max()); crit = a.critical.values.astype(bool)
    fig, ax = plt.subplots(figsize=(9.5, 6.4)); fig.subplots_adjust(left=.07, right=.97, top=.89, bottom=.09)
    ax.set_xlim(0, T + 2); ax.set_ylim(n - .4, -.9); ax.set_yticks(range(n)); ax.set_yticklabels(a.id, fontsize=6.5); ax.set_xlabel("Semaines depuis le démarrage"); ax.grid(axis="y", visible=False)
    base_c = "#93C5FD"; bars = ax.barh(range(n), np.zeros(n), left=a.ES.values, height=.7, color=base_c)
    cnt = ax.text(.985, .95, "", transform=ax.transAxes, ha="right", fontsize=11, color=NAVY, bbox=dict(boxstyle="round,pad=.4", fc="#F1F5F9", ec="#CBD5E1"))
    fig.suptitle("Échéancier de référence : 40 activités, chemin critique", fontsize=13, fontweight="bold", color=NAVY, x=.07, ha="left", y=.97)
    phases = a.phase.str.extract(r"^(\d)")[0].astype(int).values
    seq = list(range(n)) + [n - 1] * 3 + list(range(n, n + int(crit.sum()))) + [n + int(crit.sum()) - 1] * 12; ci = np.flatnonzero(crit)

    def upd(i):
        k = seq[i]
        for j in range(n):
            if j <= min(k, n - 1): bars[j].set_width(a.dur.values[j])
        if k >= n:
            for q, j in enumerate(ci):
                if q <= k - n: bars[j].set_color(RED)
            nc = min(k - n + 1, len(ci)); cnt.set_text(f"{nc} activités critiques sur {int(crit.sum())}  ·  durée {fr(T,0)} semaines")
        else: cnt.set_text(f"{min(k,n-1)+1} / {n} activités")
    save(fig, upd, [len(seq) - 1] * INTRO + list(range(len(seq))), "chemin_critique.gif")


# ---------------------------------------------------------------- 7. matrice des risques : avant → après réponse
def risk_gif():
    r = R["risks"].copy(); LV = {"Critique": RED, "Majeur": ORANGE, "Modéré": "#FACC15", "Faible": GREEN}
    sc = pd.concat([r[["score", "level"]].rename(columns={"score": "s", "level": "l"}), r[["score_res", "level_res"]].rename(columns={"score_res": "s", "level_res": "l"})])
    lo = {l: sc[sc.l == l].s.min() for l in LV}; order = sorted(lo, key=lo.get, reverse=True)
    cell_level = lambda s: next(l for l in order if s >= lo[l]) if s >= min(lo.values()) else "Faible"
    def place(pcol):
        pos = {}; groups = {}
        for _, x in r.iterrows(): groups.setdefault((int(x.I_score), int(x[pcol])), []).append(x.id)
        for (ii, pp), ids in groups.items():
            for q, rid in enumerate(ids): pos[rid] = (ii + (-.3 + .3 * (q % 3)), pp + (.28 - .2 * (q // 3 % 3)))
        return pos
    p0, p1 = place("P_score"), place("P_score_res")
    fig, ax = plt.subplots(figsize=(7.6, 6.4)); fig.subplots_adjust(left=.1, right=.95, top=.86, bottom=.1)
    for ii in range(1, 6):
        for pp in range(1, 6):
            ax.add_patch(plt.Rectangle((ii - .5, pp - .5), 1, 1, fc=LV[cell_level(ii * pp)], alpha=.22, ec="white", lw=2))
    ax.set_xlim(.5, 5.5); ax.set_ylim(.5, 5.5); ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6)); ax.set_xlabel("Impact (1–5)"); ax.set_ylabel("Probabilité (1–5)"); ax.grid(False)
    ids = list(r.id); dots = ax.scatter([p0[i][0] for i in ids], [p0[i][1] for i in ids], s=210, c=[LV[l] for l in r.level], ec="white", lw=1.2, zorder=3)
    txt = [ax.text(*p0[i], i[1:], ha="center", va="center", fontsize=6.5, color="white", fontweight="bold", zorder=4) for i in ids]
    cnt = ax.text(.5, 1.045, "", transform=ax.transAxes, ha="center", fontsize=12, fontweight="bold", color=NAVY)
    fig.suptitle("Matrice des risques : avant → après les réponses", fontsize=13, fontweight="bold", color=NAVY, x=.1, ha="left", y=.97)
    steps = 24; seq = [0] * 4 + [k / steps for k in range(steps + 1)] + [1] * 14; n0 = int((r.level == "Critique").sum()); n1 = int((r.level_res == "Critique").sum())
    ease = lambda u: u * u * (3 - 2 * u)
    def upd(i):
        u = ease(seq[i]); xy = np.array([[p0[k][0] + (p1[k][0] - p0[k][0]) * u, p0[k][1] + (p1[k][1] - p0[k][1]) * u] for k in ids]); dots.set_offsets(xy)
        dots.set_color([LV[(r.level_res if u > .5 else r.level).iloc[j]] for j in range(len(ids))])
        for t_, (x, y) in zip(txt, xy): t_.set_position((x, y))
        cnt.set_text(f"Risques critiques : {n1 if u > .5 else n0}" + ("  (après réponses)" if u > .5 else "  (avant réponses)"))
    save(fig, upd, [len(seq) - 1] * INTRO + list(range(len(seq))), "risques_avant_apres.gif")


FUNCS = {"evm": evm_gif, "mc": mc_gif, "scen": scen_gif, "tornado": tornado_gif, "dashboard": dashboard_gif, "gantt": gantt_gif, "risk": risk_gif}

if __name__ == "__main__":
    for k in (sys.argv[2].split(",") if len(sys.argv) > 2 else FUNCS): FUNCS[k]()   # ex. : python make_gifs.py sortie dashboard,gantt
