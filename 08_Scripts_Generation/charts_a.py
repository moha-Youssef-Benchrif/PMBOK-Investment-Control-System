from viz_common import *
from models.config import *
from models import dataset as ds, evm as evmod
from matplotlib.patches import Rectangle, Polygon, FancyBboxPatch


def weekly_pv(R):
    d = R["acts"]; w = np.arange(0, 79)
    return w, np.array([(d.budget * evmod.clip01((t - d.ES) / d.dur)).sum() for t in w])


def forecast_curve(R, T_fc=None):
    """Courbe de coût cumulé prévue après M9 : reste à faire (EAC − AC) réparti selon le profil planifié, étiré sur la fin prévue."""
    w, pv = weekly_pv(R); ev = R["evm"]; t0 = PROJECT["status_week"]; Tfc = T_fc or R["state"]["T_forecast"]
    ts = np.arange(t0, int(np.ceil(Tfc)) + 1)
    teff = t0 + (ts - t0) * (78 - t0) / (Tfc - t0)
    f = (np.interp(teff, w, pv) - np.interp(t0, w, pv)) / (pv[-1] - np.interp(t0, w, pv))
    return ts, ev["AC"] + (ev["EAC_selected"] - ev["AC"]) * np.clip(f, 0, 1)


def c_scurve(R):
    c = R["curves"]; ev = R["evm"]; fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.plot(c.month, c.pv / 1e6, color=BLUE, lw=2.4, label="PV – valeur planifiée (baseline)")
    ax.plot(c.month, c.ev / 1e6, color=GREEN, lw=2.4, label="EV – valeur acquise")
    ax.plot(c.month, c.ac / 1e6, color=ORANGE, lw=2.4, label="AC – coût réel")
    ts, fc = forecast_curve(R); ax.plot(ts / WEEKS_PER_MONTH, fc / 1e6, color=ORANGE, lw=2, ls="--", label=f"Prévision EAC ({fr(ev['EAC_selected']/1e6)} M)")
    for y, lab, col in [(PMB, f"BAC {fr(PMB/1e6,0)} M", NAVY), (COST_BASELINE, f"Baseline avec contingence {fr(COST_BASELINE/1e6,0)} M", GREY), (FUNDING, f"Enveloppe de financement {fr(FUNDING/1e6,0)} M", RED)]:
        ax.axhline(y / 1e6, color=col, lw=.9, ls=":"); ax.text(0.2 if y < FUNDING else 12.5, y / 1e6 + (-3.2 if y == COST_BASELINE else .8), lab, color=col, fontsize=8)
    ax.axvline(PROJECT["status_month"], color=GREY, lw=1, ls="--"); ax.text(PROJECT["status_month"] + .1, 4, "Date d'état (M9)", color=GREY, fontsize=8)
    ax.set_xlabel("Mois depuis le démarrage"); ax.set_ylabel("Coût cumulé (M MAD)"); ax.set_title("Courbes en S : PV, EV, AC et prévision à terminaison"); ax.legend(loc="center right", fontsize=8.5)
    ax.set_xlim(0, 20.5); ax.set_ylim(0, 95)
    save(fig, "c10_courbes_en_S", "Courbes en S : PV, EV, AC et prévision", "M MAD cumulés par mois", "PV bleu, EV vert, AC orange, prévision pointillée",
         f"À M9 : PV = {fr(ev['PV']/1e6)} M, EV = {fr(ev['EV']/1e6)} M, AC = {fr(ev['AC']/1e6)} M MAD ; CPI = {fr(ev['CPI'],3)} et SPI = {fr(ev['SPI'],3)} : le projet dépense plus et avance moins que prévu. La prévision ascendante atteint {fr(ev['EAC_selected']/1e6)} M MAD, soit {fr(-ev['VAC_selected']/1e6)} M de plus que le BAC mais sous la baseline avec contingence.",
         "Maintenir un reporting mensuel ; déclencher le plan correctif si l'EAC dépasse 88 M MAD ; ne pas consommer la réserve de management sans accord du sponsor.")


