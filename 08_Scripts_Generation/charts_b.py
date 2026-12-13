from viz_common import *
from models.config import *
from models import dataset as ds, pmbok
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Wedge, Polygon
import matplotlib.colors as mcol
import networkx as nx

PH = [BLUE, TURQ, GREEN, ORANGE, "#8B5CF6", RED]
PHASES = pmbok.PROJECT_PHASES


def c_mindmap(R):
    fig, ax = blank((11, 7.2)); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1, 1)
    ax.add_patch(Circle((0, 0), .27, fc=NAVY)); ax.text(0, 0, "Entrepôt logistique\n15 000 m² – Tanger\n88 M MAD · 18 mois", ha="center", va="center", color="white", fontsize=9.5, fontweight="bold")
    items = [("1 Intégration", "Charte, Business Case,\nchangements"), ("2 Périmètre", "WBS 40 lots,\ntraçabilité"), ("3 Échéancier", "PERT/CPM, Gantt,\n78 semaines"), ("4 Coûts", "CBS, EVM,\nVAN/TRI"), ("5 Qualité", "PDCA, Pareto,\ncartes de contrôle"),
             ("6 Ressources", "RBS, RACI,\nnivellement"), ("7 Communications", "Plan, escalade,\nC = n(n−1)/2"), ("8 Risques", "25 risques,\nMonte Carlo"), ("9 Approvisionnements", "AO, scoring,\nTCO"), ("10 Parties prenantes", "Pouvoir/intérêt,\nengagement")]
    cols = [NAVY, BLUE, TURQ, GREEN, ORANGE, "#8B5CF6", GREY, RED, "#0EA5E9", "#14B8A6"]
    for k, ((t, sub), c) in enumerate(zip(items, cols)):
        a = np.pi / 2 - 2 * np.pi * k / 10; x, y = 1.0 * np.cos(a), .78 * np.sin(a)
        ax.plot([.27 * np.cos(a), x * .78], [.27 * np.sin(a) * .8, y * .78], color=c, lw=2.5, alpha=.7)
        ax.add_patch(FancyBboxPatch((x - .26, y - .1), .52, .2, boxstyle="round,pad=0.01,rounding_size=0.04", fc=c, ec=c)); ax.text(x, y + .035, t, ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        ax.text(x, y - .04, sub, ha="center", va="center", color="white", fontsize=6.8)
    ax.set_title("Mind map des 10 domaines de connaissance PMBOK® appliqués au projet", fontweight="bold")
    save(fig, "c01_mindmap_10_domaines", "Mind map des dix domaines", "sans unité", "un domaine par branche avec son livrable clé",
         "Les dix domaines forment un système : chaque branche pilote un indicateur chiffré du modèle (VAN, EAC, P(VAN<0), score fournisseur, etc.).", "Utiliser la mind map comme table des matières du pilotage : un propriétaire et un KPI par branche.")


def c_matrix49(R):
    fig, ax = plt.subplots(figsize=(12.5, 6.4)); ax.set_axis_off(); ax.set_xlim(0, 12.6); ax.set_ylim(0, 11.2)
    w0, wg = 2.4, 2.04
    for g, gname in enumerate(pmbok.GROUPS):
        box(ax, w0 + g * wg + .03, 10.2, wg - .06, .85, gname, fc=[GREEN, BLUE, ORANGE, "#8B5CF6", RED][g], fs=9, bold=True)
    for d, (dn, de) in enumerate(pmbok.DOMAINS):
        y = 9.2 - d * .92; box(ax, .03, y, w0 - .06, .84, f"{d+1}. {dn}", fc=NAVY, fs=9, bold=True)
        for g in range(5):
            ps = [p for p in pmbok.PROCESSES if p[2] == d and p[3] == g]
            ax.add_patch(Rectangle((w0 + g * wg + .03, y), wg - .06, .84, fc="#F1F5F9" if ps else "white", ec=LGREY))
            if ps: ax.text(w0 + g * wg + wg / 2, y + .42, ", ".join(p[0] for p in ps), ha="center", va="center", fontsize=8, color=NAVY, fontweight="bold")
    ax.text(0, 0.05, "Total : 49 processus = 2 initialisation + 24 planification + 10 exécution + 12 surveillance/maîtrise + 1 clôture (PMBOK® 6e éd.)", fontsize=9, color=GREY)
    ax.set_title("Matrice des 49 processus : 10 domaines × 5 groupes de processus", fontweight="bold")
    save(fig, "c02_matrice_49_processus", "Matrice des 49 processus", "numéros de processus", "lignes = domaines, colonnes = groupes",
         "La planification concentre 24 des 49 processus (49 %), la surveillance et maîtrise 12 : le pilotage chiffré (coûts, délais, risques) relève surtout de ces deux groupes.", "Associer à chaque case un livrable et un responsable dans la matrice Excel.")


def c_wbs(R):
    d = R["acts"]; fig, ax = plt.subplots(figsize=(15, 9)); ax.set_axis_off(); ax.set_xlim(0, 15); ax.set_ylim(0, 9.4)
    box(ax, 0, 4.2, 1.6, 1, "PROJET\nEntrepôt 15 000 m²", fc=NAVY, fs=8.5, bold=True)
    ph = PHASES
    cnt = [int((d.phase == p).sum()) for p in ph]; tot = sum(cnt); cum = 0
    for k, p in enumerate(ph):
        sub = d[d.phase == p]; yc = 9.1 - (cum + cnt[k] / 2) * (8.6 / tot) - .1; box(ax, 2.2, yc - .28, 2.6, .56, p.split("-")[1] + f"\n{fr(sub.budget.sum()/1e6,1)} M MAD", fc=PH[k], fs=8, bold=True)
        arrow(ax, 1.6, 4.7, 2.2, yc, c=GREY)
        for j, r in enumerate(sub.itertuples()):
            y = 9.1 - (cum + j + .5) * (8.6 / tot) - .1; box(ax, 5.6, y - .1, 9.2, .2, f"{r.wbs}  {r.id} – {r.name} ({fr(r.budget/1e6,2)} M)", fc="#F1F5F9", tc=NAVY, fs=6.8, ec=PH[k], r=.01)
            ax.plot([4.8, 5.6], [yc, y], color=PH[k], lw=.7)
        cum += cnt[k]
    ax.set_title("WBS hiérarchique à 4 niveaux : projet → 6 phases → 40 lots de travail (budgets en M MAD)", fontweight="bold")
    save(fig, "c03_WBS", "WBS hiérarchique", "M MAD", "couleur = phase du projet", "Le WBS compte 6 phases et 40 lots ; le budget des lots totalise 80 M MAD (BAC).", "Compléter chaque lot du dictionnaire WBS avec un critère d'acceptation et un responsable.")


def _squarify(sizes, x, y, dx, dy):
    tot = sum(sizes); sz = [s * dx * dy / tot for s in sizes]; rects = []

    def worst(row, w):
        s = sum(row); return max(max(w * w * r / (s * s), s * s / (w * w * r)) for r in row)

    def lay(sz, x, y, dx, dy):
        if not sz: return
        w = min(dx, dy); row = [sz[0]]; i = 1
        while i < len(sz) and worst(row + [sz[i]], w) <= worst(row, w): row.append(sz[i]); i += 1
        s = sum(row)
        if dx >= dy:
            cw = s / dy; yy = y
            for r in row: rects.append((x, yy, cw, r / cw)); yy += r / cw
            lay(sz[i:], x + cw, y, dx - cw, dy)
        else:
            rh = s / dx; xx = x
            for r in row: rects.append((xx, y, r / rh, rh)); xx += r / rh
            lay(sz[i:], x, y + rh, dx, dy - rh)
    lay(sz, x, y, dx, dy); return rects


def c_treemap(R):
    d = R["acts"]; cats = [("Gros œuvre", "GO", TURQ), ("Équipements & WMS", "EQP", ORANGE), ("Second œuvre", "SO", GREEN), ("Études & PM", "ETU", BLUE)]
    top = [(n, c, col, d[d.cat == c].budget.sum()) for n, c, col in cats] + [("Contingence", None, RED, CONTINGENCY), ("Réserve de mgmt", None, GREY, MGMT_RESERVE)]
    top.sort(key=lambda t: -t[3]); fig, ax = plt.subplots(figsize=(12, 6.8)); ax.set_axis_off(); W, H = 12, 6.8; ax.set_xlim(0, W); ax.set_ylim(0, H)
    for (n, c, col, v), (x, y, w, h) in zip(top, _squarify([t[3] for t in top], 0, 0, W, H)):
        ax.add_patch(Rectangle((x, y), w, h, fc=col, ec="white", lw=3, alpha=.9)); ax.text(x + .1, y + h - .12, f"{n} – {fr(v/1e6,1)} M MAD", va="top", color="white", fontsize=10, fontweight="bold")
        if c:
            sub = d[d.cat == c].sort_values("budget", ascending=False); rr = _squarify(list(sub.budget), x + .08, y + .08, w - .16, h - .55)
            for (xs, ys, ws, hs), r in zip(rr, sub.itertuples()):
                ax.add_patch(Rectangle((xs, ys), ws, hs, fc="white", ec=col, lw=1, alpha=.25))
                if ws * hs > .55: ax.text(xs + ws / 2, ys + hs / 2, f"{r.id}\n{fr(r.budget/1e6,1)}", ha="center", va="center", fontsize=7, color="white")
    ax.set_title("Treemap du budget (88 M MAD = lots 80 M + contingence 8 M ; réserve de management 2 M hors baseline)", fontweight="bold")
    save(fig, "c05_treemap_budget", "Treemap du budget", "M MAD", "surface proportionnelle au montant", f"Le gros œuvre pèse {pct(d[d.cat=='GO'].budget.sum()/PMB,0)} du BAC et les équipements {pct(d[d.cat=='EQP'].budget.sum()/PMB,0)} ; la contingence représente 10 % du BAC.",
         "Concentrer l'effort de négociation sur les cinq plus gros lots (charpente, convoyeurs, racking, dallage, fondations).")


def c_sunburst(R):
    d = R["acts"]; fig, ax = plt.subplots(figsize=(8.4, 8.4)); ax.set_aspect("equal"); ax.set_axis_off()
    tot = d.budget.sum(); a0 = 90
    for k, p in enumerate(PHASES):
        sub = d[d.phase == p]; span = 360 * sub.budget.sum() / tot
        ax.add_patch(Wedge((0, 0), 1.0, a0 - span, a0, width=.38, fc=PH[k], ec="white", lw=1.5)); m = np.radians(a0 - span / 2)
        ax.text(.81 * np.cos(m), .81 * np.sin(m), p.split("-")[1].split(" & ")[0].replace("Équipements","Équip.").replace("Terrassement","Terrass.").replace("Second œuvre","S. œuvre") + f"\n{fr(sub.budget.sum()/1e6,0)}", ha="center", va="center", color="white", fontsize=6.3, fontweight="bold")
        aa = a0
        for r in sub.itertuples():
            s2 = 360 * r.budget / tot; ax.add_patch(Wedge((0, 0), 1.45, aa - s2, aa, width=.43, fc=PH[k], ec="white", lw=.6, alpha=.75))
            if s2 > 7: mm = np.radians(aa - s2 / 2); ax.text(1.23 * np.cos(mm), 1.23 * np.sin(mm), r.id, ha="center", va="center", fontsize=6.5, color="white")
            aa -= s2
        a0 -= span
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_title("Sunburst de la structure du projet (budget par phase puis par lot, M MAD)", fontweight="bold")
    save(fig, "c04_sunburst_structure", "Sunburst de la structure du projet", "M MAD", "anneau interne = phases, externe = lots", "Les phases Structure & Enveloppe et Équipements portent les plus gros montants ; la version interactive HTML permet le drill-down.", "Prioriser le contrôle de coûts sur les deux phases dominantes.")


def c_gantt(R):
    d = R["acts"].reset_index(drop=True); n = len(d); fig, ax = plt.subplots(figsize=(13, 10.5)); t0 = PROJECT["status_week"]
    pcol = {p: PH[i] for i, p in enumerate(PHASES)}
    for i, r in d.iterrows():
        y = n - i
        ax.barh(y + .22, r.dur, left=r.ES, height=.22, color=LGREY); col = RED if r.critical else pcol[r.phase]
        ax.barh(y - .05, r.dur_act, left=r.ES_act, height=.5, color=col, alpha=.35, edgecolor=col)
        ax.barh(y - .05, r.dur_act * r.pct, left=r.ES_act, height=.5, color=col)
    ax.axvline(t0, color=NAVY, lw=1.6, ls="--"); ax.text(t0 + .5, n + 1.3, "Date d'état (S39)", color=NAVY, fontsize=9)
    ax.axvline(78, color=GREY, lw=1, ls=":"); ax.text(78.4, 1, "Fin prévue S78", fontsize=8, color=GREY, rotation=90); ax.axvline(R["state"]["T_forecast"], color=RED, lw=1, ls=":"); ax.text(R["state"]["T_forecast"] + .4, 1, f"Fin prévisionnelle S{int(R['state']['T_forecast'])}", fontsize=8, color=RED, rotation=90)
    ax.set_yticks(range(n, 0, -1)); ax.set_yticklabels([f"{r.id} {r['name'][:38]}" for _, r in d.iterrows()], fontsize=7); ax.set_ylim(0, n + 2)
    ax.set_xlabel("Semaines depuis le démarrage (S0 = 5 janvier 2026)"); ax.set_xlim(0, 90)
    ax.set_title("Diagramme de Gantt : baseline (gris), prévisionnel (couleur), avancement (plein), chemin critique en rouge")
    save(fig, "c06_gantt", "Diagramme de Gantt avec chemin critique", "semaines", "gris = baseline, couleur = prévu actualisé, plein = avancement, rouge = critique",
         f"Le chemin critique compte {len(R['critical'])} activités ; le décalage prévisionnel est de {fr(R['state']['T_forecast']-78,0)} semaines (permis de construire A05 : +3 semaines ; purges du sol B03 : +1 semaine) ; la fin prévue passe de S78 à S{int(R['state']['T_forecast'])}.",
         "Rattraper les 4 semaines par fast tracking du second œuvre (D) et crashing ciblé des activités critiques physiques (voir l'analyse de crashing).")


def c_pert(R):
    c = R["base_cpm"].reset_index(drop=True); lanes = {}; lane_end = []
    crit = c[c.critical].sort_values("ES"); [lanes.__setitem__(r.id, 0) for r in crit.itertuples()]; lane_end.append(max(crit.EF))
    for r in c[~c.critical].sort_values(["ES", "EF"]).itertuples():
        for L in range(1, 40):
            if L >= len(lane_end): lane_end.append(-1)
            if lane_end[L] <= r.ES - .2: lanes[r.id] = L; lane_end[L] = r.EF; break
    nl = max(lanes.values()) + 1; fig, ax = plt.subplots(figsize=(15, 5.6)); ax.set_ylim(-.8, nl); ax.set_xlim(-1, 80)
    pos = {}
    for r in c.itertuples():
        y = nl - 1 - lanes[r.id]; col = RED if r.critical else BLUE; pos[r.id] = (r.ES, r.EF, y)
        ax.add_patch(Rectangle((r.ES, y - .3), r.dur, .6, fc=col, ec="white", alpha=.9 if r.critical else .55)); ax.text(r.ES + r.dur / 2, y, r.id, ha="center", va="center", color="white", fontsize=7, fontweight="bold")
        if not r.critical: ax.text(r.EF + .2, y - .38, f"MT={int(r.TF)}", fontsize=5.8, color=GREY)
    for r in c.itertuples():
        for p in [p for p in r.preds.split(",") if p]:
            (e0, f0, y0), (e1, f1, y1) = pos[p], pos[r.id]; ax.annotate("", xy=(e1, y1), xytext=(f0, y0), arrowprops=dict(arrowstyle="-|>", color=RED if (c.set_index("id").loc[p].critical and r.critical) else MGREY, lw=1.3 if r.critical else .6, connectionstyle="arc3,rad=0.0", shrinkA=0, shrinkB=0))
    ax.set_yticks([]); ax.set_xlabel("Semaines (ES → EF)"); ax.grid(axis="y", visible=False); ax.set_title(f"Réseau PERT/CPM (activités sur nœuds, axe temporel) – durée du projet {int(R['T'])} semaines, MT = marge totale")
    save(fig, "c07_reseau_PERT_CPM", "Réseau PERT et chemin critique CPM", "semaines", "rouge = chemin critique, bleu = activités avec marge",
         f"Le chemin critique ({' → '.join(R['critical'])}) fixe la fin à {int(R['T'])} semaines ; la durée espérée PERT est de {fr(R['pert']['mu'])} semaines (σ = {fr(R['pert']['sd'],1)}) : la probabilité de tenir 78 semaines n'est que de {pct(R['pert']['p_on_time'],0)}.",
         "Réviser la date contractuelle ou financer le crashing : la baseline est optimiste face à l'asymétrie des durées (P − M > M − O).")


def c_float(R):
    c = R["base_cpm"].sort_values("TF", ascending=False).reset_index(drop=True); fig, ax = plt.subplots(figsize=(10, 7.6))
    ax.barh(c.id, c.TF, color=[RED if x else BLUE for x in c.critical], alpha=.85); ax.barh(c.id, c.FF, color=TURQ, height=.35, label="Marge libre")
    ax.scatter(np.zeros(int(c.critical.sum())), c.index[c.critical], color=RED, s=28, zorder=5, label="Critique (marge nulle)"); ax.legend(loc="lower right", fontsize=8)
    ax.invert_yaxis(); ax.set_xlabel("Semaines"); ax.set_title("Marges totale (bleu) et libre (turquoise) par activité – critiques en rouge (marge nulle)"); ax.tick_params(axis="y", labelsize=7)
    save(fig, "c08_marges", "Marges totale et libre par activité", "semaines", "rouge = marge totale nulle, turquoise = marge libre",
         f"{int(c.critical.sum())} activités ont une marge nulle ; les activités A06, E04, A09 et E01 disposent de la plus grande souplesse (plus de 25 semaines).", "Surveiller en priorité les activités à marge ≤ 2 semaines (quasi-critiques : E03, A07).")


def c_raci(R):
    fig, ax = plt.subplots(figsize=(12.5, 5.4)); ax.set_axis_off(); roles = ds.ROLES; rows = list(ds.RACI.items()); col = {"R": GREEN, "A": RED, "C": ORANGE, "I": "#CBD5E1", "-": "white"}
    ax.set_xlim(0, 14); ax.set_ylim(0, len(rows) + 3.6)
    for j, r in enumerate(roles): ax.text(3.4 + j * 1.06 + .5, len(rows) + 1.0, r, rotation=35, ha="left", va="bottom", fontsize=7.4, color=NAVY, fontweight="bold")
    for i, (lot, v) in enumerate(rows):
        y = len(rows) - i - .5; ax.text(3.3, y, lot, ha="right", va="center", fontsize=8.5, color=NAVY)
        for j, a in enumerate(v.split(",")):
            ax.add_patch(Rectangle((3.4 + j * 1.06, y - .4), 1.0, .8, fc=col[a], ec="white")); ax.text(3.4 + j * 1.06 + .5, y, a if a != "-" else "", ha="center", va="center", color="white" if a in "RA" else NAVY, fontweight="bold")
    ax.set_title("Matrice RACI (R = réalise, A = approuve, C = consulté, I = informé)", fontweight="bold", loc="left", pad=26)
    save(fig, "c17_matrice_RACI", "Matrice RACI", "sans unité", "vert = R, rouge = A, orange = C, gris = I", f"Chaque lot possède un seul approbateur (A) ; le chef de projet est A ou R dans {sum(v.split(',')[1] in ('A', 'R') for _, v in rows)} des {len(rows)} lots (A dans {sum(v.split(',')[1] == 'A' for _, v in rows)}, R dans {sum(v.split(',')[1] == 'R' for _, v in rows)}), ce qui concentre la charge de décision.", "Déléguer l'approbation des lots techniques à la MOE pour éviter le goulot d'étranglement sur le chef de projet.")


def c_radar(R):
    s = R["suppliers"]; crit = pmbok_crit = ds.SUPPLIER_CRITERIA; top = s.sort_values("Rang").head(4); ang = np.linspace(0, 2 * np.pi, len(crit), endpoint=False).tolist(); ang += ang[:1]
    fig = plt.figure(figsize=(7.6, 6.4)); ax = fig.add_subplot(111, polar=True); cols = [GREEN, BLUE, ORANGE, RED]
    for (name, r), c in zip(top.iterrows(), cols):
        v = r[crit].tolist(); v += v[:1]; ax.plot(ang, v, color=c, lw=2, label=f"{name.replace(' (fictif)','')} – {fr(r.Score,1)}"); ax.fill(ang, v, color=c, alpha=.08)
    ax.set_xticks(ang[:-1]); ax.set_xticklabels(crit, fontsize=9); ax.set_ylim(40, 100); ax.legend(loc="upper center", bbox_to_anchor=(.5, -.06), fontsize=8, ncol=1); ax.set_title("Radar des quatre meilleures offres (scores 0–100)", fontweight="bold", pad=18)
    save(fig, "c18_radar_fournisseurs", "Radar des fournisseurs", "score 0–100", "une couleur par fournisseur", f"{top.index[0].replace(' (fictif)','')} arrive en tête ({fr(top.Score.iloc[0],1)}/100) grâce à la qualité et aux délais malgré un prix plus élevé ; son TCO ({fr(top.tco.iloc[0]/1e6,2)} M MAD) dépasse de {pct(top.tco.iloc[0]/s.tco.min()-1,0)} celui de l'offre au TCO le plus bas ({s.tco.idxmin().replace(' (fictif)','')}), écart compensé par la qualité, les délais et le risque.", "Retenir le mieux classé sous garanties de bonne exécution et pénalités de retard ; garder le 2ᵉ en offre de secours.")


def c_supp_compare(R):
    s = R["suppliers"].sort_values("Score"); w = ds.SUPPLIER_WEIGHTS; fig, ax = plt.subplots(figsize=(10, 4.9)); left = np.zeros(len(s)); cols = [BLUE, TURQ, GREEN, ORANGE, "#8B5CF6", RED, GREY]
    for k, c in enumerate(ds.SUPPLIER_CRITERIA): v = s[c].values * w[k]; ax.barh([n.replace(" (fictif)", "") for n in s.index], v, left=left, color=cols[k], label=f"{c} ({int(w[k]*100)} %)"); left += v
    for i, t in enumerate(left): ax.text(t + .5, i, fr(t, 1), va="center", fontsize=8)
    ax.set_xlabel("Score pondéré (/100)"); ax.set_title("Comparatif des 8 offres de charpente métallique – contribution de chaque critère"); ax.legend(fontsize=7.5, ncol=4, loc="lower center", bbox_to_anchor=(.5, -.28))
    rb = R["supp_robust"]; best = max(rb, key=rb.get)
    save(fig, "c45_comparatif_offres", "Graphique comparatif des offres / supplier scorecard", "score /100", "couleur = critère pondéré", f"Le classement est robuste : {best.replace(' (fictif)','')} reste premier dans {pct(rb[best],0)} de 2 000 tirages aléatoires de pondérations (Dirichlet). L'offre la moins chère (Oriental Métal) est classée dernière.", f"Ne pas retenir le moins-disant : son TCO ne conserve que {pct((s.tco[best]-s.tco.loc[s.price.idxmin()])/(s.price[best]-s.price.min()),0)} de l'économie de prix ({fr((s.tco[best]-s.tco.loc[s.price.idxmin()])/1e6,2)} M contre {fr((s.price[best]-s.price.min())/1e6,2)} M MAD) et sa note de risque n'est que de {s.Risques.loc[s.price.idxmin()]:.0f}/100 (contre {s.Risques[best]:.0f}).")


def c_power(R):
    s = R["stake"]; fig, ax = plt.subplots(figsize=(8.4, 6.4)); ax.axhline(3.5, color=MGREY); ax.axvline(3.5, color=MGREY)
    for x, y, t in [(5.4, 5.4, "Gérer de près"), (1.2, 5.4, "Maintenir satisfait"), (5.4, 0.8, "Informer"), (1.2, 0.8, "Surveiller")]: ax.text(x, y, t, ha="right" if x > 3 else "left", color=GREY, fontsize=10, fontweight="bold")
    rng = np.random.default_rng(3)
    sc = ax.scatter(s.interest + rng.uniform(-.32, .32, len(s)), s.power + rng.uniform(-.32, .32, len(s)), s=s.priority * 6 + 50, c=s.gap, cmap=mcol.LinearSegmentedColormap.from_list("g", [GREEN, ORANGE, RED]), edgecolor=NAVY, alpha=.8, vmin=0, vmax=2)
    for (i, r), xx, yy in zip(s.iterrows(), sc.get_offsets()[:, 0], sc.get_offsets()[:, 1]): ax.text(xx, yy, r.id[1:], ha="center", va="center", fontsize=7.5, color="white", fontweight="bold")
    ax.set_xlim(.5, 5.6); ax.set_ylim(.5, 5.6); ax.set_xlabel("Intérêt (1–5)"); ax.set_ylabel("Pouvoir (1–5)"); ax.set_title("Matrice Pouvoir / Intérêt (taille = priorité, couleur = écart d'engagement)"); plt.colorbar(sc, label="Écart d'engagement (niveaux)")
    save(fig, "c19_pouvoir_interet", "Matrice pouvoir / intérêt", "échelles 1–5", "taille = priorité, couleur = écart d'engagement", f"{int((s.quadrant=='Gérer de près').sum())} parties prenantes sont à gérer de près ; l'écart d'engagement le plus fort concerne les riverains et les futurs locataires.", "Organiser une réunion publique avec les riverains et pré-commercialiser auprès des locataires avant le démarrage du gros œuvre.")


def c_engage(R):
    s = R["stake"]; lv = ["Inconscient", "Résistant", "Neutre", "Favorable", "Moteur"]; fig, ax = plt.subplots(figsize=(9.4, 6.2))
    for i, r in s.iterrows():
        for j in range(5):
            col = "#F8FAFC"
            if j + 1 == r.current: col = BLUE
            if j + 1 == r.desired: col = GREEN if r.gap == 0 else ORANGE if r.gap == 1 else RED
            ax.add_patch(Rectangle((j, i), 1, 1, fc=col, ec="white", lw=2))
        ax.text(r.current - .5, i + .5, "C", ha="center", va="center", color="white", fontweight="bold") if r.gap != 0 else None
        ax.text(r.desired - .5, i + .5, "D" if r.gap else "C=D", ha="center", va="center", color="white", fontweight="bold", fontsize=8)
    ax.set_xlim(0, 5); ax.set_ylim(len(s), 0); ax.set_xticks(np.arange(5) + .5); ax.set_xticklabels(lv); ax.set_yticks(np.arange(len(s)) + .5); ax.set_yticklabels([f"{r.id} {r['name'][:34]}" for _, r in s.iterrows()], fontsize=8); ax.grid(False); ax.xaxis.tick_top()
    ax.set_title("Matrice d'engagement : actuel (C, bleu) et souhaité (D, coloré selon l'écart)", pad=28)
    save(fig, "c35_matrice_engagement", "Matrice et heatmap d'engagement", "niveaux 1–5", "bleu = actuel, vert/orange/rouge = souhaité selon l'écart", f"Écart moyen = {fr(s.gap.mean(),2)} niveau ; {int((s.gap>=2).sum())} parties prenantes ont un écart de 2 niveaux.", "Concentrer le plan d'engagement sur les écarts de 2 niveaux avant le démarrage.")


def c_stake_net(R):
    s = R["stake"]; G = nx.Graph()
    for _, r in s.iterrows(): G.add_node(r.id, label=r["name"], power=r.power, q=r.quadrant)
    edges = [("S01", "S03"), ("S01", "S02"), ("S03", "S04"), ("S03", "S05"), ("S03", "S06"), ("S03", "S07"), ("S04", "S05"), ("S04", "S06"), ("S04", "S14"), ("S04", "S08"), ("S08", "S09"), ("S08", "S12"), ("S03", "S10"), ("S03", "S11"), ("S11", "S14"), ("S03", "S15"), ("S01", "S13"), ("S13", "S07"), ("S09", "S15"), ("S02", "S03"), ("S12", "S03")]
    G.add_edges_from(edges)
    def _mind(p): return min(np.hypot(*(p[a] - p[b])) for a in p for b in p if a < b)
    pos = max((nx.spring_layout(G, seed=sd, k=1.3, iterations=200) for sd in range(1, 80)), key=_mind); fig, ax = plt.subplots(figsize=(9.6, 6.6)); ax.set_axis_off()
    qc = {"Gérer de près": RED, "Maintenir satisfait": ORANGE, "Informer": BLUE, "Surveiller": GREY}
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=MGREY, width=1.2); nx.draw_networkx_nodes(G, pos, ax=ax, node_size=[300 + 140 * G.nodes[n]["power"] for n in G], node_color=[qc[G.nodes[n]["q"]] for n in G], edgecolors=NAVY)
    nx.draw_networkx_labels(G, pos, labels={n: n[1:] for n in G}, font_color="white", font_size=8, font_weight="bold", ax=ax)
    import textwrap
    for n, (x, y) in pos.items(): ax.text(x, y - .085, textwrap.fill(G.nodes[n]["label"], 20), ha="center", va="top", fontsize=6.6, color=NAVY, zorder=5, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=.88))
    ax.margins(.14)
    for t, c in qc.items(): ax.scatter([], [], c=c, label=t)
    ax.legend(loc="lower left", fontsize=8); ax.set_title("Réseau des parties prenantes (relations contractuelles, réglementaires et financières)", fontweight="bold")
    save(fig, "c36_reseau_parties_prenantes", "Network graph des parties prenantes", "sans unité", "couleur = quadrant, taille = pouvoir", "Le chef de projet est le nœud le plus connecté (degré maximal) : il est le point de passage de la plupart des relations, d'où l'importance d'un PMO d'appui.", "Créer un PMO de soutien pour éviter la saturation du chef de projet.")


