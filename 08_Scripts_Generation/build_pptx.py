"""Génère 01_Presentation/Presentation_PMBOK.pptx (40 diapositives, graphiques natifs modifiables, notes, navigation)."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import rcache
from ppt_lib import *
from models.config import *
from models import dataset as ds, pmbok, audit as AU, rules as RL

ROOT = rcache.ROOT; PNG = os.path.join(ROOT, "05_Visualisations", "PNG")
OUT = os.environ.get("PPT_OUT") or os.path.join(ROOT, "01_Presentation", "Presentation_PMBOK.pptx"); os.makedirs(os.path.dirname(OUT), exist_ok=True)
import numpy as _np
R = rcache.load(); ev = R["evm"]; C = R["ind"]["Central"]; P_ = R["ind"]["Pessimiste"]; O_ = R["ind"]["Optimiste"]; mc = R["mc"]; mc0 = R["mc0"]; rk = R["risks"]; AL = RL.evaluate(R)
_p80 = R["pert"]["mu"] + 0.8416 * R["pert"]["sd"]; RES_LO, RES_HI = int(round(R["pert"]["mu"] - R["T"])), int(round(_p80 - R["T"]))
_nc = R["base_cpm"][~R["base_cpm"].critical]; NC_N, NC_MIN, NC_MAX, NC_MED = len(_nc), int(_nc.TF.min()), int(_nc.TF.max()), int(_nc.TF.median())
_cov = {a for r in ds.REQUIREMENTS for a in r[3].split(",")}; COV_N = len(_cov); UNC_N = len(R["acts"]) - COV_N
_t = R["tree"]; BREAKEVEN = _t["cost_survey"] / (_t["bad_no_survey"] - _t["bad_survey"])

cat = {c["id"]: c for c in __import__("json").load(open(os.path.join(ROOT, "05_Visualisations", "chart_catalog.json"), encoding="utf-8"))}


def M(x, d=1): return f"{x / 1e6:,.{d}f}".replace(",", " ").replace(".", ",")
def pc(x, d=1): return f"{x * 100:.{d}f} %".replace(".", ",")
def nf(x, d=2): return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
def img(i): return os.path.join(PNG, i + ".png")


prs = new_prs(); SL = []; CH = ["Cadrage", "Audit", "Domaines", "Finance", "Risques", "Pilotage", "Conclusion"]


def S(title, section, sub=None, dark=False):
    s = blank(prs, dark); SL.append(s)
    if not dark: header(s, title, section, len(SL), sub=sub)
    return s


def chart_slide(cid, title, section, y_img=1.4, h_img=4.7, extra=None, sub=None, lec=None, act=None):
    s = S(title, section, sub); c = cat[cid]; image(s, img(cid), 0.5, y_img, 12.33, h_img)
    insight(s, lec or c["interpretation"], act or c["recommendation"]); notes(s, f"{c['title']} ({c['unit']}). {c['interpretation']} {c['recommendation']} Source : {c['source']}."); return s


# 1 ---------------------------------------------------------------- titre
s = S("", "", dark=True)
rect(s, 0, 0, 0.35, SH, fill=BLUE); rect(s, 0.35, 0, 0.08, SH, fill=CYAN)
text(s, 1.0, 1.2, 11, 0.4, "PROJET DE FIN DE MODULE – FINANCE D'INGÉNIERIE ET MANAGEMENT DE PROJET", size=13, bold=True, color=CYAN)
text(s, 1.0, 1.8, 11.3, 2.2, "Pilotage intégré et optimisation de la performance d'un projet d'investissement selon les 10 domaines du PMBOK®", size=38, bold=True, color=WHITE)
text(s, 1.0, 4.15, 11, 0.9, "Cas d'étude : construction d'un entrepôt logistique de 15 000 m² à Tanger – du diagnostic des documents existants à un système de pilotage automatisé (Investment Project Control System)", size=17, color="CBD5E1")
text(s, 1.0, 5.55, 8, 0.4, "Mohamed Youssef Benchrif", size=18, bold=True, color=WHITE); text(s, 1.0, 5.95, 8, 0.4, "Encadrant : Prof. Rachid EL FELLAHI", size=14, color="CBD5E1"); text(s, 1.0, 6.35, 8, 0.4, "Décembre 2026", size=14, color="CBD5E1")
text(s, 1.0, 6.9, 11.5, 0.4, "Données fictives à visée pédagogique – PMBOK® est une marque du Project Management Institute (PMI).", size=10, color="94A3B8", italic=True)
notes(s, "Présentation de synthèse du projet : audit de deux documents existants (diaporama de 21 diapositives et rapport Word), reconstruction d'un modèle intégré (Python comme source unique de vérité, classeur Excel PMIS, application Plotly Dash) et pilotage du projet selon les dix domaines du PMBOK 6e édition. Toutes les données chiffrées sont fictives et clairement signalées comme telles.")

# 2 ---------------------------------------------------------------- synthèse exécutive
s = S("Synthèse exécutive : un projet rentable mais fragile, à piloter sur trois leviers", "Cadrage")
kp = [(f"+{M(C['npv'])} M MAD", "VAN centrale (WACC " + pc(C["wacc"]) + ")", GREEN), (pc(C["irr"]), f"TRI – supérieur au WACC de {pc(C['wacc'])}", BLUE), (f"{nf(ev['CPI'])} / {nf(ev['SPI'])}", "CPI / SPI au mois 9 : dérive coût et délai", ORANGE),
      (f"{M(ev['EAC_selected'])} M", f"EAC ascendant vs baseline {M(COST_BASELINE, 0)} M MAD", BLUE), (pc(mc["p_npv_neg"], 0), "P(VAN < 0) – Monte Carlo conditionné au mois 9", ORANGE), (f"{int((AL.status == 'CRITIQUE').sum())}", "alertes critiques sur 18 règles déterministes", RED)]
for i, (v, l, c_) in enumerate(kp): kpi(s, 0.5 + (i % 3) * 4.15, 1.35 + (i // 3) * 1.3, 3.95, 1.15, v, l, c_)
bullets(s, 0.5, 4.05, 12.3, 2.1, [f"Rentabilité : la VAN reste positive au scénario central ({M(C['npv'])} M MAD) mais devient négative au scénario pessimiste ({M(P_['npv'])} M MAD) ; DSCR minimal {nf(C['dscr_min'])} (covenant 1,20).",
                                   f"Délais : le CPM donne {int(R['T'])} semaines mais la probabilité de les tenir n'est que de {pc(R['pert']['p_on_time'])} (PERT) ; fin prévisionnelle à {R['state']['T_forecast']:.0f} semaines (permis +3 sem., purges de sol +1 sem.).",
                                   f"Coûts : EAC {M(ev['EAC_selected'])} M MAD, soit {pc(ev['EAC_selected'] / BAC_ if False else ev['EAC_selected'] / PMB - 1)} au-dessus du BAC mais sous la baseline ; la contingence P80 requise ({M(mc['contingency_p80'])} M) dépasse la contingence prévue ({M(CONTINGENCY, 0)} M).",
                                   "Qualité : conformité au premier contrôle de 89,6 % et Cpk du béton de 0,81 : points d'attention prioritaires avant la phase de structure."], size=13.5)
insight(s, "le projet crée de la valeur au scénario central mais avec une marge de sécurité étroite : la rentabilité dépend surtout du prix de location et de l'occupation.", "sécuriser le prix (pré-commercialisation), relever la contingence au niveau P80 et traiter les 4 alertes critiques avant le prochain comité.")
notes(s, "Cette diapositive résume les messages à retenir. Les six cartes sont calculées par le modèle unique et reprises à l'identique dans Excel (Accueil) et dans l'application Dash. Les quatre alertes critiques sont : probabilité de tenir 78 semaines, EMV résiduelle supérieure à la contingence restante, conformité au premier contrôle et capabilité du béton.")

# 3 ---------------------------------------------------------------- sommaire navigable
s = S("Sommaire", "Cadrage"); TOC = s
chap = [("1. Cadrage et audit des documents existants", "diapos 2 – 7", 2), ("2. Les dix domaines PMBOK® appliqués au cas : périmètre, délais, ressources, coûts, qualité", "diapos 8 – 18 et 29", 8), ("3. Finance d'investissement : WACC, flux, scénarios, sensibilité", "diapos 19 – 23", 19),
        ("4. Risques : EMV, Monte Carlo, arbre de décision", "diapos 24 – 28", 24), ("5. Achats, parties prenantes, communication", "diapos 30 – 32", 30), ("6. Pilotage : alertes, tableaux de bord, interactions, feuille de route", "diapos 33 – 36", 33), ("7. Validation, conclusion, références, annexes", "diapos 37 – 40", 37)]
TOC_LINKS = []
for i, (t, p, tgt) in enumerate(chap):
    b = rect(s, 0.8, 1.45 + i * 0.7, 11.7, 0.58, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15); rect(s, 0.8, 1.45 + i * 0.7, 0.12, 0.58, fill=PALETTE[i % 8])
    text(s, 1.1, 1.45 + i * 0.7, 9.6, 0.58, t, size=15, bold=True, color=NAVY, anchor="m"); text(s, 10.5, 1.45 + i * 0.7, 1.9, 0.58, p, size=11, color=GREY, anchor="m", align="r"); TOC_LINKS.append((b, tgt))
text(s, 0.8, 6.45, 11.7, 0.4, "Cliquer sur un chapitre pour y accéder ; le bouton ⌂ en bas de chaque diapositive revient à ce sommaire.", size=11, color=GREY, italic=True)
notes(s, "Sommaire navigable : chaque bandeau est un lien interne vers le premier slide du chapitre. Les boutons de navigation en pied de page (précédent, sommaire, suivant) sont présents sur toutes les diapositives de contenu.")

# 4 ---------------------------------------------------------------- audit : anomalies
s = S("Audit des documents existants : 13 anomalies, dont 2 critiques", "Audit")
an = pd.DataFrame(AU.ANOMALIES, columns=["id", "gravite", "source", "constat", "correction"]); gc = an.gravite.value_counts()
for i, (g, c_) in enumerate([("Critique", RED), ("Majeure", ORANGE), ("Moyenne", "EAB308"), ("Mineure", GREEN)]): kpi(s, 0.5 + i * 1.62, 1.35, 1.5, 0.95, str(int(gc.get(g, 0))), g + ("s" if g != "Moyenne" else "s").replace("Majeures", "Majeures"), c_)
rows = [["Id", "Gravité", "Constat (extrait)"]] + [[r.id, r.gravite, r.constat[:150] + ("…" if len(r.constat) > 150 else "")] for r in an.itertuples() if r.gravite in ("Critique", "Majeure")][:7]
table(s, 0.5, 2.5, 7.4, 3.6, rows, col_w=[0.7, 1.1, 8], size=9.5, status_col=1, align=["c", "c", "l"])
bullets(s, 8.2, 1.35, 4.65, 4.8, ["Trois budgets incompatibles : 8–12 M€, 5–12 M DH et 5 M DH dans les calculs (≈ 333 DH/m²).", "3 VAN sur 6 du tableau de sensibilité sont fausses ; un TRI sur deux aussi.", "Horizon 10 ans annoncé, 5 ans calculé ; WACC « estimé » sans calcul.", "EVM : une seule formule d'EAC, EV et AC obtenues par coefficients arbitraires.", "Deux structures de CAPEX et deux matrices de risques différentes.", "Cadre réglementaire mélangé (France / Maroc)."], size=12.5)
insight(s, "les calculs d'origine ne permettent pas de décider : le budget, la chronologie et les flux ne sont pas construits.", "rebaser le budget (80 M MAD + 10 % de contingence), reconstruire les flux et auditer le cas d'origine séparément (feuille Audit_Initial).")
notes(s, "Audit systématique des 21 diapositives et du rapport. Les 13 anomalies sont numérotées A01 à A13 et recensées dans la feuille Audit_Initial du classeur Excel, avec la correction apportée. Les deux anomalies critiques (A01 budget, A02 sensibilité) remettent en cause toutes les conclusions chiffrées du dossier d'origine.")

# 5 ---------------------------------------------------------------- audit : sensibilité
s = S("Recalcul exact du tableau de sensibilité d'origine (cas 5 M DH)", "Audit")
sd = R["audit_sens"]
chart(s, "col", 0.5, 1.3, 7.6, 4.8, sd.scenario, {"VAN publiée (DH)": sd.doc_van, "VAN recalculée (DH)": sd.van}, colors=[GREY, BLUE], fmt='#,##0', title="VAN du document vs recalcul (DH)", size=9, gap=40, overlap=-10)
rows = [["Cas", "Publiée", "Recalculée", "Statut"]] + [[r.scenario[:28], f"{r.doc_van:,.0f}".replace(",", " "), f"{r.van:,.0f}".replace(",", " "), r.status] for r in sd.itertuples()]
table(s, 8.3, 1.45, 4.55, 3.2, rows, col_w=[3, 1.6, 1.6, 1.2], size=9.5, status_col=3, align=["l", "r", "r", "c"])
text(s, 8.3, 4.75, 4.5, 1.3, "Cas d'origine exact : VAN " + f"{AU.npv(0.10, AU.CF0):,.0f}".replace(",", " ") + " DH, TRI " + pc(AU.irr(AU.CF0)) + ", délai simple 3,63 ans, actualisé 4,69 ans, IP 1,058. Point mort du CAPEX +5,79 %, des flux −5,47 %.", size=11.5, color=DGREY)
insight(s, "3 VAN sur 6 sont fausses (flux −10 % : −239 463 DH et non −42 300 ; taux 12 % : la VAN reste positive). Le projet d'origine est donc plus robuste au taux, mais plus fragile aux flux.", "ne jamais publier de sensibilité sans recalcul indépendant ; toutes les VAN du nouveau modèle sont vérifiées par deux méthodes (tableau et forme fermée).")
notes(s, "Le cas d'origine (5 M DH, flux 1,2 à 1,5 M DH sur 5 ans) est reproduit en formules dans Excel puis comparé aux valeurs publiées. L'écart de plus de 2 000 DH est considéré comme une erreur.")

# 6 ---------------------------------------------------------------- cas d'étude & hypothèses
s = S("Cas d'étude et hypothèses de référence (fictives) : budget rebasé à 88 M MAD", "Cadrage")
rows = [["Paramètre", "Valeur", "Remarque"], ["Surface / durée", "15 000 m² / 18 mois (78 sem.)", "démarrage le 5 janv. 2026"], ["Budget des lots (BAC)", "80,0 M MAD", "rebasé : 333 DH/m² était irréaliste"], ["Contingence", "8,0 M MAD (10 %)", "risques identifiés"], ["Baseline des coûts", "88,0 M MAD", "BAC + contingence"], ["Réserve de management", "2,0 M MAD", "hors baseline ; enveloppe 90 M"],
        ["Financement", "55 % dette / 45 % fonds propres", "taux 6 %, 1 an de différé"], ["WACC (CAPM + Hamada)", pc(R["wacc"]["wacc"], 2), f"ke {pc(R['wacc']['ke'])}, β levier {nf(R['wacc']['beta_l'])}"], ["Impôt sur les sociétés", "20 %", "hypothèse à valider (loi de finances)"], ["Exploitation", "10 ans + valeur résiduelle", "montée en charge 55→100 %"], ["Mois d'état du suivi", "Mois 9 (semaine 39)", "pour l'EVM et le Monte Carlo"]]
table(s, 0.5, 1.4, 7.8, 4.6, rows, col_w=[2.2, 2.6, 3], size=11, bold_first_col=True)
chart(s, "doughnut", 8.5, 1.35, 4.3, 3.1, ["Études & PM", "Gros œuvre", "Second œuvre", "Équipements & WMS"], {"Parts CBS": [CBS_SHARE[k] for k in ("ETU", "GO", "SO", "EQP")]}, colors=[CYAN, BLUE, GREEN, ORANGE], title="CBS : parts du budget des lots", legend=True, size=9)
rect(s, 8.5, 4.55, 4.35, 1.5, fill="FEF3C7", line="FCD34D", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08); text(s, 8.6, 4.6, 4.15, 1.4, ["Décision de cadrage (non demandée à l'étudiant) :", "les trois budgets du dossier d'origine étant incompatibles, le budget a été rebasé ; le cas à 5 M DH est conservé et audité à part."], size=11, color="92400E")
insight(s, "88 M MAD ≈ 8,1 M€, cohérent avec la fourchette 8–12 M€ de la diapositive 3 du dossier d'origine.", "faire valider par le sponsor le rebasage du budget, le taux d'IS et les tarifs de location, qui restent des hypothèses fictives.")
notes(s, "Toutes les hypothèses sont centralisées dans la feuille Hypotheses (cellules jaunes) et dans models/config.py pour Python. L'impôt de 20 % est signalé « à valider ». Les données sont fictives : elles servent à démontrer la méthode, pas à évaluer un projet réel.")

# 7 ---------------------------------------------------------------- PMBOK 6/7/8
chart_slide("c42_editions_PMBOK", "PMBOK® 6, 7 et 8 : choix de la 6e édition comme référentiel principal", "Cadrage", lec="la 6e édition organise 49 processus en 5 groupes et 10 domaines de connaissances ; les 7e et 8e éditions raisonnent par principes et domaines de performance.", act="conserver la structure 49×10×5 pour tracer les calculs, tout en adoptant les principes de valeur et d'adaptation des éditions récentes (détails de la 8e à vérifier dans le guide publié).")

# 8 ---------------------------------------------------------------- matrice 49
chart_slide("c02_matrice_49_processus", "Matrice des 49 processus : 10 domaines × 5 groupes de processus", "Domaines")
# 9 ---------------------------------------------------------------- architecture
s = S("Architecture du système de pilotage : un modèle unique, quatre restitutions", "Cadrage"); image(s, img("c43_architecture_PMIS"), 0.5, 1.35, 8.2, 4.8)
bullets(s, 8.9, 1.4, 3.95, 4.7, ["Source unique : package Python models/ (CPM, EVM, finance, Monte Carlo).", "Excel PMIS : 32 feuilles, formules natives, 216 noms définis, scénario à liste déroulante.", "Application Plotly Dash : 16 modules, mêmes règles de calcul.", "PowerPoint et Word alimentés par le même dictionnaire de résultats.", "139 contrôles automatiques Excel ↔ Python (écart < 10⁻⁶)."], size=12.5)
insight(s, "chaque indicateur n'est calculé qu'une fois dans le code et recalculé indépendamment dans Excel : toute divergence est détectée.", "ne jamais saisir un chiffre à la main dans un livrable : le régénérer depuis le modèle.")
notes(s, "L'architecture sépare les données (CSV, Excel), le noyau de calcul (Python) et les restitutions. Le système n'utilise pas d'IA générative : les alertes sont des règles déterministes documentées (feuille Alertes, models/rules.py).")

# 10 ---------------------------------------------------------------- intégration
s = S("Intégration : charte, contrôle intégré des changements et décisions", "Domaines")
chg = pd.DataFrame(ds.CHANGES, columns=["id", "sem", "obj", "cout", "delai", "statut", "decideur"]); appr = chg[chg.statut == "Approuvé"]
chart(s, "bar", 0.5, 1.3, 6.9, 4.7, [f"{r.id} – {r.obj}" for r in chg.itertuples()], {"Impact coût (MAD)": chg.cout}, colors=[BLUE], fmt="#,##0", labels=True, label_fmt="#,##0", title="Demandes de changement : impact coût (MAD)", legend=False, size=9, gap=40)
kpi(s, 7.7, 1.35, 2.55, 1.05, f"{M(appr.cout.sum(), 2)} M", "coût des changements approuvés", BLUE); kpi(s, 10.35, 1.35, 2.5, 1.05, pc(appr.cout.sum() / CONTINGENCY, 0), "de la contingence absorbée", GREEN)
bullets(s, 7.7, 2.6, 5.1, 3.5, ["Charte (4.1) : objectif +40 % de capacité, périmètre, jalons calculés par le CPM, critères de succès chiffrés.", f"{len(chg)} demandes de changement, {len(appr)} approuvées, décisions tracées au journal ({len(ds.DECISIONS)} décisions).", "Plan de gestion des bénéfices : capacité de stockage ×1,4, conformité ≥ 95 %, VAN > 0.", "Un CCB arbitre tout changement avant consommation de la contingence."], size=12.5)
insight(s, f"les changements approuvés consomment {pc(appr.cout.sum() / CONTINGENCY, 0)} de la contingence avant la moitié du chantier.", "instaurer un seuil d'escalade : tout changement > 250 kMAD passe en CCB avec avis du PMO.")
notes(s, "Le domaine Intégration relie les autres : une demande de changement modifie le périmètre (WBS), le coût (EVM), le délai (CPM) et le risque (registre). L'onglet Registres du classeur Excel contient les formules de suivi (SUMIF des changements approuvés).")

# 11 ---------------------------------------------------------------- WBS / périmètre
chart_slide("c03_WBS", "Périmètre : WBS hiérarchique de 40 lots et traçabilité des exigences", "Domaines", lec=f"40 lots répartis en 6 phases ; les 22 exigences sont toutes tracées vers au moins un lot ({COV_N} lots en portent, {UNC_N} n'en portent aucune propre : études, appels d'offres, fabrication).", act="geler la baseline de périmètre et traiter toute évolution par demande de changement.")
# 12 ---------------------------------------------------------------- Gantt
chart_slide("c06_gantt", "Échéancier : Gantt baseline et prévisionnel, chemin critique en rouge", "Domaines")
# 13 ---------------------------------------------------------------- PERT
s = S("Échéancier : réseau PERT/CPM et probabilité de tenir le délai", "Domaines"); image(s, img("c07_reseau_PERT_CPM"), 0.5, 1.35, 8.4, 4.75)
kpi(s, 9.1, 1.35, 3.75, 1.0, f"{int(R['T'])} semaines", "durée baseline (CPM), 15 activités critiques", BLUE); kpi(s, 9.1, 2.5, 3.75, 1.0, f"{nf(R['pert']['mu'], 1)} sem. (σ {nf(R['pert']['sd'], 1)})", "durée espérée PERT du chemin critique", ORANGE); kpi(s, 9.1, 3.65, 3.75, 1.0, pc(R["pert"]["p_on_time"]), "P(fin ≤ 78 semaines)", RED); kpi(s, 9.1, 4.8, 3.75, 1.0, f"{R['state']['T_forecast']:.0f} sem.", "fin prévisionnelle (CPM sur réel)", ORANGE)
insight(s, f"le CPM déterministe ({int(R['T'])} sem.) est optimiste : en tenant compte de l'incertitude, la date P80 est d'environ {nf(R['pert']['mu'] + 0.8416 * R['pert']['sd'], 0)} semaines.", f"annoncer une date P80 au client et protéger le chemin critique par une réserve de délai de {RES_LO} à {RES_HI} semaines (P50 à P80).")
notes(s, "La loi bêta-PERT donne te = (O+4M+P)/6 et σ² = ((P−O)/6)². La somme des variances du chemin critique fournit la probabilité de tenir 78 semaines par approximation normale. Le CPM est calculé en Excel par références directes (aucune circularité) et vérifié contre Python.")
# 14 ---------------------------------------------------------------- marges + optimisation
s = S("Optimisation du délai : marges, nivellement des ressources et crashing", "Domaines"); image(s, img("c08_marges"), 0.5, 1.35, 7.4, 4.75)
cw = {k: v for k, v in R["crash"]["crash_weeks"].items() if v > 0}
bullets(s, 8.1, 1.4, 4.75, 4.7, ["Marge totale = LS − ES ; marge libre = ES du successeur − EF.", f"Nivellement sous contraintes de ressources (CP-SAT, OPTIMAL) : durée {R['leveling']['makespan']} semaines contre 78 sans contrainte.", f"Crashing par programmation linéaire : −4 semaines (78 → 74) pour {R['crash']['cost'] / 1e3:,.0f} kMAD en accélérant " + ", ".join(cw) + " d'une semaine.".replace(",", " "), "Fast-tracking possible : recouvrement études d'exécution / appels d'offres des lots.", f"Les {NC_N} activités non critiques disposent de {NC_MIN} à {NC_MAX} semaines de marge (médiane {NC_MED})."], size=12.5)
insight(s, "réduire de 4 semaines coûte environ 0,12 M MAD, soit une fraction du coût d'un mois de retard (0,35 M MAD par mois de retard).", "lancer immédiatement le crashing des activités A03, D05, F02 et F03 et réserver la marge au permis de construire.")
notes(s, "Le crashing est un programme linéaire (SciPy HiGHS) : minimiser le surcoût sous contrainte de précédence et de limite de compression par activité. Le nivellement est un RCPSP résolu par OR-Tools CP-SAT ; les deux modèles sont exécutés en Python et leurs résultats exposés dans l'application Dash et dans le rapport (non recalculés dynamiquement dans Excel).")

# 15 ---------------------------------------------------------------- ressources
s = S("Ressources : charge hebdomadaire, surcharges et matrice RACI", "Domaines"); image(s, img("c23_heatmap_ressources"), 0.5, 1.35, 6.2, 4.75); image(s, img("c17_matrice_RACI"), 6.85, 1.35, 6.0, 4.75)
insight(s, cat["c23_heatmap_ressources"]["interpretation"][:260], cat["c17_matrice_RACI"]["recommendation"][:200]); notes(s, cat["c23_heatmap_ressources"]["interpretation"] + " " + cat["c17_matrice_RACI"]["interpretation"])

# 16 ---------------------------------------------------------------- budget par phase
s = S("Coûts : budget par phase, baseline et enveloppe de financement", "Domaines"); a = R["acts"]; ph = a.groupby("phase").budget.sum()
chart(s, "col", 0.5, 1.3, 7.4, 4.8, [p.split("-", 1)[1] for p in ph.index], {"Budget (MAD)": ph.values}, colors=[BLUE], fmt='#,##0.0,,"M"', labels=True, label_fmt='#,##0.0,,"M"', title="Budget par phase du cycle de vie (M MAD)", legend=False, size=9)
rows = [["Niveau", "M MAD"], ["Budget des lots (BAC)", M(PMB)], ["+ Contingence (10 %)", M(CONTINGENCY)], ["= Baseline des coûts", M(COST_BASELINE)], ["+ Réserve de management", M(MGMT_RESERVE)], ["= Enveloppe de financement", M(FUNDING)], ["EAC ascendant (mois 9)", M(ev["EAC_selected"])], ["Coût final MC – P80", M(float(R["mc_df"].final_cost.quantile(.8)))]]
table(s, 8.1, 1.45, 4.75, 3.2, rows, col_w=[3.2, 1.3], size=11, align=["l", "r"], bold_first_col=True)
text(s, 8.1, 4.75, 4.7, 1.3, "Aucun double comptage : les frais financiers sont dans le WACC et non dans les flux ; les intérêts intercalaires sont capitalisés dans la dette (feuille Financement).", size=11.5, color=GREY, italic=True)
insight(s, "la contingence de 8 M MAD (10 %) couvre l'EAC actuel (82,7 M) mais pas le coût P80 de la simulation (88,5 M).", "décider une contingence cible à P80 (≈ 8,5 M) et sanctuariser la réserve de management de 2 M.")
notes(s, "Les budgets par lot sont arrondis au millier et l'écart d'arrondi est absorbé par une ligne d'ajustement signalée dans le WBS (contrôle CtrlBudget). La baseline des coûts inclut la contingence, pas la réserve de management.")

# 17 ---------------------------------------------------------------- EVM courbes
s = S("EVM : courbes en S et dérive à la fin du mois 9", "Domaines"); cv = R["curves"]
chart(s, "line", 0.5, 1.3, 8.2, 4.8, [int(m) for m in cv.month], {"PV": (cv.pv / 1e6), "EV": (cv.ev / 1e6).where(cv.month <= 9), "AC": (cv.ac / 1e6).where(cv.month <= 9)}, colors=[BLUE, GREEN, RED], fmt="0", title="PV, EV et AC cumulés (M MAD)", size=10, ytitle="M MAD", markers=False)
kpi(s, 8.95, 1.35, 1.9, 1.0, M(ev["PV"]), "PV (M MAD)", BLUE); kpi(s, 10.95, 1.35, 1.9, 1.0, M(ev["EV"]), "EV (M MAD)", GREEN); kpi(s, 8.95, 2.5, 1.9, 1.0, M(ev["AC"]), "AC (M MAD)", RED); kpi(s, 10.95, 2.5, 1.9, 1.0, M(ev["CV"]), "CV = EV − AC", ORANGE)
kpi(s, 8.95, 3.65, 1.9, 1.0, nf(ev["CPI"]), "CPI", ORANGE); kpi(s, 10.95, 3.65, 1.9, 1.0, nf(ev["SPI"]), "SPI", ORANGE); text(s, 8.95, 4.8, 3.9, 1.2, f"Avancement : planifié {pc(ev['pct_planned'])}, réalisé {pc(ev['pct_complete'])}, dépensé {pc(ev['pct_spent'])} du BAC.", size=12, color=DGREY)
insight(s, f"à M9 le projet dépense plus (AC {M(ev['AC'])} M) et avance moins (EV {M(ev['EV'])} M) que prévu (PV {M(ev['PV'])} M) : CPI {nf(ev['CPI'], 3)}, SPI {nf(ev['SPI'], 3)}.", "reporting mensuel ; plan correctif si l'EAC dépasse 88 M MAD ; ne pas consommer la réserve de management sans accord du sponsor."); notes(s, cat["c10_courbes_en_S"]["interpretation"] + " La PV suit une courbe en S par lot (interpolation linéaire entre début et fin planifiés) ; EV = budget × avancement ; AC = EV × k réel du lot.")
# 18 ---------------------------------------------------------------- EVM prévisions
s = S("EVM : quatre estimations à l'achèvement et indice TCPI", "Domaines")
vals = {"BAC / CPI (typique)": ev["EAC_typical"], "AC + BAC − EV (atypique)": ev["EAC_atypical"], "AC + (BAC−EV)/(CPI·SPI)": ev["EAC_cpi_spi"], "Ré-estimation ascendante (retenue)": ev["EAC_bottom_up"]}
chart(s, "bar", 0.5, 1.3, 7.2, 4.0, list(vals), {"EAC (M MAD)": [v / 1e6 for v in vals.values()]}, colors=[CYAN], fmt="0", labels=True, label_fmt="0.0", title="EAC par méthode (M MAD) – BAC 80 · baseline 88", legend=False, size=10, vmin=0, gap=40)
rows = [["Indicateur", "Valeur", "Lecture"], ["VAC (retenu)", f"{M(ev['VAC_bottom_up'])} M", "dépassement de 2,7 M sur BAC"], ["TCPI / BAC", nf(ev["TCPI_BAC"]), "≤ 1,05 : rattrapage réaliste"], ["TCPI / EAC", nf(ev["TCPI_EAC"]), "performance requise sur le reste"], ["Contingence restante", f"{M(ev['contingency_left'])} M", pc(ev["contingency_used"] / CONTINGENCY, 0) + " consommée"], ["Fin prévisionnelle", f"{R['state']['T_forecast']:.0f} sem.", "+4 semaines vs baseline"]]
table(s, 7.9, 1.4, 4.95, 3.0, rows, col_w=[1.8, 1.1, 2.4], size=10.5, bold_first_col=True)
text(s, 7.9, 4.55, 4.9, 1.5, "EV, AC et reste à faire sont construits lot par lot (40 activités) à partir de l'avancement physique – et non de coefficients arbitraires comme dans le dossier d'origine.", size=11.5, color=GREY, italic=True)
insight(s, "les trois méthodes automatiques vont de 81,8 à 88,3 M MAD ; la ré-estimation ascendante (82,7 M) est retenue car elle intègre les causes connues de dérive.", "suivre l'EAC chaque mois ; déclencher le plan correctif si l'EAC dépasse 88 M MAD (baseline) ou le CPI passe sous 0,90.")
notes(s, "Les quatre variantes d'EAC sont dans la feuille EVM : typique (dérive qui se poursuit), atypique (écart ponctuel), CPI×SPI (dérive coût et délai) et ascendante (reste à faire ré-estimé par lot avec un coefficient de dérive prévisionnel k).")

# 19 ---------------------------------------------------------------- WACC & financement
s = S("Finance : WACC, structure de financement et emplois-ressources", "Finance"); w = R["wacc"]
rows = [["Composante", "Valeur"], ["Taux sans risque / prime de risque marché", f"{pc(FIN['rf'])} / {pc(FIN['erp'])}"], ["β désendetté → β levier (Hamada)", nf(w["beta_l"])], ["Coût des fonds propres ke", pc(w["ke"])], ["Coût de la dette (avant / après IS)", f"{pc(w['kd'])} / {pc(w['kd_after_tax'])}"], ["Structure cible D/V – E/V", "55 % – 45 %"], ["WACC de base", pc(w["wacc"], 2)], ["WACC appliqué P / C / O", f"{pc(P_['wacc'])} / {pc(C['wacc'])} / {pc(O_['wacc'])}"]]
table(s, 0.5, 1.4, 6.4, 3.6, rows, col_w=[3.8, 2.4], size=11.5, bold_first_col=True, align=["l", "r"])
chart(s, "doughnut", 7.2, 1.3, 5.6, 3.9, ["Dette (IDC inclus)", "Fonds propres"], {"Ressources": [C["debt0"], C["equity"]]}, colors=[BLUE, GREEN], title=f"Ressources de financement : {M(C['debt0'] + C['equity'])} M MAD", size=11)
text(s, 0.5, 5.1, 6.4, 1.0, f"Intérêts intercalaires capitalisés : {M(C['idc'], 2)} M MAD ; frais de dossier : {M(C['fee'], 2)} M MAD ; dette à la mise en service : {M(C['debt0'])} M MAD.", size=11.5, color=GREY, italic=True)
insight(s, "le WACC de 10,17 % (CAPM, structure cible) remplace l'« estimation » de 10 % du dossier ; il varie de 9,6 % à 11,5 % selon le scénario.", "faire valider le coût de la dette et la prime de risque pays par la banque et la direction financière.")
notes(s, "WACC = E/V × ke + D/V × kd × (1−t). ke est obtenu par le CAPM avec β désendetté relevé par la formule de Hamada. Le taux appliqué au scénario ajoute le décalage de coût de la dette (kd_shift) et un décalage de WACC propre au scénario.")

# 20 ---------------------------------------------------------------- flux
s = S("Flux de trésorerie libres et rentabilité du scénario central", "Finance"); cf = R["cf"]["Central"]; op = cf[cf.kind != "capex"].reset_index(drop=True)
chart(s, "col", 0.5, 1.3, 7.6, 4.8, [f"A{i+1}" for i in range(len(op))], {"FCF annuel (M MAD)": op.fcf / 1e6, "Cumul de trésorerie du projet (M MAD)": (cf.cum.iloc[len(cf) - len(op):] / 1e6).values}, colors=[BLUE, ORANGE], fmt="0", title="Flux d'exploitation et cumul (M MAD) – après CAPEX de " + M(C["capex"]) + " M", size=9, gap=50, overlap=-10)
for i, (v, l, c_) in enumerate([(f"+{M(C['npv'])} M", "VAN", GREEN), (pc(C["irr"]), "TRI (XIRR)", BLUE), (nf(C["pi"]), "Indice de profitabilité", BLUE), (f"{nf(C['payback'], 1)} / {nf(C['payback_disc'], 1)} ans", "Récupération simple / actualisée", ORANGE), (pc(C["roic_y4"]), "ROIC année 4", CYAN), (pc(C["ebitda_margin_y4"], 0), "Marge d'EBITDA année 4", CYAN)]):
    kpi(s, 8.3 + (i % 2) * 2.3, 1.35 + (i // 2) * 1.25, 2.2, 1.1, v, l, c_)
insight(s, "la VAN est positive (+9,0 M) avec un TRI de 11,8 % supérieur au WACC ; le délai actualisé (9,6 ans) consomme presque tout l'horizon de 10 ans.", "sécuriser des baux longs (≥ 8 ans) : sans valeur résiduelle ni prolongation, la marge de sécurité est faible.")
notes(s, "Modèle mensuel pendant 18 mois de construction puis annuel sur 10 ans. FCF = EBITDA − impôt − variation de BFR − CAPEX + valeur terminale. La VAN est actualisée avec t = jours/365 ; le TRI est un XIRR sur les mêmes dates. Un contrôle compare la VAN du tableau détaillé à la VAN en forme fermée (SUMPRODUCT).")

# 21 ---------------------------------------------------------------- scénarios
s = S("Trois scénarios financiers : de −30 à +30 M MAD", "Finance"); sc = ["Pessimiste", "Central", "Optimiste"]
chart(s, "col", 0.5, 1.3, 5.8, 4.8, sc, {"VAN (M MAD)": [R["ind"][k]["npv"] / 1e6 for k in sc]}, colors=[BLUE], fmt="0", labels=True, label_fmt="0.0", title="VAN par scénario (M MAD)", legend=False, size=11, gap=60)
rows = [["Indicateur", "Pessimiste", "Central", "Optimiste"], ["CAPEX (M MAD)"] + [M(R["ind"][k]["capex"]) for k in sc], ["WACC"] + [pc(R["ind"][k]["wacc"]) for k in sc], ["TRI"] + [pc(R["ind"][k]["irr"]) for k in sc], ["Indice de profitabilité"] + [nf(R["ind"][k]["pi"]) for k in sc], ["Récupération (ans)"] + [nf(R["ind"][k]["payback"], 1) for k in sc],
        ["Actualisée (ans)"] + [("jamais" if np.isnan(R["ind"][k]["payback_disc"]) else nf(R["ind"][k]["payback_disc"], 1)) for k in sc], ["DSCR minimal"] + [nf(R["ind"][k]["dscr_min"]) for k in sc], ["TRI actionnaires"] + [pc(R["ind"][k]["irr_equity"]) for k in sc]]
table(s, 6.5, 1.4, 6.35, 3.6, rows, col_w=[2.2, 1.4, 1.2, 1.4], size=11, bold_first_col=True, align=["l", "r", "r", "r"])
insight(s, f"au scénario pessimiste le DSCR tombe à {nf(P_['dscr_min'])} (covenant 1,20) et la dette ne serait pas servie : le risque est financier avant d'être économique.", "négocier avec la banque un covenant adapté et un différé plus long, et prévoir un soutien des actionnaires (garantie de complétion).")
notes(s, "Les trois scénarios sont des modèles complets (pas des multiplicateurs de la VAN) : CAPEX, retard de mise en service, prix, volume, opex, valeur résiduelle, décalage de WACC et de coût de la dette. Le tableau de synthèse est identique dans Excel (feuille Scenarios), Python et Dash.")

# 22 ---------------------------------------------------------------- tornado
s = S("Sensibilité : le prix et l'occupation dominent la rentabilité", "Finance"); tn = R["tornado"].sort_values("swing")
chart(s, "bar", 0.5, 1.3, 7.8, 4.8, list(tn.variable), {"Cas défavorable": (tn.npv_low - tn.base) / 1e6, "Cas favorable": (tn.npv_high - tn.base) / 1e6}, colors=[RED, GREEN], fmt="0", title=f"Tornado : écart de VAN vs base de {M(C['npv'])} M (M MAD)", size=10, gap=40, overlap=100)
rv = R["reverse"]
rows = [["Seuil de VAN = 0 (stress inverse)", "Valeur"], ["Prix de location", f"−{(1 - rv['price_mult_for_NPV0']) * 100:.1f} %".replace(".", ",")], ["Volume / occupation", f"−{(1 - rv['volume_mult_for_NPV0']) * 100:.1f} %".replace(".", ",")], ["Occupation de croisière d'équilibre", pc(rv["occupancy_ss_for_NPV0"])], ["Dépassement de CAPEX", f"+{rv['capex_overrun_pct_for_NPV0'] * 100:.1f} %".replace(".", ",")], ["Coûts d'exploitation", f"+{(rv['opex_mult_for_NPV0'] - 1) * 100:.1f} %".replace(".", ",")], ["WACC (= TRI)", pc(rv["wacc_for_NPV0"])], ["Retard de mise en service", f"{rv['delay_months_for_NPV0']:.0f} mois"]]
table(s, 8.5, 1.4, 4.35, 3.4, rows, col_w=[2.8, 1.3], size=10.5, align=["l", "r"], bold_first_col=True)
insight(s, "une baisse de 5 % du prix de location suffit à annuler la VAN ; elle supporte en revanche un dépassement de CAPEX de 15,9 %.", "contractualiser les loyers (indexation, durée ferme) avant l'engagement des gros lots.")
notes(s, "Le tornado fait varier une variable à la fois (±10 %, WACC ±1 point, CAPEX ±10 %, valeur résiduelle ±20 %, retard +3/−1 mois). Les seuils inverses sont obtenus par résolution de VAN(x) = 0 (affine pour le prix, le volume et l'opex, Brent pour le WACC).")

# 23 ---------------------------------------------------------------- stress tests
s = S("Stress tests et matrice de sensibilité prix × occupation", "Finance"); st = R["stress"]
chart(s, "bar", 0.5, 1.3, 6.4, 4.8, [x[:52] for x in st.stress], {"VAN (M MAD)": st.npv / 1e6}, colors=[ORANGE], fmt="0", labels=True, label_fmt="0.0", title=f"VAN sous stress (M MAD) – base +{M(C['npv'])}", legend=False, size=9, gap=40)
gp = R["grid_pv"]; g = gp if isinstance(gp, pd.DataFrame) else pd.DataFrame(gp)
image(s, img("c24_matrice_VAN"), 7.0, 1.3, 5.85, 4.8)
insight(s, "la récession logistique (volume −15 %, prix −5 % : −15,8 M) et surtout le scénario combiné sévère (−38,0 M) détruisent la valeur ; un retard de 6 mois ou un choc matière restent absorbables.", "constituer un fonds de stabilisation (loyers d'avance) couvrant une année de service de la dette.")
notes(s, "Cinq stress tests nommés sont calculés par la même fonction de VAN que les scénarios. La matrice prix × occupation (7×7) est un tableau Excel dont les cellules sont des formules et un graphique de chaleur Plotly dans l'application.")

# 24 ---------------------------------------------------------------- risques matrice
chart_slide("c13_matrice_risques", "Risques : registre de 25 risques et matrice 5 × 5", "Risques", lec=f"5 risques critiques (score ≥ 15) avant réponse, 2 après ; EMV inhérente {M(rk.emv_inh.sum())} M MAD, résiduelle {M(rk.emv_res.sum())} M MAD.", act=cat["c13_matrice_risques"]["recommendation"])
# 25 ---------------------------------------------------------------- EMV
s = S("Risques : exposition monétaire attendue (EMV) avant et après réponse", "Risques"); tp = rk.sort_values("emv_inh", ascending=False).head(10).iloc[::-1]
chart(s, "bar", 0.5, 1.3, 7.8, 4.8, [f"{r.id} {r['name'][:34]}" if False else f"{r.id} – {r.name[:34]}" for r in tp.itertuples()], {"EMV inhérente": tp.emv_inh, "EMV résiduelle": tp.emv_res}, colors=[RED, GREEN], fmt='#,##0.0,,"M"', title="Top 10 des risques par EMV (M MAD)", size=9, gap=40)
kpi(s, 8.55, 1.35, 2.1, 1.1, M(rk.emv_inh.sum()), "EMV inhérente (M MAD)", RED); kpi(s, 10.75, 1.35, 2.1, 1.1, M(rk.emv_res.sum()), "EMV résiduelle (M MAD)", GREEN); kpi(s, 8.55, 2.6, 2.1, 1.1, pc(1 - rk.emv_res.sum() / rk.emv_inh.sum(), 0), "réduction par les réponses", BLUE); kpi(s, 10.75, 2.6, 2.1, 1.1, nf(rk.emv_res.sum() / ev["contingency_left"]) + "×", "EMV résiduelle / contingence restante", RED)
text(s, 8.55, 3.9, 4.3, 2.2, ["Stratégies : éviter (étude géotechnique), atténuer (clauses, gardiennage), transférer (assurances TRC, garanties de paiement), accepter (veille fiscale).", "Chaque risque a un propriétaire, une réponse et un risque résiduel."], size=11.5, color=DGREY)
insight(s, f"l'EMV résiduelle ({M(rk.emv_res.sum())} M) dépasse la contingence restante ({M(ev['contingency_left'])} M) : les réponses ne suffisent pas à rendre le budget sûr.", "renforcer la contingence ou transférer les risques de prix (acier, béton) par des contrats à prix ferme.")
notes(s, "EMV = probabilité × coût moyen. Pour les risques continus (hausse de prix, taux d'occupation), le coût moyen est estimé par expert et signalé comme tel. Les scores 1 à 5 sont obtenus par seuils (probabilité 10/20/35/55 % ; impact coût 0,3/1/2/4 M ou retard 2/4/8/14 semaines).")

# 26 ---------------------------------------------------------------- MC VAN
s = S("Monte Carlo (10 000 tirages corrélés) : distribution de la VAN", "Risques"); v = R["mc_df"].npv.values / 1e6; edges = np.arange(-30, 45.01, 2.5); h, _ = np.histogram(np.clip(v, -29.99, 44.99), bins=edges)
chart(s, "col", 0.5, 1.3, 8.2, 4.8, [f"{a:.0f}" for a in edges[:-1]], {"Effectif": h}, colors=[BLUE], fmt="0", title="Histogramme de la VAN (M MAD, classes de 2,5 M)", legend=False, size=9, gap=15, xfmt="0")
q = np.percentile(v, [10, 50, 90]); st_ = [(nf(q[0], 1), "P10 (M MAD)", RED), (nf(q[1], 1), "P50", BLUE), (nf(q[2], 1), "P90", GREEN), (pc(mc["p_npv_neg"], 1), "P(VAN < 0)", ORANGE), (f"{M(mc['es_npv_p10'])}", "Perte moyenne dans les 10 % pires cas", RED), (f"{nf(mc['corr_npv'].get('price', 0) if isinstance(mc['corr_npv'], dict) else 0.0)}", "Corrélation VAN–prix", CYAN)]
for i, (a, b, c_) in enumerate(st_): kpi(s, 8.95 + (i % 2) * 1.95, 1.35 + (i // 2) * 1.3, 1.85, 1.15, a, b, c_)
insight(s, f"la simulation (seed 20260105, conditionnée aux résultats du mois 9) donne une VAN moyenne de {M(R['mc_df'].npv.mean())} M MAD mais une probabilité de perte de {pc(mc['p_npv_neg'], 0)} : le scénario central n'est pas un cas « sûr ».", "ne pas engager la totalité de la dette avant d'avoir sécurisé au moins 60 % de la surface en pré-commercialisation.")
notes(s, f"Variables simulées : coût (événements de risque + dérive), retard, prix, volume, opex, valeur résiduelle et choc de WACC, avec copule gaussienne de corrélation. Version ex ante (départ du projet) : P(VAN<0) = {pc(mc0['p_npv_neg'], 0)}. Version conditionnée au mois 9 : {pc(mc['p_npv_neg'], 0)}. Les deux versions sont disponibles dans l'application Dash. Les tirages sont figés dans le classeur Excel et la VAN de chaque ligne y est recalculée en formule.")

# 27 ---------------------------------------------------------------- MC coût
s = S("Monte Carlo : coût final, contingence recommandée et exposition", "Risques"); fc = R["mc_df"].final_cost
lv = ["BAC", "EAC ascendant", "Baseline", "P50", "P80", "P90", "Enveloppe"]; vv = [PMB, ev["EAC_selected"], COST_BASELINE, fc.quantile(.5), fc.quantile(.8), fc.quantile(.9), FUNDING]
chart(s, "col", 0.5, 1.3, 7.2, 4.8, lv, {"M MAD": [x / 1e6 for x in vv]}, colors=[BLUE], fmt="0", labels=True, label_fmt="0.0", title="Repères de coût final (M MAD)", legend=False, size=10, vmin=70, gap=50)
rows = [["Indicateur", "Ex ante", "Mois 9"], ["P(coût > baseline 88 M)", pc(mc0["p_cost_gt_baseline"], 0), pc(mc["p_cost_gt_baseline"], 0)], ["P(coût > enveloppe 90 M)", pc(mc0["p_cost_gt_funding"], 0), pc(mc["p_cost_gt_funding"], 0)], ["Contingence P80 (M MAD)", M(mc0["contingency_p80"]), M(mc["contingency_p80"])], ["Contingence P90 (M MAD)", M(mc0["contingency_p90"]), M(mc["contingency_p90"])], ["P(retard > 3 mois)", pc(mc0["p_delay_gt3m"], 0), pc(mc["p_delay_gt3m"], 0)], ["Exposition attendue (M MAD)", M(mc0["expected_exposure"]), M(mc["expected_exposure"])]]
table(s, 7.9, 1.45, 4.95, 3.3, rows, col_w=[2.6, 1.1, 1.1], size=10.5, bold_first_col=True, align=["l", "r", "r"])
text(s, 7.9, 4.85, 4.9, 1.2, "Le mois 9 réduit l'incertitude sur 9 mois de coûts réalisés ; le tirage ex ante, plus large, correspond à la situation du comité d'investissement au démarrage.", size=11, color=GREY, italic=True)
insight(s, "P(coût > 88 M) est de 25 % avec la connaissance du mois 9 (50 % ex ante) ; la contingence P80 est de 8,5 M contre 8,0 M prévus.", "porter la contingence à 8,5 M (P80) et la réserve de management à 3 M pour couvrir le P90.")
notes(s, "La contingence recommandée est définie comme max(P80 du coût final − BAC ; 0). Dans la version ex ante, la contingence P80 est de 11,6 M MAD : le budget de 8 M aurait été insuffisant dès le départ, ce qui justifie le rebasage et la réserve de management.")

# 28 ---------------------------------------------------------------- décision
chart_slide("c30_arbre_decision", "Arbre de décision : faut-il commander une étude géotechnique complémentaire ?", "Risques", lec=f"EMV sans étude {M(R['tree']['emv_no'], 2)} M ; avec étude {M(R['tree']['emv_yes'], 2)} M ; valeur de l'information {M(R['tree']['value_of_information'], 2)} M MAD pour un coût de 0,35 M.", act=f"réaliser l'étude avant l'engagement des fondations ; elle est rentable dès que la probabilité de sol défavorable dépasse environ {BREAKEVEN * 100:.0f} %.")

# 29 ---------------------------------------------------------------- qualité
s = S("Qualité : conformité au premier contrôle, Pareto et capabilité du béton", "Domaines"); cf_ = R["conf"]; ps = R["pareto"]
chart(s, "bar", 0.5, 1.3, 6.0, 4.8, list(cf_.controle[::-1]), {"Conformité": (cf_.taux[::-1])}, colors=[GREEN], fmt="0%", labels=True, label_fmt="0%", title="Conformité au premier contrôle par nature", legend=False, size=9, gap=40, vmin=0.7, vmax=1.0)
image(s, img("c31_carte_controle"), 6.7, 1.3, 6.15, 2.8); kpi(s, 6.7, 4.25, 1.95, 1.0, pc(cf_.conformes.sum() / cf_.inspections.sum()), "conformité globale (seuil 95 %)", RED); kpi(s, 8.75, 4.25, 1.95, 1.0, nf(R["imr"]["cpk"]), "Cpk béton (cible 1,33)", RED); kpi(s, 10.8, 4.25, 2.05, 1.0, pc(R["coq"]["pct_of_ac"]), "coût de la qualité / AC", ORANGE)
insight(s, "4 contrôles sur 8 sont sous 90 % ; 1 lot de béton sur 30 est sous la spécification de 30 MPa et le Cpk de 0,81 indique un procédé non capable.", "renforcer les points d'arrêt béton et dallage, et investir en prévention (formation, plan qualité) : les défaillances coûtent 3,6 % des dépenses.")
notes(s, "Carte de contrôle individuelle I-MR : σ estimé = moyenne des étendues mobiles / 1,128 ; limites X̄ ± 2,66 MR̄. Le coût de la qualité est ventilé en prévention, évaluation, défaillances internes et externes. Données fictives.")

# 30 ---------------------------------------------------------------- achats
s = S("Achats : scoring multicritère de 8 offres pour la charpente métallique", "Achats"); sp = R["suppliers"].sort_values("Score")
chart(s, "bar", 0.5, 1.3, 6.9, 4.8, [x.replace(" (fictif)", "") for x in sp.index], {"Score /100": sp.Score}, colors=[CYAN], fmt="0", labels=True, label_fmt="0.0", title="Score pondéré (poids : prix, qualité, délais, fiabilité, risques, capacité, TCO)", legend=False, size=9, gap=35, vmin=60, vmax=95)
rb = R["supp_robust"]; best = R["suppliers"].Score.idxmax()
rows = [["Critère", "Poids"]] + [[c, f"{w:.0%}"] for c, w in zip(ds.SUPPLIER_CRITERIA, ds.SUPPLIER_WEIGHTS)] + [["Somme", f"{sum(ds.SUPPLIER_WEIGHTS):.0%}"]]
table(s, 7.6, 1.4, 2.5, 3.3, rows, col_w=[1.8, 0.8], size=10, align=["l", "r"], bold_first_col=True)
text(s, 10.25, 1.4, 2.65, 3.4, [f"Offre recommandée : {best.replace(' (fictif)', '')}", f"Score {R['suppliers'].Score.max():.1f}/100", f"Gagne dans {rb[best] * 100:.0f} % des 2 000 variations aléatoires des poids", f"Offre la moins chère ({R['suppliers'].price.min() / 1e6:.2f} M) : rang 8".replace(".", ",")], size=11.5, color=DGREY)
insight(s, "l'offre la moins disante (Oriental Métal, 6,55 M) est classée dernière : ses notes de qualité, délais, fiabilité et risque sont les plus faibles ; l'offre recommandée coûte 1,65 M de plus (+25 %) mais l'écart de TCO n'est que de 0,83 M.", "attribuer au meilleur rapport valeur/prix (EuroSteel) avec garantie de bonne exécution et pénalités de retard.")
notes(s, "Les notes sont normalisées sur 100 (min/valeur pour les critères de coût). Les poids somment à 100 % (contrôle automatique). La robustesse est testée en perturbant les poids par tirage de Dirichlet (2 000 tirages). Toutes les offres sont fictives.")

# 31 ---------------------------------------------------------------- parties prenantes
s = S("Parties prenantes : pouvoir, intérêt et écart d'engagement", "Achats"); stk = R["stake"]
_g = {}
for r in stk.itertuples(): _g.setdefault((r.interest, r.power), []).append(r.id)
scatter(s, 0.5, 1.3, 6.6, 4.8, {"Parties prenantes": list(_g.keys())}, colors=[BLUE], title="Matrice pouvoir / intérêt (points confondus regroupés)", xtitle="Intérêt", ytitle="Pouvoir", xmin=0, xmax=6, ymin=0, ymax=6, labels={"Parties prenantes": ["/".join(v) for v in _g.values()]}, legend=False)
rows = [["Id", "Partie prenante", "Quadrant", "Écart"]] + [[r.id, r.name, r.quadrant, r.gap] for r in stk.sort_values("priority", ascending=False).head(8).itertuples()]
table(s, 7.3, 1.4, 5.55, 3.7, rows, col_w=[0.6, 3, 1.8, 0.7], size=10, align=["c", "l", "l", "c"])
text(s, 7.3, 5.2, 5.5, 0.9, f"{len(stk)} parties prenantes ; écart moyen d'engagement {nf(stk.gap.mean())} ; {int((stk.gap >= 2).sum())} écarts ≥ 2 niveaux (riverains & collectivité, clients futurs).", size=11.5, color=GREY, italic=True)
insight(s, "la direction générale, les financeurs, le chef de projet et la maîtrise d'œuvre sont à « gérer de près » ; riverains/collectivité et futurs locataires ont un écart d'engagement de 2 niveaux.", "plan d'engagement dédié (réunions publiques, charte chantier propre) avant le démarrage des terrassements.")
notes(s, "Priorité = pouvoir × intérêt × (1 + écart d'engagement). Les stratégies d'engagement sont détaillées dans l'onglet Parties_Prenantes et dans l'application. Le registre compte 15 parties prenantes fictives.")

# 32 ---------------------------------------------------------------- communication
s = S("Communication : plan, canaux et réseau d'acteurs", "Achats"); image(s, img("c34_reseau_communication"), 0.5, 1.35, 7.6, 4.75)
rows = [["Information", "Fréquence", "Canal"]] + [[r[0], r[2], r[3]] for r in ds.COMM_PLAN[:7]]
table(s, 8.3, 1.4, 4.55, 3.5, rows, col_w=[2.3, 1.1, 1.7], size=9, bold_first_col=False)
text(s, 8.3, 5.0, 4.5, 1.1, f"Avec {len(stk)} acteurs : n(n−1)/2 = {len(stk) * (len(stk) - 1) // 2} canaux potentiels ; un PMO unique réduit les canaux directs.", size=11.5, color=GREY, italic=True)
insight(s, "le nombre de canaux croît quadratiquement avec les acteurs : 15 acteurs → 105 canaux.", "centraliser le reporting via le PMO et imposer une alerte à 24 h dès que le CPI ou le SPI passe sous 0,90.")
notes(s, cat["c34_reseau_communication"]["interpretation"])

# 33 ---------------------------------------------------------------- alertes
s = S("Alertes et recommandations : 18 règles déterministes (aucune IA)", "Pilotage"); top = AL.head(11)
rows = [["Id", "Domaine", "Indicateur", "Valeur", "Statut"]] + [[r.id, r.domain, r.indicator, (f"{r.value * 100:.1f} %".replace(".", ",") if "%" in r.fmt else nf(r.value, 2)), r.status] for r in top.itertuples()]
table(s, 0.5, 1.35, 8.3, 4.7, rows, col_w=[0.7, 1.5, 4.6, 1.0, 1.2], size=10, status_col=4, align=["c", "l", "l", "r", "c"])
for i, (k, c_) in enumerate([("CRITIQUE", RED), ("ATTENTION", ORANGE), ("OK", GREEN)]): kpi(s, 9.05, 1.35 + i * 1.2, 3.8, 1.05, str(int((AL.status == k).sum())), {"CRITIQUE": "alertes critiques", "ATTENTION": "alertes d'attention", "OK": "indicateurs dans la cible"}[k], c_)
text(s, 9.05, 5.0, 3.8, 1.1, "Chaque règle = indicateur + 2 seuils modifiables ; recommandation associée dans Excel (Alertes), l'application Dash et le rapport.", size=10.5, color=GREY, italic=True)
insight(s, "4 critiques : délai (P = 4,9 %), couverture des risques (1,31×), conformité (89,6 %) et capabilité du béton (Cpk 0,81).", "nommer un responsable et une échéance pour chacune avant le prochain comité de pilotage.")
notes(s, "Ce système n'est pas de l'intelligence artificielle : chaque alerte est une comparaison à un seuil, documentée dans models/rules.py et recopiée en formules Excel. Cela rend les alertes auditables et reproductibles ; un modèle prédictif pourrait s'ajouter plus tard.")

# 34 ---------------------------------------------------------------- dashboard
chart_slide("c37_dashboard_global", "Tableau de bord global de pilotage (vue direction)", "Pilotage")
# 35 ---------------------------------------------------------------- interactions
chart_slide("c44_interactions", "Interactions entre domaines : un changement se propage dans les dix domaines", "Pilotage")
# 36 ---------------------------------------------------------------- roadmap
chart_slide("c20_roadmap", "Feuille de route : de la décision d'investissement à la mise en service", "Pilotage")

# 37 ---------------------------------------------------------------- validation
s = S("Validation, tests et limites assumées", "Conclusion")
rows = [["Contrôle", "Résultat"], ["Excel ↔ Python (VAN, TRI, EVM, CPM, PERT, risques, alertes, audit)", "139 / 139 concordants (tolérance relative 10⁻⁶)"], ["Scénarios Pessimiste / Central / Optimiste recalculés dans Excel réel", "écart < 10⁻⁷ (TRI : 4·10⁻⁸)"], ["VAN : forme fermée (SUMPRODUCT) vs tableau détaillé", "écart < 1 MAD sur 88 M"], ["Contrôles d'intégrité du classeur", "16 / 16 OK"], ["Graphiques générés (SVG + PNG) et interactifs HTML", "49 + 49 + 10"], ["Tests automatisés de l'application Dash (pytest)", "39 / 39 réussis (noyau, exports, 16 pages, callbacks)"]]
table(s, 0.5, 1.4, 7.6, 3.4, rows, col_w=[5.2, 2.4], size=10.5, bold_first_col=False)
bullets(s, 8.3, 1.4, 4.55, 4.7, ["Données fictives : conclusions non transposables à un projet réel.", "Monte Carlo Excel : tirages figés issus de Python, VAN recalculée en formule.", "Pas de macro VBA, Power Query ni Power Pivot : non réalisés.", "Nivellement (CP-SAT) et crashing (LP) calculés en Python, non recalculés dans Excel.", "IS 20 % et détails du PMBOK 8 à vérifier avant tout usage réel.", "Cosmétique : quelques étiquettes de graphiques peuvent se chevaucher."], size=12)
text(s, 0.5, 4.95, 7.6, 1.1, "Principe : aucune fonctionnalité n'est annoncée sans avoir été testée ; ce qui n'est pas faisable est documenté avec une alternative.", size=12, color=GREY, italic=True)
insight(s, "les écarts Excel/Python restent de l'ordre de la tolérance numérique (4·10⁻⁸ en relatif sur le TRI).", "relancer verify_formulas.py après toute modification des hypothèses structurelles.")
notes(s, "Le détail des tests, anomalies détectées et corrections figure dans 07_Documentation/Rapport_Validation.pdf. La vérification Excel a été réalisée avec Excel 16 réel (COM) et avec un moteur de calcul indépendant ; les trois scénarios ont été basculés par la liste déroulante de l'Accueil.")

# 38 ---------------------------------------------------------------- conclusion
s = S("Conclusion et recommandations prioritaires", "Conclusion")
recs = [("1", "Sécuriser le prix et l'occupation", "pré-commercialisation et baux fermes avant l'engagement final de la dette", GREEN), ("2", "Protéger le délai", f"date P80 annoncée, crashing de 4 activités (+0,12 M MAD), réserve de délai de {RES_LO}–{RES_HI} semaines", BLUE), ("3", "Relever la contingence", "de 8,0 à 8,5 M MAD (P80) et réserve de management de 3 M MAD", ORANGE), ("4", "Traiter la qualité", "points d'arrêt béton/dallage, plan de prévention, Cpk ≥ 1,33", RED), ("5", "Renforcer le covenant", "DSCR pessimiste de 0,41 : différé ou soutien des actionnaires", RED), ("6", "Industrialiser le pilotage", "PMIS Excel + application Dash, revues mensuelles du CODIR", CYAN)]
for i, (n, t, d, c_) in enumerate(recs):
    x, y = 0.5 + (i % 2) * 6.2, 1.4 + (i // 2) * 1.55; rect(s, x, y, 6.05, 1.4, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08); rect(s, x, y, 0.75, 1.4, fill=c_, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
    text(s, x, y, 0.75, 1.4, n, size=30, bold=True, color=WHITE, align="c", anchor="m"); text(s, x + 0.85, y + 0.08, 5.1, 0.45, t, size=15, bold=True, color=NAVY); text(s, x + 0.85, y + 0.55, 5.1, 0.8, d, size=12, color=DGREY)
insight(s, "le projet est finançable au scénario central mais pas robuste : sa valeur dépend de trois variables (prix, occupation, délai) que le management peut encore influencer.", "approuver le plan d'action ci-dessus et suivre les 18 alertes chaque mois dans le PMIS.")
notes(s, "Les recommandations sont classées par effet sur la VAN et sur la probabilité de VAN négative. Elles découlent directement des alertes critiques et des analyses de sensibilité ; aucune n'est une hypothèse non testée.")

# 39 ---------------------------------------------------------------- références
s = S("Références (APA 7e éd.)", "Conclusion")
refs = ["Brealey, R. A., Myers, S. C., & Allen, F. (2020). Principles of corporate finance (13th ed.). McGraw-Hill Education.", "Damodaran, A. (2012). Investment valuation: Tools and techniques for determining the value of any asset (3rd ed.). Wiley.",
        "Fleming, Q. W., & Koppelman, J. M. (2016). Earned value project management (4th ed.). Project Management Institute.", "Kelley, J. E., & Walker, M. R. (1959). Critical-path planning and scheduling. Proceedings of the Eastern Joint Computer Conference, 160–173.",
        "Malcolm, D. G., Roseboom, J. H., Clark, C. E., & Fazar, W. (1959). Application of a technique for research and development program evaluation. Operations Research, 7(5), 646–669.", "Montgomery, D. C. (2019). Introduction to statistical quality control (8th ed.). Wiley.",
        "Project Management Institute. (2017). A guide to the project management body of knowledge (PMBOK® guide) (6th ed.). Author.", "Project Management Institute. (2021). A guide to the project management body of knowledge (PMBOK® guide) and the standard for project management (7th ed.). Author.",
        "Project Management Institute. (2019). The standard for earned value management. Author.", "Vose, D. (2008). Risk analysis: A quantitative guide (3rd ed.). Wiley.", "Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. Nature Methods, 17, 261–272."]
bullets(s, 0.5, 1.3, 12.3, 5.2, refs, size=13, gap=8, bullet="–"); text(s, 0.5, 6.55, 12.3, 0.45, "PMBOK® 8e éd. (PMI, 2025) : consultée à titre de comparaison, éléments à vérifier dans le guide publié. Liste complète dans le rapport Word.", size=10.5, color=GREY, italic=True)
notes(s, "Uniquement des références vérifiables. Aucune référence n'a été inventée ; les sources réglementaires marocaines (loi 12-03, loi 65-99, DOC) sont citées dans le rapport.")

# 40 ---------------------------------------------------------------- annexes
s = S("Annexes : livrables et arborescence", "Conclusion")
rows = [["Dossier", "Contenu"], ["01_Presentation", "cette présentation (PPTX + PDF), notes de l'orateur"], ["02_Rapport", "rapport Word/PDF : 5 chapitres, formules, annexes, bibliographie APA"], ["03_Excel", "PMIS : 32 feuilles, 4 tableaux de bord, scénarios, Monte Carlo, contrôles"], ["04_Data", "CSV : projet, EVM, risques, parties prenantes, offres, finance, tirages MC"], ["05_Visualisations", "49 graphiques SVG/PNG + 10 interactifs HTML (catalogue avec interprétation)"], ["06_Plotly_Dash", "application (16 modules), tests, README"], ["07_Documentation", "guide utilisateur, documentation technique, rapport de validation"]]
table(s, 0.5, 1.4, 12.3, 4.4, rows, col_w=[2.6, 9.7], size=12, bold_first_col=True)
insight(s, "tout le contenu chiffré provient d'un modèle unique, exécutable et testé.", "ouvrir l'Accueil du classeur Excel, choisir un scénario, et suivre les liens de navigation.")
notes(s, "Arborescence finale du dossier PMBOK_Investment_Control_System.")

# ---------------------------------------------------------------- navigation
for b, tgt in TOC_LINKS: link(b, SL[tgt - 1])
for i, s in enumerate(SL):
    if i in (0,): continue
    if i != 2:
        hb = rect(s, SW / 2 - 0.55, 7.12, 1.1, 0.3, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.4); text(s, SW / 2 - 0.55, 7.12, 1.1, 0.3, "⌂ Sommaire", size=9, bold=True, color=BLUE, align="c", anchor="m"); link(hb, TOC)
    for lab, j, xx in (("‹", i - 1, SW / 2 - 1.05), ("›", i + 1, SW / 2 + 0.65)):
        if 0 <= j < len(SL): bb = rect(s, xx, 7.12, 0.4, 0.3, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.4); text(s, xx, 7.12, 0.4, 0.3, lab, size=12, bold=True, color=BLUE, align="c", anchor="m"); link(bb, SL[j])
prs.save(OUT); print("OK", OUT, len(SL), "diapositives")