def c_cpi_spi(R):
    c = R["curves"].dropna(subset=["ev"]); c = c[c.month > 0]; fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(c.month, c.cpi, marker="o", color=ORANGE, lw=2.2, label="CPI = EV / AC"); ax.plot(c.month, c.spi, marker="s", color=BLUE, lw=2.2, label="SPI = EV / PV")
    ax.axhline(1, color=GREY, lw=1); ax.axhline(THRESHOLDS["cpi_warn"], color=ORANGE, ls=":", lw=1); ax.axhline(THRESHOLDS["cpi_crit"], color=RED, ls=":", lw=1)
    ax.text(.55, THRESHOLDS["cpi_warn"] + .004, "seuil d'attention 0,95", fontsize=8, color=ORANGE); ax.text(.55, THRESHOLDS["cpi_crit"] + .004, "seuil critique 0,90", fontsize=8, color=RED)
    ax.set_xlabel("Mois"); ax.set_ylabel("Indice (sans unité)"); ax.set_title("Évolution mensuelle du CPI et du SPI"); ax.legend(); ax.set_ylim(0.82, 1.06)
    last = c.iloc[-1]
    save(fig, "c12_CPI_SPI", "Courbes CPI et SPI", "indice sans unité", "orange = CPI, bleu = SPI, pointillés = seuils",
         f"Le SPI décroche dès le milieu de la phase terrassement (retard de permis et purges de sol) et atteint {fr(last.spi,3)} à M9 ; le CPI se dégrade ({fr(last.cpi,3)}), signe que le surcoût est lié au sol et à l'acier plus qu'à la productivité.",
         "Traiter d'abord le SPI (fast tracking du chemin critique) puis consolider le CPI par renégociation des lots à venir.")


def c_waterfall(R):
    d = R["acts"]; cats = ["ETU", "GO", "SO", "EQP"]; var = []
    for c in cats:
        m = d.cat == c; eac = d[m].ac.sum() + d[m].etc_fc.sum(); var.append(eac - d[m].budget.sum())
    labels = ["BAC"] + [{"ETU": "Études & PM", "GO": "Gros œuvre", "SO": "Second œuvre", "EQP": "Équipements"}[c] for c in cats] + ["EAC"]
    fig, ax = plt.subplots(figsize=(9.4, 4.8)); cum = PMB; ax.bar(0, PMB / 1e6, color=NAVY)
    ax.text(0, PMB / 1e6 + .15, fr(PMB / 1e6), ha="center", fontsize=9)
    for i, v in enumerate(var, 1):
        ax.bar(i, v / 1e6, bottom=cum / 1e6, color=RED if v > 0 else GREEN); ax.text(i, (cum + max(v, 0)) / 1e6 + .1, ("+" if v > 0 else "") + fr(v / 1e6, 2), ha="center", fontsize=9); cum += v
    ax.bar(len(var) + 1, cum / 1e6, color=BLUE); ax.text(len(var) + 1, cum / 1e6 + .15, fr(cum / 1e6), ha="center", fontsize=9)
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, fontsize=8.5); ax.set_ylim(78, 84.5); ax.set_ylabel("M MAD (axe tronqué)"); ax.set_title("Waterfall des écarts budgétaires à terminaison (EAC − BAC)")
    big = labels[1 + int(np.argmax(var))]
    save(fig, "c11_waterfall_ecarts", "Waterfall des écarts budgétaires", "M MAD (axe tronqué à 78)", "rouge = dépassement, vert = économie",
         f"L'EAC ré-estimé ({fr(cum/1e6)} M) dépasse le BAC de {fr((cum-PMB)/1e6,2)} M MAD ; le poste le plus dérivé est « {big} » ({fr(max(var)/1e6,2)} M), à relier au sol (B03) et à l'acier (C01).",
         "Cibler la renégociation et la maîtrise sur le poste dominant ; consommer la contingence uniquement via le registre des changements.")
    return var


def c_cashflows(R):
    df = R["cf"]["Central"]; op = df[df.kind == "op"]; cap = df[df.kind == "capex"]; fig, ax = plt.subplots(figsize=(10, 5))
    capy = cap.fcf.sum(); ax.bar(["Construction\n(M1–M18)"], [capy / 1e6], color=RED, label="Décaissement CAPEX")
    ax.bar(op.period, op.fcf / 1e6, color=[GREEN] * (len(op) - 1) + [TURQ], label="Free Cash Flow d'exploitation")
    cum = np.concatenate([[capy], capy + op.fcf.cumsum()]) / 1e6; ax2 = ax.twinx(); ax2.plot(range(len(cum)), cum, color=NAVY, marker="o", lw=2, label="Cumul non actualisé"); ax2.axhline(0, color=GREY, lw=.8); ax2.set_ylabel("Cumul (M MAD)"); ax2.grid(False)
    ax.set_ylabel("Flux (M MAD)"); ax.set_title("Cash-flows du scénario central (Y10 inclut valeur résiduelle et BFR)")
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.5)
    i = R["ind"]["Central"]
    save(fig, "c26_cash_flows", "Cash-flows prévisionnels", "M MAD", "rouge = CAPEX, vert = FCF, turquoise = FCF Y10 avec valeur résiduelle, ligne = cumul",
         f"Le projet décaisse {fr(-capy/1e6)} M MAD puis génère un FCF de {fr(op.fcf.iloc[0]/1e6)} M (Y1) à {fr(op.fcf.iloc[3]/1e6)} M MAD (Y4) ; le cumul devient positif {fr(i['payback'],1)} ans après la mise en service. L'année 10 pèse fortement via la valeur résiduelle ({pct(float(op.terminal.iloc[-1]/op.fcf.iloc[-1]),0)} du flux).",
         "Vérifier la valeur résiduelle par une expertise immobilière : elle porte une part déterminante de la VAN.")