def c_comm(R):
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.4), gridspec_kw={"width_ratios": [1.3, 1]}); ax = axs[0]; ax.set_axis_off()
    nodes = {"Chef de projet / PMO": (0, 0), "CODIR": (-1, .9), "Banques": (-1.25, .1), "MOE": (-.8, -.95), "Entreprises (GO, charpente, MEP)": (.5, -1.05), "Intégrateur WMS": (1.15, -.35), "HSE / Bureau de contrôle": (1.1, .55), "Riverains / Autorités": (.2, 1.1)}
    freq = {"CODIR": 3, "Banques": 1.5, "MOE": 3, "Entreprises (GO, charpente, MEP)": 4, "Intégrateur WMS": 2, "HSE / Bureau de contrôle": 3, "Riverains / Autorités": 1.5}
    for n, (x, y) in nodes.items():
        if n != "Chef de projet / PMO": ax.plot([0, x], [0, y], color=BLUE, lw=freq[n], alpha=.5)
    for n, (x, y) in nodes.items(): box(ax, x - .36, y - .09, .72, .18, n, fc=NAVY if n.startswith("Chef") else BLUE, fs=6.8) if False else ax.text(x, y, n, ha="center", va="center", fontsize=7.4, color="white", bbox=dict(boxstyle="round,pad=.35", fc=NAVY if n.startswith("Chef") else BLUE, ec="none"))
    ax.set_xlim(-1.8, 1.8); ax.set_ylim(-1.4, 1.4); ax.set_title("Réseau de communication (épaisseur = fréquence)", fontweight="bold")
    ns = np.arange(2, 31); axs[1].plot(ns, ns * (ns - 1) / 2, color=ORANGE, lw=2.4)
    for n in (8, 12, 15, 25): axs[1].scatter([n], [n * (n - 1) / 2], color=NAVY, zorder=5); axs[1].text(n + .4, n * (n - 1) / 2 - 15, f"n={n}: {n*(n-1)//2}", fontsize=8)
    axs[1].set_xlabel("Nombre d'acteurs n"); axs[1].set_ylabel("Canaux C = n(n−1)/2"); axs[1].set_title("Explosion des canaux de communication")
    save(fig, "c34_reseau_communication", "Communication Network Graph et nombre de canaux", "canaux", "épaisseur = fréquence des échanges", "Passer de 12 à 25 acteurs fait passer le nombre de canaux de 66 à 300 : un point de contact unique (PMO) est indispensable.", "Instaurer un reporting hiérarchisé (hebdomadaire, mensuel, trimestriel) plutôt que des échanges bilatéraux.")