def c_npv_rate(R):
    t = R["npv_rate"]; i = R["ind"]["Central"]; fig, ax = plt.subplots(figsize=(8.6, 4.8))
    ax.plot(t.rate * 100, t.npv / 1e6, color=BLUE, lw=2.4); ax.axhline(0, color=GREY, lw=1)
    ax.scatter([i["irr"] * 100], [0], color=RED, zorder=5); ax.annotate(f"TRI = {pct(i['irr'])}", (i["irr"] * 100, 0), (i["irr"] * 100 + .5, 12), color=RED, fontsize=9, arrowprops=dict(arrowstyle="-", color=RED))
    ax.scatter([i["wacc"] * 100], [i["npv"] / 1e6], color=NAVY, zorder=5); ax.annotate(f"WACC = {pct(i['wacc'])}\nVAN = {fr(i['npv']/1e6,2)} M", (i["wacc"] * 100, i["npv"] / 1e6), (i["wacc"] * 100 + 1.4, i["npv"] / 1e6 + 28), fontsize=9, arrowprops=dict(arrowstyle="-", color=NAVY))
    ax.set_xlabel("Taux d'actualisation (%)"); ax.set_ylabel("VAN (M MAD)"); ax.set_title("Profil de VAN en fonction du taux d'actualisation")
    save(fig, "c27_VAN_taux", "Courbe de VAN selon le taux d'actualisation", "M MAD vs %", "point rouge = TRI, point noir = VAN au WACC",
         f"La VAN s'annule au TRI de {pct(i['irr'])}, proche du WACC de {pct(i['wacc'])} : la marge de sécurité n'est que de {fr((i['irr']-i['wacc'])*100,1)} point de taux.",
         "Ne pas valider l'investissement sans plan de réduction du risque de marché : un choc d'environ +1,6 point de WACC annule la VAN.")


def c_tornado(R):
    t = R["tornado"].iloc[::-1].reset_index(drop=True); base = t.base.iloc[0] / 1e6; fig, ax = plt.subplots(figsize=(10, 5))
    for k, r in t.iterrows():
        lo, hi = r.npv_low / 1e6, r.npv_high / 1e6
        ax.barh(k, lo - base, left=base, color=RED, height=.6); ax.barh(k, hi - base, left=base, color=GREEN, height=.6)
        ax.text(min(lo, hi) - .4, k, f"{fr(lo,1)} ({r.low_label})", ha="right", va="center", fontsize=8); ax.text(max(lo, hi) + .4, k, f"{fr(hi,1)} ({r.high_label})", va="center", fontsize=8)
    ax.axvline(base, color=NAVY, lw=1.4); ax.set_yticks(range(len(t))); ax.set_yticklabels(t.variable, fontsize=9); ax.set_xlabel("VAN (M MAD)"); ax.set_title(f"Tornado Chart – sensibilité de la VAN (cas central : {fr(base,2)} M MAD)")
    ax.set_xlim(base - 24, base + 24); ax.grid(axis="y", visible=False)
    top = R["tornado"].iloc[0]
    save(fig, "c14_tornado", "Tornado Chart de la VAN", "M MAD", "rouge = effet défavorable, vert = effet favorable",
         f"Le prix de vente domine (amplitude {fr(top.swing/1e6,1)} M MAD), devant le volume et les coûts d'exploitation ; le CAPEX et le WACC viennent ensuite. Le retard de mise en service a l'effet isolé le plus faible (amplitude {fr(R['tornado'].iloc[-1].swing/1e6,1)} M MAD) ; il compte surtout en cumul avec les autres chocs (scénario combiné sévère).",
         "Sécuriser les prix et l'occupation (baux longue durée indexés) avant de chercher des économies de CAPEX.")


def c_mc_hist(R):
    df = R["mc_df"]; s = R["mc"]; fig, ax = plt.subplots(figsize=(10, 5))
    n, bins, patches = ax.hist(df.npv / 1e6, bins=60, color=BLUE, alpha=.85)
    for p, b in zip(patches, bins):
        if b < 0: p.set_facecolor(RED)
    for k, col in (("P10", ORANGE), ("P50", NAVY), ("P90", GREEN)):
        ax.axvline(s["npv"][k] / 1e6, color=col, ls="--", lw=1.5); ax.text(s["npv"][k] / 1e6 + .3, n.max() * (.93 if k != "P50" else .85), f"{k} = {fr(s['npv'][k]/1e6,1)}", color=col, fontsize=9)
    ax.axvline(0, color=RED, lw=1.5); ax.set_xlabel("VAN (M MAD)"); ax.set_ylabel("Fréquence (sur 10 000 simulations)"); ax.set_title("Distribution Monte Carlo de la VAN (10 000 itérations, graine 20260105)")
    save(fig, "c15_histogramme_MC_VAN", "Histogramme Monte Carlo de la VAN", "M MAD ; fréquence", "rouge = VAN négative",
         f"VAN moyenne {fr(s['npv']['mean']/1e6,2)} M, médiane {fr(s['npv']['median']/1e6,2)} M ; P10 = {fr(s['npv']['P10']/1e6,1)} M et P90 = {fr(s['npv']['P90']/1e6,1)} M MAD. Probabilité de VAN négative : {pct(s['p_npv_neg'])}.",
         "La décision d'investir doit s'appuyer sur la distribution et non sur la seule VAN centrale ; fixer un seuil de P(VAN<0) acceptable par le CODIR (ex. ≤ 30 %).")


def c_mc_cdf(R):
    df = R["mc_df"]; s = R["mc"]; fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
    x = np.sort(df.npv.values) / 1e6; y = np.arange(1, len(x) + 1) / len(x); axs[0].plot(x, y, color=BLUE, lw=2); axs[0].axvline(0, color=RED); axs[0].axhline(s["p_npv_neg"], color=RED, ls=":")
    axs[0].text(x.min(), s["p_npv_neg"] + .02, f"P(VAN<0) = {pct(s['p_npv_neg'])}", color=RED, fontsize=9); axs[0].set_xlabel("VAN (M MAD)"); axs[0].set_ylabel("Probabilité cumulée"); axs[0].set_title("Courbe cumulative – VAN")
    x = np.sort(df.final_cost.values) / 1e6; axs[1].plot(x, y, color=ORANGE, lw=2)
    for v, lab, col in [(PMB, "BAC", NAVY), (COST_BASELINE, "Baseline", GREY), (FUNDING, "Financement", RED)]:
        axs[1].axvline(v / 1e6, color=col, ls="--"); axs[1].text(v / 1e6 + .1, .05, lab, rotation=90, color=col, fontsize=8)
    axs[1].set_xlabel("Coût final (M MAD)"); axs[1].set_title("Courbe cumulative – coût final"); fig.suptitle("Courbes de distribution cumulative (risque d'investissement et de dépassement)", fontweight="bold", color=NAVY)
    save(fig, "c16_courbes_cumulatives", "Courbes de distribution cumulative", "probabilité vs M MAD", "rouge = seuils critiques",
         f"P(coût final > baseline 88 M) = {pct(s['p_cost_gt_baseline'])} ; P(> financement 90 M) = {pct(s['p_cost_gt_funding'])}. Le P80 du coût final est {fr(s['final_cost']['P80']/1e6,1)} M MAD.",
         f"Budgéter le reste à faire à {fr(max(s['final_cost']['P80']-R['evm']['AC'],0)/1e6,1)} M MAD (coût final P80 de {fr(s['final_cost']['P80']/1e6,1)} M moins {fr(R['evm']['AC']/1e6,1)} M déjà dépensés) ; la contingence P80 correspondante est de {fr(max(s['final_cost']['P80']-PMB,0)/1e6,1)} M MAD au-dessus du BAC.")


def c_fan(R):
    df = R["mc_df"].iloc[:4000]; w, pv = weekly_pv(R); t0 = PROJECT["status_week"]; ts = np.arange(t0, 118); AC9 = R["evm"]["AC"]
    base = np.interp(t0, w, pv)
    Tm = np.maximum(df.finish_weeks.values, t0 + 1)[:, None]; teff = t0 + (ts[None, :] - t0) * (78 - t0) / (Tm - t0)
    f = np.clip((np.interp(teff, w, pv) - base) / (pv[-1] - base), 0, 1); cum = AC9 + (df.final_cost.values[:, None] - AC9) * f
    P = {p: np.percentile(cum, p, axis=0) / 1e6 for p in (5, 10, 25, 50, 75, 90, 95)}
    fig, ax = plt.subplots(figsize=(10, 5)); m = ts / WEEKS_PER_MONTH
    ax.fill_between(m, P[5], P[95], color=BLUE, alpha=.15, label="P5–P95"); ax.fill_between(m, P[10], P[90], color=BLUE, alpha=.25, label="P10–P90"); ax.fill_between(m, P[25], P[75], color=BLUE, alpha=.4, label="P25–P75"); ax.plot(m, P[50], color=NAVY, lw=2, label="Médiane")
    c = R["curves"].dropna(subset=["ac"]); ax.plot(c.month, c.ac / 1e6, color=ORANGE, lw=2.4, label="AC réel"); ax.plot(c.month, c.pv / 1e6, color=GREEN, lw=1.5, ls="--", label="PV baseline")
    ax.axhline(COST_BASELINE / 1e6, color=RED, ls=":"); ax.text(10, COST_BASELINE / 1e6 + .6, "Baseline 88 M", color=RED, fontsize=8)
    ax.set_xlim(0, 27); ax.set_ylim(0, 100); ax.set_xlabel("Mois"); ax.set_ylabel("Coût cumulé (M MAD)"); ax.set_title("Fan Chart – coût cumulé prévisionnel (Monte Carlo conditionné à M9)"); ax.legend(loc="upper left", fontsize=8.5)
    save(fig, "c28_fan_chart", "Fan Chart du coût cumulé", "M MAD par mois", "bandes de percentiles P5–P95 autour de la médiane",
         f"L'incertitude s'élargit après M9 : à terminaison, l'intervalle P10–P90 va de {fr(R['mc']['final_cost']['P10']/1e6,1)} à {fr(R['mc']['final_cost']['P90']/1e6,1)} M MAD et la fin de chantier de {fr(R['mc']['finish_weeks']['P10']/WEEKS_PER_MONTH,1)} à {fr(R['mc']['finish_weeks']['P90']/WEEKS_PER_MONTH,1)} mois.",
         "Actualiser le fan chart chaque mois ; l'élargissement de l'éventail est un signal d'alerte avant la dérive du CPI.")