def c_ishikawa(R):
    fig, ax = plt.subplots(figsize=(12, 5.6)); ax.set_axis_off(); ax.set_xlim(0, 12); ax.set_ylim(0, 6)
    ax.annotate("", xy=(10.2, 3), xytext=(.5, 3), arrowprops=dict(arrowstyle="-|>", lw=3, color=NAVY)); box(ax, 10.25, 2.45, 1.7, 1.1, "Résistance béton\nRC28 insuffisante\n(lot n°18)", fc=RED, fs=8.5, bold=True)
    bones = [("Main-d'œuvre", ["Vibration insuffisante", "Formation du personnel"], 1.4, 1), ("Méthode", ["Délai de mise en œuvre", "Cure non respectée"], 4.4, 1), ("Machine", ["Malaxeur non étalonné", "Pompe : segregation"], 7.4, 1),
             ("Matière", ["Granulats humides", "Ciment : lot / stockage"], 1.4, -1), ("Milieu", ["Pluie / température", "Chantier en hiver"], 4.4, -1), ("Mesure", ["Prélèvement non conforme", "Éprouvettes mal conservées"], 7.4, -1)]
    for t, cs, x, s in bones:
        ax.plot([x, x + 1.2], [3 + 2.1 * s, 3], color=BLUE, lw=2); box(ax, x - .6, 3 + 2.1 * s + (.0 if s > 0 else -.42), 1.6, .42, t, fc=BLUE, fs=8.5, bold=True)
        for k, c in enumerate(cs): ax.text(x + .05 + .45 * (k + 1) * 0 + (1.2 * (k + 1) / 3), 3 + 2.1 * s * (1 - (k + 1) / 3) + .12 * s * -1 + (.1 if s > 0 else -.25), "• " + c, fontsize=7.8, color=NAVY)
    ax.set_title("Diagramme d'Ishikawa (6M) – non-conformité de la résistance du béton", fontweight="bold")
    save(fig, "c21_ishikawa", "Diagramme d'Ishikawa", "sans unité", "arêtes = familles de causes (6M)", "Les causes dominantes relèvent de la matière (humidité des granulats) et de la mesure ; l'analyse des 5 pourquoi pointe l'absence d'étalonnage du malaxeur et de correction de l'eau d'apport.", "Étalonner le malaxeur chaque semaine, mesurer l'humidité des granulats et corriger la formulation avant chaque coulée.")