def c_box(R):
    df = R["mc_df"].copy(); df["cls"] = pd.cut(df.delay_months, [-1, 2, 4, 6, 99], labels=["< 2 mois", "2–4 mois", "4–6 mois", "> 6 mois"])
    groups = [df[df.cls == c].npv / 1e6 for c in df.cls.cat.categories]; fig, ax = plt.subplots(figsize=(8.6, 4.8))
    bp = ax.boxplot(groups, tick_labels=[f"{c}\n(n={len(g)})" for c, g in zip(df.cls.cat.categories, groups)], patch_artist=True, showfliers=False)
    for p, col in zip(bp["boxes"], [GREEN, TURQ, ORANGE, RED]): p.set_facecolor(col); p.set_alpha(.7)
    ax.axhline(0, color=RED, lw=1); ax.set_ylabel("VAN (M MAD)"); ax.set_xlabel("Retard de mise en service simulé"); ax.set_title("Box plot de la VAN selon le retard de livraison")
    med = [g.median() for g in groups]; dm = df.groupby("cls", observed=True).delay_months.mean()
    save(fig, "c29_boxplot_retard", "Box plot de la VAN par classe de retard", "M MAD", "boîtes : quartiles, moustaches : 1,5 IQR (sans valeurs extrêmes)",
         f"La VAN médiane passe de {fr(med[0],1)} M MAD (retard < 2 mois) à {fr(med[-1],1)} M MAD (retard > 6 mois) : chaque mois de retard supplémentaire coûte environ {fr((med[0]-med[-1])/(dm.iloc[-1]-dm.iloc[0]),2)} M MAD de VAN (effets de retard et de surcoût corrélés).",
         "Protéger la date de mise en service : pénalités de retard contractuelles et pilotage serré du chemin critique.")


def c_riskmap(R):
    r = R["risks"]; fig, axs = plt.subplots(1, 2, figsize=(12, 5.3))
    for ax, (ps, ttl) in zip(axs, [("P_score", "Risque inhérent"), ("P_score_res", "Risque résiduel (après réponses)")]):
        for p in range(1, 6):
            for i in range(1, 6):
                s = p * i; col = "#D1FAE5" if s <= 5 else "#FEF3C7" if s <= 11 else "#FED7AA" if s <= 14 else "#FECACA"
                ax.add_patch(Rectangle((i - .5, p - .5), 1, 1, fc=col, ec="white", lw=2)); ax.text(i + .38, p - .4, str(s), fontsize=6.5, color=GREY, ha="right")
        for (p, i), g in r.groupby([ps, "I_score"]):
            ids = list(g.id.str[1:]); ax.text(i, p, "\n".join([" ".join(ids[j:j + 3]) for j in range(0, len(ids), 3)]), ha="center", va="center", fontsize=7.5, color=NAVY, fontweight="bold")
        ax.set_xlim(.5, 5.5); ax.set_ylim(.5, 5.5); ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6)); ax.set_xlabel("Impact (1 – 5)"); ax.set_ylabel("Probabilité (1 – 5)"); ax.set_title(ttl); ax.grid(False)
    nc = int((r.score >= 15).sum()); ncr = int((r.score_res >= 15).sum())
    fig.suptitle("Matrice des risques 5 × 5 (numéros = identifiants R01…R25)", fontweight="bold", color=NAVY)
    save(fig, "c13_matrice_risques", "Matrice des risques 5×5 et heatmap", "score P×I (1–25)", "vert ≤ 5, jaune 6–11, orange 12–14, rouge ≥ 15",
         f"{nc} risques sont critiques (score ≥ 15) avant réponse contre {ncr} après réponses planifiées. Les risques R03 (acier/béton) et R21 (taux d'occupation) concentrent l'exposition inhérente.",
         "Maintenir les plans de réponse sur les risques majeurs ; prévoir une revue bimensuelle du registre.")


def c_matrix_npv(R):
    import matplotlib.colors as mc
    g = R["grid_pv"] / 1e6; fig, ax = plt.subplots(figsize=(8.6, 5.4))
    ax.imshow(g.values, cmap=mc.LinearSegmentedColormap.from_list("rg", [RED, "#FDE68A", GREEN]), origin="lower", aspect="auto", norm=mc.TwoSlopeNorm(vcenter=0, vmin=g.values.min(), vmax=g.values.max()))
    ax.set_xticks(range(len(g.columns))); ax.set_xticklabels([f"{int(round((x-1)*100)):+d} %" for x in g.columns]); ax.set_yticks(range(len(g.index))); ax.set_yticklabels([f"{int(round(y*OPS['occupancy_ramp'][3]*100))} %" for y in g.index])
    for i in range(g.shape[0]):
        for j in range(g.shape[1]): ax.text(j, i, fr(g.values[i, j], 1), ha="center", va="center", fontsize=8, color=NAVY)
    ax.set_xlabel("Variation du prix de vente"); ax.set_ylabel("Taux d'occupation en régime de croisière"); ax.set_title("Matrice de sensibilité de la VAN (M MAD) – prix × occupation"); ax.grid(False)
    save(fig, "c24_matrice_VAN", "Matrice de sensibilité de la VAN / heatmap de rentabilité", "M MAD", "rouge = VAN négative, vert = VAN positive",
         f"La VAN s'annule pour un prix à {fr(R['reverse']['price_mult_for_NPV0']*100,1)} % du plan ou une occupation de {fr(R['reverse']['occupancy_ss_for_NPV0']*100,0)} % (au lieu de 90 %) ; le moindre glissement combiné prix/occupation bascule en zone rouge.",
         "Contractualiser dès la conception 60 % de la capacité (baux indexés) pour sécuriser la zone verte.")


def c_surface(R):
    g = R["grid_pv"] / 1e6; fig = plt.figure(figsize=(8.4, 5.6)); ax = fig.add_subplot(111, projection="3d")
    Xp = (np.array(g.columns) - 1) * 100; Yp = np.array(g.index) * OPS["occupancy_ramp"][3] * 100; XX, YY = np.meshgrid(Xp, Yp)
    ax.plot_surface(XX, YY, g.values, cmap="RdYlGn", edgecolor="white", lw=.3, alpha=.95); ax.set_xlabel("Prix (%)"); ax.set_ylabel("Occupation (%)"); ax.set_zlabel("VAN (M MAD)"); ax.set_title("Surface de VAN : prix × occupation"); ax.view_init(24, -58)
    r0 = list(g.index).index(1.0); slope = (g.iloc[r0, 4] - g.iloc[r0, 3]) / ((g.columns[4] - g.columns[3]) * 100)
    save(fig, "c25_surface_3D_VAN", "Surface 3D de rentabilité", "M MAD", "couleur proportionnelle à la VAN",
         f"La surface est quasi plane (le modèle est linéaire en prix et en volume) et montre la pente forte du prix : 1 point de prix vaut environ {fr(abs(slope),1)} M MAD de VAN.",
         "Utiliser la surface comme support pédagogique : la matrice de sensibilité reste l'outil de décision.")


def c_scen(R):
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.2)); sc = list(SCENARIOS); cols = [RED, BLUE, GREEN]
    for ax, (k, lab, f) in zip(axs, [("npv", "VAN (M MAD)", 1e6), ("irr", "TRI (%)", .01), ("capex", "CAPEX (M MAD)", 1e6)]):
        v = [R["ind"][s][k] / f for s in sc]; ax.bar(sc, v, color=cols); ax.set_title(lab)
        for i, x in enumerate(v): ax.text(i, x + (0.02 * max(abs(np.array(v)))) * (1 if x >= 0 else -3), fr(x, 1), ha="center", fontsize=9)
    axs[1].axhline(R["wacc"]["wacc"] * 100, color=NAVY, ls=":"); axs[1].text(-.4, R["wacc"]["wacc"] * 100 + .4, "WACC central", fontsize=8)
    fig.suptitle("Analyse comparative des trois scénarios financiers", fontweight="bold", color=NAVY)
    i = R["ind"]
    save(fig, "c38_scenarios", "Comparaison des scénarios pessimiste / central / optimiste", "M MAD et %", "rouge pessimiste, bleu central, vert optimiste",
         f"VAN : {fr(i['Pessimiste']['npv']/1e6,1)} / {fr(i['Central']['npv']/1e6,1)} / {fr(i['Optimiste']['npv']/1e6,1)} M MAD ; TRI : {pct(i['Pessimiste']['irr'])} / {pct(i['Central']['irr'])} / {pct(i['Optimiste']['irr'])}. Le scénario pessimiste détruit {fr(-i['Pessimiste']['npv']/1e6,1)} M MAD de valeur.",
         "Soumettre au CODIR le scénario central avec les conditions suspensives (pré-commercialisation, couverture change/taux).")