def c_whys(R):
    fig, ax = blank((11, 4)); steps = ["Pourquoi le lot n°18 est-il à 31,5 MPa ?\n→ Rapport E/C trop élevé", "Pourquoi E/C trop élevé ?\n→ Eau d'apport non corrigée", "Pourquoi non corrigée ?\n→ Humidité des granulats non mesurée", "Pourquoi non mesurée ?\n→ Pas de sonde ni de procédure", "Pourquoi pas de procédure ?\n→ Plan qualité du fournisseur non audité"]
    for i, s in enumerate(steps):
        import textwrap; s = "\n".join(textwrap.fill(l, 22) for l in s.split("\n")); box(ax, .02 + i * .197, .3, .18, .4, s, fc=[RED, ORANGE, "#EAB308", TURQ, GREEN][i], fs=7, tc="white" if i != 2 else NAVY)
        if i < 4: arrow(ax, .2 + i * .197, .5, .217 + i * .197, .5, c=NAVY)
    ax.text(.5, .12, "Cause racine : absence de contrôle d'humidité des granulats → action : sonde + procédure + audit du fournisseur de béton", ha="center", fontsize=9, color=NAVY, fontweight="bold"); ax.set_title("Méthode des 5 pourquoi – lot de béton non conforme", fontweight="bold")
    save(fig, "c21b_5_pourquoi", "Méthode des 5 pourquoi", "sans unité", "de gauche à droite : du symptôme à la cause racine", "La cause racine est organisationnelle (procédure absente), pas humaine : la correction est durable.", "Intégrer le contrôle d'humidité au plan qualité et l'auditer.")


def c_load(R):
    cap = R["capacity"]; L = R["load"]; res = ds.RESOURCES; H = 78; M = 18; U = np.zeros((len(res), M))
    for i, (rid, nm, _, c, _) in enumerate(res):
        for m in range(M): w0, w1 = int(round(m * WEEKS_PER_MONTH)), int(round((m + 1) * WEEKS_PER_MONTH)); U[i, m] = L[rid][w0:w1].max() / c if w1 > w0 else 0
    fig, ax = plt.subplots(figsize=(11, 5.2)); im = ax.imshow(U, cmap=mcol.LinearSegmentedColormap.from_list("u", ["#F1F5F9", "#86EFAC", "#FDE68A", RED]), vmin=0, vmax=1.5, aspect="auto")
    for i in range(len(res)):
        for m in range(M): ax.text(m, i, f"{int(round(U[i,m]*100))}" if U[i, m] > 0 else "", ha="center", va="center", fontsize=6.5, color=NAVY)
    ax.set_xticks(range(M)); ax.set_xticklabels([f"M{m+1}" for m in range(M)], fontsize=8); ax.set_yticks(range(len(res))); ax.set_yticklabels([f"{r[0]} {r[1][:30]}" for r in res], fontsize=8); ax.grid(False)
    ax.set_title("Resource Allocation Heatmap – pic de charge mensuel / capacité (%, > 100 % = surcharge)"); plt.colorbar(im, label="Charge / capacité")
    over = {rid: int((L[rid] > cap[rid] + 1e-9).sum()) for rid in L}
    save(fig, "c23_heatmap_ressources", "Resource Allocation Heatmap", "% de la capacité", "rouge = surcharge", f"Surcharge sur {', '.join(k for k, v in over.items() if v)} : {sum(over.values())} semaines-ressources en dépassement ({sum(float(np.clip(np.asarray(L[r])-cap[r],0,None).sum()) for r in L):g} unités-semaines au total) ; le nivellement sous contraintes porte la durée à {R['leveling']['makespan']} semaines (+{R['leveling']['makespan']-78}).",
         "Louer une seconde équipe MEP et renforcer l'équipe d'installation racking pour garder les 78 semaines.")