def c_pareto(R):
    p = R["pareto"]; fig, ax = plt.subplots(figsize=(9, 4.8)); ax.bar(p.cause, p.n, color=BLUE); ax.set_xticks(range(len(p))); ax.set_xticklabels(p.cause, rotation=30, ha="right", fontsize=8.5)
    ax2 = ax.twinx(); ax2.plot(range(len(p)), p.cum * 100, color=ORANGE, marker="o", lw=2); ax2.axhline(80, color=GREY, ls=":"); ax2.set_ylim(0, 105); ax2.set_ylabel("Cumul (%)"); ax2.grid(False); ax.set_ylabel("Non-conformités (nombre)"); ax.set_title("Diagramme de Pareto des non-conformités (NCR)")
    k = int((p.cum < .8).sum()) + 1
    save(fig, "c22_pareto", "Diagramme de Pareto des non-conformités", "nombre ; % cumulé", "barres = effectifs, courbe orange = cumul",
         f"{k} causes sur {len(p)} expliquent {pct(p.cum.iloc[k-1],0)} des {int(p.n.sum())} non-conformités ; le béton et les soudures dominent.", "Concentrer le plan d'actions qualité sur le béton et les soudures (règle des 80/20).")


def c_control(R):
    q = R["imr"]; x = q["x"]; fig, axs = plt.subplots(2, 1, figsize=(9.6, 5.8), sharex=True, gridspec_kw={"height_ratios": [3, 1.4]})
    axs[0].plot(range(1, len(x) + 1), x, marker="o", color=BLUE, lw=1.5); axs[0].axhline(q["mean"], color=NAVY); axs[0].axhline(q["ucl"], color=RED, ls="--"); axs[0].axhline(q["lcl"], color=RED, ls="--"); axs[0].axhline(q["lsl"], color=ORANGE, ls=":")
    axs[0].text(len(x) + .3, q["ucl"], "LCS", color=RED, fontsize=8); axs[0].text(len(x) + .3, q["lcl"], "LCI", color=RED, fontsize=8); axs[0].text(len(x) + .3, q["lsl"], "LSL 30", color=ORANGE, fontsize=8)
    axs[0].set_ylabel("RC28 (MPa)"); axs[0].set_title("Carte de contrôle individuelle (I-MR) – résistance du béton à 28 jours")
    mr = np.abs(np.diff(x)); axs[1].plot(range(2, len(x) + 1), mr, marker="s", color=TURQ); axs[1].axhline(q["mr_bar"], color=NAVY); axs[1].axhline(3.267 * q["mr_bar"], color=RED, ls="--"); axs[1].set_ylabel("Étendue mobile"); axs[1].set_xlabel("Numéro de lot")
    save(fig, "c31_carte_controle", "Carte de contrôle I-MR du béton", "MPa", "bleu = lots, rouge = limites de contrôle, orange = limite de spécification",
         f"Moyenne {fr(q['mean'],1)} MPa, σ estimé {fr(q['sigma'],2)} MPa, Cpk = {fr(q['cpk'],2)} < 1,33 : le procédé est stable (aucun point hors limites) mais insuffisamment capable ; {q['below_lsl']} lot(s) sous la limite de 30 MPa.",
         "Réduire la dispersion (malaxage, humidité des granulats) pour viser Cpk ≥ 1,33 ; inspection renforcée des lots suspects.")


def c_conformity(R):
    import matplotlib.colors as mc
    c = R["conf"]; fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.imshow([[t] for t in c.taux], cmap=mc.LinearSegmentedColormap.from_list("rg", [RED, "#FDE68A", GREEN]), vmin=.75, vmax=1, aspect="auto")
    ax.set_yticks(range(len(c))); ax.set_yticklabels(c.controle); ax.set_xticks([0]); ax.set_xticklabels(["Taux de conformité"])
    for i, r in c.iterrows(): ax.text(0, i, f"{pct(r.taux,0)}  ({int(r.conformes)}/{int(r.inspections)})", ha="center", va="center", fontsize=9, color=NAVY)
    ax.grid(False); ax.set_title("Heatmap de conformité par nature de contrôle")
    worst = c.sort_values("taux").iloc[0]
    save(fig, "c32_heatmap_conformite", "Heatmap de conformité", "% de conformité", "rouge = faible conformité, vert = forte",
         f"Conformité globale {pct(c.conformes.sum()/c.inspections.sum())} ; le point faible est « {worst.controle} » ({pct(worst.taux,0)}).", "Doubler la fréquence de contrôle sur le poste le moins conforme jusqu'à retour ≥ 95 %.")