def c_hist_res(R):
    cap = R["capacity"]; L = R["load"]; fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), sharey=False)
    for ax, rid, nm in zip(axs, ["R06", "R08"], ["Équipes MEP", "Installateurs racking & automatisation"]):
        l = L[rid]; ax.bar(range(len(l)), l, color=[RED if v > cap[rid] + 1e-9 else BLUE for v in l], width=1); ax.axhline(cap[rid], color=NAVY, ls="--"); ax.text(1, cap[rid] + .1, f"Capacité = {cap[rid]:g}", fontsize=8); ax.set_title(f"{rid} – {nm}"); ax.set_xlabel("Semaine"); ax.set_ylabel("Unités")
    fig.suptitle("Histogrammes de charge hebdomadaire (rouge = dépassement de capacité)", fontweight="bold", color=NAVY)
    save(fig, "c23b_histogramme_ressources", "Histogramme des ressources", "unités × semaines", "rouge = surcharge", f"Les surcharges se concentrent sur les semaines {min(int(np.nonzero(np.asarray(L[r])>cap[r]+1e-9)[0].min()) for r in L if (np.asarray(L[r])>cap[r]+1e-9).any())} à {max(int(np.nonzero(np.asarray(L[r])>cap[r]+1e-9)[0].max()) for r in L if (np.asarray(L[r])>cap[r]+1e-9).any())} (démarrage simultané de D01–D04 et de l'installation racking).", "Étaler D01–D04 dans leurs marges (3 à 5 semaines) ou ajouter une équipe temporaire.")


def c_trace(R):
    q = ds.REQUIREMENTS; ids = list(R["acts"].id); fig, ax = plt.subplots(figsize=(13, 6)); M = np.zeros((len(q), len(ids)))
    for i, r in enumerate(q):
        for a in r[3].split(","): M[i, ids.index(a)] = 1
    ax.imshow(M, cmap=mcol.LinearSegmentedColormap.from_list("b", ["white", BLUE]), aspect="auto"); ax.set_xticks(range(len(ids))); ax.set_xticklabels(ids, rotation=90, fontsize=7); ax.set_yticks(range(len(q))); ax.set_yticklabels([f"{r[0]} {r[1][:46]}" for r in q], fontsize=7.5); ax.grid(False)
    ax.set_title("Matrice de traçabilité : 22 exigences × 40 lots de travail");
    save(fig, "c48_matrice_tracabilite", "Matrice de traçabilité des exigences", "1 = lien", "bleu = exigence couverte par le lot", f"Les {len(q)} exigences sont toutes rattachées à au moins un lot de travail ; {int(M.any(axis=0).sum())} lots sur {len(ids)} portent au moins une exigence, les {int((~M.any(axis=0)).sum())} autres n'en portent aucune propre ({', '.join(i for k, i in enumerate(ids) if not M[:, k].any())}).", "Vérifier que les lots sans exigence propre (études, appels d'offres, fabrication) sont couverts indirectement, et mettre à jour la matrice à chaque changement de périmètre (CH05 par exemple).")


def c_decision(R):
    t = R["tree"]; fig, ax = blank((11, 5)); box(ax, .02, .43, .08, .14, "Étude\ngéotech.\ncompl. ?", fc=NAVY, fs=8, bold=True)
    for y, lab, emv, col, c0, c1 in [(.75, "Réaliser l'étude\ncoût 0,35 M", t["emv_yes"], GREEN, t["bad_survey"], 0.0), (.25, "Ne pas réaliser", t["emv_no"], RED, t["bad_no_survey"], 0.0)]:
        arrow(ax, .1, .5, .25, y, c=NAVY); ax.text(.17, y + (.07 if y > .5 else -.07), lab, fontsize=8, ha="center", color=col)
        ax.add_patch(Circle((.29, y), .03, fc=ORANGE)); ax.text(.29, y, "C", ha="center", va="center", fontsize=8, color="white", fontweight="bold")
        arrow(ax, .32, y + .02, .6, y + .1, c=GREY); arrow(ax, .32, y - .02, .6, y - .1, c=GREY)
        ax.text(.34, y + .085, f"Sol défavorable p = {t['p_bad']:.0%}", fontsize=8); ax.text(.34, y - .115, f"Sol correct p = {1-t['p_bad']:.0%}", fontsize=8)
        ax.text(.62, y + .1, f"Surcoût + retard : {fr((c0 + (t['cost_survey'] if y>.5 else 0))/1e6,2)} M", fontsize=8, va="center"); ax.text(.62, y - .1, f"{fr((t['cost_survey'] if y>.5 else 0)/1e6,2)} M", fontsize=8, va="center")
        box(ax, .82, y - .07, .16, .14, f"EMV = {fr(emv/1e6,2)} M", fc=col, fs=9, bold=True)
    ax.set_title(f"Arbre de décision – {t['decision']} (valeur de l'information = {fr(t['value_of_information']/1e6,2)} M MAD)", fontweight="bold")
    save(fig, "c30_arbre_decision", "Arbre de décision (étude géotechnique complémentaire)", "M MAD (EMV)", "vert = branche recommandée", f"L'étude complémentaire réduit l'espérance de coût de {fr(t['emv_no']/1e6,2)} à {fr(t['emv_yes']/1e6,2)} M MAD : elle vaut {fr(t['value_of_information']/1e6,2)} M MAD.", f"Réaliser l'étude : elle est rentable dès que la probabilité d'un sol défavorable dépasse environ {t['cost_survey']/(t['bad_no_survey']-t['bad_survey'])*100:.0f} % (hypothèse retenue : {t['p_bad']*100:.0f} %).")


def c_roadmap(R):
    fig, ax = plt.subplots(figsize=(13, 5.0)); lanes = ["Gouvernance", "Construction", "Équipements & IT", "Exploitation"]
    items = [(0, 0, 3, "Charte, financement, permis", BLUE), (0, 3, 9, "Revues CODIR mensuelles / EVM", NAVY), (0, 9, 18, "Plan correctif & suivi du chemin critique", ORANGE), (1, 1.5, 3.5, "Terrassement", TURQ), (1, 3.5, 8.5, "Fondations & structure", TURQ), (1, 8.5, 14, "Enveloppe & second œuvre", GREEN), (1, 14, 18, "Tests, OPR, réception", RED),
             (2, 4, 10, "Fabrication racking / convoyeurs", "#8B5CF6"), (2, 5, 11, "Déploiement WMS", "#8B5CF6"), (2, 12.5, 17, "Installation & FAT/SAT", "#8B5CF6"), (3, 18, 19.5, "Mise en service", GREEN), (3, 19.5, 30, "Montée en charge (occupation 55 % → 90 %)", GREEN)]
    off = {"Fabrication racking / convoyeurs": .2, "Déploiement WMS": -.2}
    for l, a, b, t, c in items:
        y = l + off.get(t, 0); h = .34 if t in off else .5
        ax.barh(y, b - a, left=a, height=h, color=c, edgecolor="white")
        short = {"Charte, financement, permis": "Charte / permis", "Terrassement": "Terrass."}.get(t, t)
        ax.text(a + .12, y, short, color="white", fontsize=7, va="center")
    for m, lab in [(9, "Revue M9"), (14.3, "Hors d'eau / hors d'air"), (18, "Date contractuelle"), (19, "Fin prévisionnelle")]:
        ax.axvline(m, color=GREY, ls=":"); ax.text(m - .15, -.62, lab, fontsize=7.5, color=GREY, rotation=90, ha="right", va="top")
    ax.set_yticks(range(4)); ax.set_yticklabels(lanes); ax.set_ylim(3.6, -1.6); ax.set_xlabel("Mois depuis le démarrage"); ax.set_xlim(0, 31); ax.set_title("Roadmap stratégique du projet d'investissement (18 mois de construction + montée en charge)")
    save(fig, "c20_roadmap", "Roadmap stratégique", "mois", "couleur = voie de travail", "La montée en charge commence à M19 ; les jalons de revue M9 et M14 conditionnent la mise en service.", "Verrouiller les décisions de couverture de change et de pré-commercialisation avant M12.")


def c_governance(R):
    fig, ax = blank((11, 5.6))
    lv = [("CODIR / Sponsor", "Décisions > 250 kMAD, contingence, réserve de management\nRevue mensuelle (VAN, EAC, risques critiques)", NAVY, .76), ("Comité de pilotage", "Changements 50–250 kMAD, arbitrage délais/coûts\nHebdomadaire", BLUE, .54), ("Chef de projet + PMO", "Plan de management, EVM, registre des risques, reporting", TURQ, .32), ("Équipes : MOE, entreprises, HSE, qualité", "Exécution, contrôles, réunions de chantier hebdomadaires", GREEN, .1)]
    for t, d_, c, y in lv:
        box(ax, .05, y, .62, .18, "", fc=c); ax.text(.36, y + .13, t, ha="center", va="center", color="white", fontsize=10, fontweight="bold"); ax.text(.36, y + .06, d_, ha="center", va="center", color="white", fontsize=7.6)
    for y0, y1 in [(.76, .72), (.54, .50), (.32, .28)]: arrow(ax, .36, y0, .36, y1 + .0, c=NAVY)
    box(ax, .72, .76, .26, .18, "Banques / assureurs\nreporting trimestriel", fc=GREY, fs=8); box(ax, .72, .54, .26, .18, "Comité des changements\n(CCB)", fc=ORANGE, fs=8); box(ax, .72, .32, .26, .18, "PMIS (Excel / Dash)\nsource unique des KPI", fc="#8B5CF6", fs=8)
    ax.set_title("Diagramme de gouvernance du projet", fontweight="bold")
    save(fig, "c40_gouvernance", "Diagramme de gouvernance", "sans unité", "niveaux de décision du haut vers le bas", "Trois niveaux de décision avec seuils financiers explicites ; le PMIS est la source unique des indicateurs.", "Formaliser les délégations dans la charte et les rappeler dans chaque comité.")


def c_lifecycle(R):
    fig, ax = blank((12, 5.2)); ph = [("Études & Permis", 0, .17, BLUE), ("Terrassement & Fondations", .17, .15, TURQ), ("Structure & Enveloppe", .32, .2, GREEN), ("Second œuvre & Fluides", .52, .16, ORANGE), ("Équipements & WMS", .68, .16, "#8B5CF6"), ("Tests & Réception", .84, .14, RED)]
    for n, x, w, c in ph: box(ax, x + .005, .72, w - .01, .18, n.replace(" & ", " &\n"), fc=c, fs=8, bold=True)
    ax.text(.0, .95, "Phases du cycle de vie (ce que l'on construit)", fontsize=9, color=NAVY, fontweight="bold")
    ax.text(.0, .62, "Groupes de processus (comment on pilote) – s'enchaînent et se recouvrent dans chaque phase", fontsize=9, color=NAVY, fontweight="bold")
    for k, (g, c) in enumerate(zip(pmbok.GROUPS, [GREEN, BLUE, ORANGE, "#8B5CF6", RED])):
        y = .5 - k * .1; box(ax, .005, y, .99, .075, "", fc=c, alpha=.15, ec=c); ax.text(.01, y + .037, g, va="center", fontsize=8, color=NAVY, fontweight="bold")
        for n, x, w, _ in ph:
            ax.add_patch(Rectangle((x + .005, y + .015), w - .01, .045, fc=c, alpha=.25 + (.55 if (k == 1 and n.startswith("Études")) or (k == 2 and n[0] in "TSE") or (k == 3 and True) else 0) * .5))
    ax.set_title("Groupes de processus ≠ phases du cycle de vie : chaque phase mobilise les cinq groupes", fontweight="bold")
    save(fig, "c41_cycle_de_vie", "Cycle de vie du projet vs groupes de processus", "sans unité", "haut = phases, bandes = groupes de processus", "Les groupes de processus sont transversaux : la planification domine la phase d'études, l'exécution les phases de travaux, la surveillance et maîtrise toute la durée.", "Planifier les revues de fin de phase (gates) à l'intersection des groupes Surveillance et Clôture.")


def c_editions(R):
    import textwrap
    fig, ax = blank((12.5, 5.6)); rows = pmbok.EDITIONS; cols = [BLUE, TURQ, GREEN]
    for k, (n, st, d_) in enumerate(rows):
        x = .01 + k * .335; box(ax, x, .78, .3, .15, textwrap.fill(n, 26), fc=cols[k], fs=10, bold=True)
        ax.text(x + .005, .72, textwrap.fill(st, 40), ha="left", va="top", fontsize=8.6, color=NAVY, fontweight="bold")
        ax.text(x + .005, .50, textwrap.fill(d_, 46), ha="left", va="top", fontsize=8.8, color="#334155")
        if k < 2: arrow(ax, x + .3, .855, x + .335, .855, c=NAVY, lw=2)
    ax.set_title("Évolution du PMBOK® Guide : 6e (2017) → 7e (2021) → 8e (2025)", fontweight="bold")
    save(fig, "c42_editions_PMBOK", "Comparaison des éditions du PMBOK", "sans unité", "de gauche à droite : chronologie", "Le PMBOK passe d'une logique de processus (6e) à une logique de principes et de domaines de performance (7e, 8e), sans invalider les outils chiffrés (EVM, CPM) utilisés ici.", "Utiliser la 6e édition pour la rigueur des ITTO et les 7e/8e pour l'adaptation et la création de valeur.")


def c_architecture(R):
    fig, ax = blank((12, 5.4)); cols = [("Données sources", ["Hypothèses (MAD)", "40 activités", "25 risques", "8 fournisseurs", "15 parties prenantes"], BLUE), ("Moteur de calcul (Python)", ["CPM / PERT", "EVM", "Modèle financier", "Monte Carlo 10 000", "Optimisation (LP, CP-SAT)"], TURQ), ("Livrables", ["Excel PMIS (formules natives)", "PowerPoint", "Rapport Word / PDF", "Application Dash", "Visualisations SVG/HTML"], GREEN)]
    for k, (t, its, c) in enumerate(cols):
        x = .04 + k * .33; box(ax, x, .82, .28, .1, t, fc=c, fs=10, bold=True)
        for j, i in enumerate(its): box(ax, x + .01, .68 - j * .13, .26, .1, i, fc="#F1F5F9", tc=NAVY, fs=8.5, ec=c)
        if k < 2: arrow(ax, x + .285, .6, x + .325, .6, c=NAVY, lw=2.5)
    ax.text(.5, .02, "Source unique de vérité : les mêmes hypothèses alimentent tous les livrables ; contrôles d'audit croisés Excel ↔ Python", ha="center", color=NAVY, fontsize=9, fontweight="bold")
    ax.set_title("Architecture du système de pilotage (PMIS)", fontweight="bold")
    save(fig, "c43_architecture_PMIS", "Architecture du système de pilotage", "sans unité", "flux de gauche à droite", "L'architecture garantit la cohérence des chiffres entre livrables grâce à une source de données unique.", "Toute modification d'hypothèse doit passer par la feuille 02_Assumptions ou config.py, jamais directement dans un livrable.")