def c_coq(R):
    q = R["coq"]; fig, ax = plt.subplots(figsize=(8, 4.6)); lab = ["Prévention", "Évaluation", "Défaillances\ninternes", "Défaillances\nexternes"]; v = [q["prevention"], q["appraisal"], q["internal_failure"], q["external_failure"]]
    ax.bar(lab, np.array(v) / 1e6, color=[GREEN, TURQ, ORANGE, RED])
    for i, x in enumerate(v): ax.text(i, x / 1e6 + .03, fr(x / 1e6, 2), ha="center")
    ax.set_ylabel("M MAD"); ax.set_title(f"Coût de la qualité : {fr(q['total']/1e6,1)} M MAD ({pct(q['pct_of_ac'])} des dépenses à date)"); ax.tick_params(axis="x", labelsize=9)
    save(fig, "c33_cout_qualite", "Coût de la qualité et de la non-qualité", "M MAD", "vert/turquoise = conformité, orange/rouge = non-conformité",
         f"Le coût de non-qualité représente {fr(q['non_conformance']/1e6,2)} M MAD ({pct(q['failure_pct_of_ac'])} des dépenses) contre {fr(q['conformance']/1e6,2)} M MAD de conformité.", "Transférer 0,3 M MAD des défaillances vers la prévention : un dirham de prévention en évite plusieurs de correction.")


def c_sankey(R):
    f = R["fin"]["Central"]; ind = R["ind"]["Central"]; capex = ind["capex"]; E, D = FIN["equity_pct"], FIN["debt_pct"]
    sh = CBS_SHARE
    uses = [("Études, PM & permis", PMB * sh["ETU"], BLUE), ("Gros œuvre", PMB * sh["GO"], TURQ), ("Second œuvre", PMB * sh["SO"], GREEN), ("Équipements & WMS", PMB * sh["EQP"], ORANGE), ("Contingence", CONTINGENCY, RED), ("Intérêts intercalaires", f["idc"], GREY), ("Frais de dossier", f["fee"], MGREY)]
    srcs = [("Fonds propres", E * capex + f["fee"], BLUE), ("Dette bancaire", D * capex + f["idc"], NAVY)]
    tot = sum(u[1] for u in uses); fig, ax = plt.subplots(figsize=(10.5, 5.6)); ax.set_axis_off(); ax.set_xlim(0, 10); ax.set_ylim(0, 1.05)
    gap = .02; sc = (1 - gap * 6) / tot; y = 0; ypos = {}
    for n, v, c in uses:
        ax.add_patch(Rectangle((8.6, y), .3, v * sc, fc=c)); ax.text(9, y + v * sc / 2 + (0.025 if n == "Frais de dossier" else 0) - (0.012 if n == "Intérêts intercalaires" else 0), f"{n} {fr(v/1e6,1)} M" if n in ("Frais de dossier", "Intérêts intercalaires") else f"{n}\n{fr(v/1e6,1)} M", fontsize=8, va="center"); ypos[n] = [y, y]; y += v * sc + gap
    ys = 0; scs = (1 - gap) / sum(s[1] for s in srcs); spos = {}
    for n, v, c in srcs:
        ax.add_patch(Rectangle((1.1, ys), .3, v * scs, fc=c)); ax.text(1.0, ys + v * scs / 2, f"{n}\n{fr(v/1e6,1)} M", fontsize=9, ha="right", va="center"); spos[n] = [ys, ys + v * scs]; ys += v * scs + gap
    eq_off = spos["Fonds propres"][0]; de_off = spos["Dette bancaire"][0]
    for (n, v, c) in uses:
        if n == "Frais de dossier": flows = [("Fonds propres", v)]
        elif n == "Intérêts intercalaires": flows = [("Dette bancaire", v)]
        else: flows = [("Fonds propres", E * v), ("Dette bancaire", D * v)]
        for sname, fv in flows:
            y0 = eq_off if sname == "Fonds propres" else de_off; h0 = fv * scs; y1 = ypos[n][0]; h1 = fv * sc
            xs = np.linspace(1.4, 8.6, 60); t = (1 - np.cos(np.pi * (xs - 1.4) / 7.2)) / 2
            top = y0 + h0 + (y1 + h1 - y0 - h0) * t; bot = y0 + (y1 - y0) * t; ax.fill_between(xs, bot, top, color=c, alpha=.45, lw=0)
            if sname == "Fonds propres": eq_off += h0
            else: de_off += h0
            ypos[n][0] += h1
    ax.set_title("Sankey du plan de financement : sources → emplois (scénario central)", fontweight="bold")
    save(fig, "c09_sankey_financement", "Diagramme de Sankey des flux financiers", "M MAD", "largeur proportionnelle aux montants",
         f"Emplois totaux : {fr(f['uses']/1e6,1)} M MAD, financés à {pct(srcs[0][1]/tot,0)} par fonds propres et {pct(srcs[1][1]/tot,0)} par dette ; les intérêts intercalaires ({fr(f['idc']/1e6,1)} M) sont intégralement capitalisés.",
         "Négocier un différé de remboursement couvrant la rampe de montée en charge (année 1) pour tenir un DSCR ≥ 1,2.")