def c_interactions(R):
    fig, ax = blank((11, 6)); ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1, 1)
    ax.add_patch(FancyBboxPatch((-.3, -.09), .6, .18, boxstyle="round,pad=0,rounding_size=.03", fc=NAVY)); ax.text(0, 0, "INTÉGRATION\n(Chef de projet)", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    spokes = [("Approvisionnements\nretard livraison acier", -1.05, .7, ORANGE), ("Échéancier\n+3 mois de chantier", -.4, .85, BLUE), ("Coûts\nsurcoûts d'immobilisation", .45, .85, RED), ("Qualité\nrenforcement des fondations", 1.0, .45, GREEN), ("Risques\nnon-conformité géotechnique", 1.05, -.35, "#8B5CF6"), ("Parties prenantes\ninformer assureurs et direction", .2, -.85, TURQ), ("Périmètre\nchangement de lot", -1.0, -.55, GREY)]
    for t, x, y, c in spokes:
        ax.add_patch(FancyBboxPatch((x - .32, y - .09), .64, .18, boxstyle="round,pad=0,rounding_size=.03", fc=c)); ax.text(x, y, t, ha="center", va="center", color="white", fontsize=7.6)
        v = np.array([x, y]); u = v / np.linalg.norm(v); s0 = u * .2; e = v - u * .24
        arrow(ax, s0[0], s0[1], e[0], e[1], c=c, lw=2, rad=.1)
    ax.set_title("Interactions entre domaines : un changement se propage en cascade (exemple : retard de livraison d'acier)", fontweight="bold")
    save(fig, "c44_interactions", "Diagramme des interactions entre domaines", "sans unité", "flèches = propagation des impacts", "Un seul aléa (livraison d'acier) touche sept domaines ; dans le modèle chiffré il déplace la date de fin, le CAPEX final et la VAN.", "Évaluer chaque changement sur les dix domaines via le comité des changements, avec un chiffrage VAN.")


def c_delay_heat(R):
    d = R["acts"].copy(); d["slip"] = d.ES_act - d.ES; ph = PHASES; M = np.full((len(ph), 12), np.nan)
    fig, ax = plt.subplots(figsize=(11, 4.6))
    for i, p in enumerate(ph):
        sub = d[d.phase == p]
        for j, r in enumerate(sub.itertuples()):
            if j < 12: M[i, j] = r.slip
    im = ax.imshow(M, cmap=mcol.LinearSegmentedColormap.from_list("d", ["#F1F5F9", "#FDE68A", ORANGE, RED]), vmin=0, vmax=max(6, np.nanmax(M)), aspect="auto")
    for i, p in enumerate(ph):
        sub = d[d.phase == p]
        for j, r in enumerate(sub.itertuples()):
            if j < 12: ax.text(j, i, f"{r.id}\n{int(r.slip)}", ha="center", va="center", fontsize=6.5, color=NAVY)
    ax.set_yticks(range(len(ph))); ax.set_yticklabels([p.split("-")[1] for p in ph], fontsize=8); ax.set_xticks([]); ax.grid(False); plt.colorbar(im, label="Glissement du début (semaines)")
    ax.set_title("Heatmap des retards : glissement de la date de début par activité (semaines)")
    mx = d.slip.max()
    save(fig, "c46_heatmap_retards", "Heatmap des retards", "semaines", "rouge = glissement le plus fort", f"Le glissement atteint {int(mx)} semaines sur les activités situées après le permis ; il se propage le long du chemin critique et s'atténue sur les lots à marge.", "Traiter à la source (permis, sol) plutôt que de comprimer chaque activité aval.")


def c_progress(R):
    c = R["curves"]; fig, ax = plt.subplots(figsize=(9, 4.6)); ax.plot(c.month, 100 * c.pv / PMB, color=BLUE, lw=2.4, label="Avancement planifié (PV/BAC)"); ax.plot(c.month, 100 * c.ev / PMB, color=GREEN, lw=2.4, label="Avancement physique réel (EV/BAC)"); ax.plot(c.month, 100 * c.ac / PMB, color=ORANGE, lw=2, ls="--", label="Avancement financier (AC/BAC)")
    ax.set_xlabel("Mois"); ax.set_ylabel("% du BAC"); ax.set_title("Courbe d'avancement : physique vs financier vs planifié"); ax.legend(fontsize=8.5)
    ev = R["evm"]
    save(fig, "c47_courbe_avancement", "Courbe d'avancement", "% du BAC", "bleu = plan, vert = physique, orange = financier", f"À M9 : {pct(ev['pct_planned'])} planifié, {pct(ev['pct_complete'])} réalisé, {pct(ev['pct_spent'])} dépensé : l'écart entre dépense et avancement matérialise la perte d'efficience.", "Présenter ces trois courbes en tête du dashboard exécutif.")


def c_dashboard(R):
    ev = R["evm"]; ind = R["ind"]["Central"]; s = R["mc"]; fig = plt.figure(figsize=(14, 7.8)); fig.patch.set_facecolor("white")
    tiles = [("Budget (BAC)", fr(PMB / 1e6, 1) + " M", BLUE), ("EAC ré-estimé", fr(ev["EAC_selected"] / 1e6, 1) + " M", ORANGE), ("Avancement physique", pct(ev["pct_complete"]), GREEN), ("Avancement financier", pct(ev["pct_spent"]), ORANGE),
             ("CPI", fr(ev["CPI"], 3), ORANGE if ev["CPI"] < 1 else GREEN), ("SPI", fr(ev["SPI"], 3), ORANGE if ev["SPI"] < 1 else GREEN), ("VAN centrale", fr(ind["npv"] / 1e6, 1) + " M", GREEN), ("TRI / WACC", f"{pct(ind['irr'])} / {pct(ind['wacc'])}", BLUE), ("P(VAN < 0)", pct(s["p_npv_neg"], 0), RED), ("Risques critiques", f"{int((R['risks'].score>=15).sum())} → {int((R['risks'].score_res>=15).sum())}", RED)]
    for i, (t, v, c) in enumerate(tiles):
        ax = fig.add_axes([.02 + (i % 5) * .196, .82 - (i // 5) * .17, .185, .15]); ax.set_axis_off(); ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=.06", fc=NAVY, ec=c, lw=3, transform=ax.transAxes)); ax.text(.5, .66, v, ha="center", va="center", color="white", fontsize=17, fontweight="bold"); ax.text(.5, .22, t, ha="center", va="center", color="#CBD5E1", fontsize=9)
    ax1 = fig.add_axes([.05, .08, .28, .38]); c = R["curves"]; ax1.plot(c.month, c.pv / 1e6, color=BLUE, lw=2); ax1.plot(c.month, c.ev / 1e6, color=GREEN, lw=2); ax1.plot(c.month, c.ac / 1e6, color=ORANGE, lw=2); ax1.set_title("Courbes en S (M MAD)", fontsize=10)
    ax2 = fig.add_axes([.39, .08, .28, .38]); ax2.hist(R["mc_df"].npv / 1e6, bins=50, color=BLUE); ax2.axvline(0, color=RED); ax2.set_title("Monte Carlo : VAN (M MAD)", fontsize=10)
    ax3 = fig.add_axes([.73, .08, .24, .38]); t = R["tornado"].head(5).iloc[::-1]; ax3.barh(t.variable.str[:22], (t.npv_high - t.npv_low) / 1e6, color=TURQ); ax3.set_title("Sensibilité de la VAN (amplitude, M MAD)", fontsize=10); ax3.tick_params(axis="y", labelsize=7)
    fig.suptitle("Dashboard global de pilotage – état à M9 (données fictives)", fontweight="bold", color=NAVY, fontsize=14, y=.995)
    save(fig, "c37_dashboard_global", "Dashboard global de pilotage", "variés", "tuiles KPI + trois graphiques", "Le projet est légèrement en retard et en surcoût, reste dans la baseline avec contingence, mais la rentabilité est fragile (P(VAN<0) élevée).", "Utiliser ce dashboard comme page unique du comité de pilotage mensuel.")


ALL = [c_mindmap, c_matrix49, c_wbs, c_treemap, c_sunburst, c_gantt, c_pert, c_float, c_raci, c_radar, c_supp_compare, c_power, c_engage, c_stake_net, c_comm, c_ishikawa, c_whys, c_load, c_hist_res, c_trace, c_decision, c_roadmap, c_governance, c_lifecycle, c_editions, c_architecture, c_interactions, c_delay_heat, c_progress, c_dashboard]
