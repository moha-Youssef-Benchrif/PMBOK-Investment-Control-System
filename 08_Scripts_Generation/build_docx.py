"""Génère 02_Rapport/Rapport_PMBOK.docx : 5 chapitres + annexes, champs TOC/figures/tableaux, équations OMML, bibliographie APA 7."""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import rcache
from docx_lib import *
from models.config import *
from models import dataset as ds, pmbok, audit as AU, rules as RL
import xl_e

ROOT = rcache.ROOT; PNG = os.path.join(ROOT, "05_Visualisations", "PNG")
OUT = os.environ.get("DOC_OUT") or os.path.join(ROOT, "02_Rapport", "Rapport_PMBOK.docx"); os.makedirs(os.path.dirname(OUT), exist_ok=True)
R = rcache.load(); ev = R["evm"]; C = R["ind"]["Central"]; P_ = R["ind"]["Pessimiste"]; O_ = R["ind"]["Optimiste"]; mc = R["mc"]; mc0 = R["mc0"]; rk = R["risks"]; AL = RL.evaluate(R); w = R["wacc"]
cat = {c["id"]: c for c in json.load(open(os.path.join(ROOT, "05_Visualisations", "chart_catalog.json"), encoding="utf-8"))}
acts = R["acts"]; bc = R["base_cpm"]; stk = R["stake"]; sup = R["suppliers"]; fcst = R["state"]["T_forecast"]


def M(x, d=1): return f"{x / 1e6:,.{d}f}".replace(",", " ").replace(".", ",")
def pc(x, d=1): return f"{x * 100:.{d}f} %".replace(".", ",")
def nf(x, d=2): return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
def kd(x): return f"{x:,.0f}".replace(",", " ")


d = new_doc(); EQ = [0]
def E(txt):
    EQ[0] += 1; eq(d, txt, EQ[0])
def FIG(cid, intro=None, width=15.6):
    c = cat[cid]; figure(d, os.path.join(PNG, cid + ".png"), c["title"] + ("" if c["unit"].startswith("sans unité") else " (" + c["unit"] + ")"), width, src="Source : " + c["source"] + ".")
    callout(d, "Interprétation.", c["interpretation"], keep=True); callout(d, "Recommandation opérationnelle.", c["recommendation"], fill="ECFDF5", border="10B981")

# ============================================================ PAGE DE GARDE
for _ in range(3): p(d, "")
p(d, "PROJET DE FIN DE MODULE – FINANCE D'INGÉNIERIE ET MANAGEMENT DE PROJET", bold=True, size=11, color=BLUE, align="c")
p(d, "")
p(d, "Pilotage intégré et optimisation de la performance d'un projet d'investissement selon les 10 domaines du PMBOK®", bold=True, size=26, color=NAVY, align="c", after=14)
p(d, "Cas d'étude : construction d'un entrepôt logistique de 15 000 m² à Tanger", size=15, color=GREY, align="c")
p(d, "Du diagnostic des documents existants à un système de pilotage automatisé (Investment Project Control System)", italic=True, size=12, color=GREY, align="c", after=40)
p(d, "Présenté par : Mohamed Youssef Benchrif", bold=True, size=13, align="c", after=2); p(d, "Encadrant : Prof. Rachid EL FELLAHI", size=12, align="c", after=2); p(d, "Décembre 2026", size=12, align="c", after=40)
callout(d, "Avertissement.", "Les données chiffrées de ce rapport (budgets, prix, durées, taux, résultats de contrôle) sont **fictives** et servent à démontrer une méthode ; elles ne constituent ni une évaluation d'un projet réel ni un conseil d'investissement. PMBOK® est une marque du Project Management Institute (PMI).", fill="FEF3C7", border="F59E0B")
d.add_page_break()

# ============================================================ RÉSUMÉ
h(d, "Résumé exécutif")
para(d, f"Ce rapport reprend deux documents existants (un diaporama de 21 diapositives et un rapport Word sur la construction d'un entrepôt logistique) et les transforme en une solution complète de pilotage : modèle quantitatif unique, classeur Excel (PMIS), application Plotly Dash, présentation et rapport. L'audit initial a relevé {len(AU.ANOMALIES)} anomalies dont deux critiques : trois budgets incompatibles (8–12 M€, 5–12 M DH et 5 M DH dans les calculs, soit 333 DH/m²) et trois VAN erronées sur six dans le tableau de sensibilité. Le budget a donc été rebasé à **{M(PMB, 0)} M MAD** (budget des lots) + {M(CONTINGENCY, 0)} M de contingence = **{M(COST_BASELINE, 0)} M MAD** de baseline, avec {M(MGMT_RESERVE, 0)} M de réserve de management.")
para(d, f"Les dix domaines de connaissance du PMBOK® 6e édition sont appliqués au cas. Le chemin critique compte {len(R['critical'])} activités sur 40 et dure {int(R['T'])} semaines ; la loi bêta-PERT donne une durée espérée de {nf(R['pert']['mu'], 1)} semaines et une probabilité de seulement {pc(R['pert']['p_on_time'])} de tenir la date. À la fin du mois 9, la performance est de CPI = {nf(ev['CPI'], 3)} et SPI = {nf(ev['SPI'], 3)} ; l'estimation à l'achèvement ascendante est de {M(ev['EAC_selected'])} M MAD (BAC {M(PMB, 0)} M) et la fin prévisionnelle de {fcst:.0f} semaines.")
para(d, f"Sur le plan financier (WACC {pc(w['wacc'], 2)}), la VAN du scénario central est de **+{M(C['npv'])} M MAD** (TRI {pc(C['irr'])}, indice de profitabilité {nf(C['pi'])}) ; elle devient négative au scénario pessimiste ({M(P_['npv'])} M MAD) où le DSCR minimal tombe à {nf(P_['dscr_min'])}. La simulation de Monte Carlo (10 000 tirages corrélés, graine 20260105, conditionnée aux résultats du mois 9) donne une probabilité de VAN négative de {pc(mc['p_npv_neg'], 0)} et une contingence P80 de {M(mc['contingency_p80'])} M MAD contre {M(CONTINGENCY, 0)} M prévus. Dix-huit règles déterministes (et non une intelligence artificielle) produisent {int((AL.status == 'CRITIQUE').sum())} alertes critiques : délai, couverture des risques, conformité au premier contrôle et capabilité du béton.")
para(d, "Recommandations prioritaires : sécuriser le prix et l'occupation (pré-commercialisation), annoncer une date P80, porter la contingence à P80 (≈ 8,5 M MAD), traiter la qualité du béton et du dallage, renforcer le covenant bancaire et industrialiser le pilotage mensuel avec le PMIS.")
h(d, "Abstract", 2)
para(d, f"This report rebuilds two existing documents (a 21-slide deck and a Word report on a 15,000 m² logistics warehouse in Tangier) into an integrated project-control solution aligned with the ten PMBOK® Guide (6th ed.) knowledge areas. The audit found {len(AU.ANOMALIES)} anomalies, including two critical ones: three incompatible budgets and three wrong NPVs out of six in the original sensitivity table. The budget was rebased to MAD {M(PMB, 0)} million (work packages) plus a 10% contingency. A single Python model feeds an Excel PMIS workbook, a Plotly Dash application, a slide deck and this report. The critical path is {int(R['T'])} weeks long but the probability of finishing within it is only {pc(R['pert']['p_on_time'])} (PERT). At month 9 the CPI is {nf(ev['CPI'], 3)} and the SPI {nf(ev['SPI'], 3)}; the bottom-up EAC is MAD {M(ev['EAC_selected'])} million. The central-scenario NPV is MAD {M(C['npv'])} million (IRR {pc(C['irr'])}, WACC {pc(w['wacc'], 2)}); it is negative in the pessimistic scenario. A 10,000-draw correlated Monte Carlo simulation yields a {pc(mc['p_npv_neg'], 0)} probability of negative NPV. Eighteen deterministic rules (not artificial intelligence) generate alerts and recommendations. All data are fictitious and for teaching purposes.")
p(d, "Mots-clés : PMBOK®, EVM, PERT/CPM, WACC, VAN, Monte Carlo, gestion des risques, PMIS, tableau de bord. / Keywords: PMBOK, earned value, critical path, NPV, Monte Carlo, risk management, PMIS, dashboard.", italic=True, size=10, color=GREY)

# ============================================================ TABLES DES MATIÈRES
h(d, "Table des matières", 1, page_break=True); toc(d, 'TOC \\o "1-3" \\h \\z \\u', "")
h(d, "Liste des figures", 1, page_break=True); toc(d, 'TOC \\h \\z \\c "Figure"', "")
h(d, "Liste des tableaux", 1, page_break=True); toc(d, 'TOC \\h \\z \\c "Tableau"', "")
h(d, "Liste des abréviations", 1, page_break=True)
ABBR = [("AC / EV / PV", "Actual Cost / Earned Value / Planned Value – coût réel, valeur acquise, valeur planifiée"), ("BAC", "Budget At Completion – budget à l'achèvement (80 M MAD)"), ("CAPEX / OPEX", "Dépenses d'investissement / d'exploitation"), ("CBS / WBS / RBS", "Cost / Work / Risk Breakdown Structure"), ("CCB", "Change Control Board – comité de contrôle des changements"),
        ("CPI / SPI", "Cost / Schedule Performance Index"), ("CPM / PERT", "Critical Path Method / Program Evaluation and Review Technique"), ("DSCR", "Debt Service Coverage Ratio – ratio de couverture du service de la dette"), ("EAC / ETC / VAC", "Estimate At Completion / To Complete / Variance At Completion"),
        ("EMV", "Expected Monetary Value – valeur monétaire attendue"), ("IDC", "Intérêts intercalaires (pendant la construction)"), ("IP", "Indice de profitabilité"), ("MAD", "Dirham marocain"), ("PMIS", "Project Management Information System"), ("PMO", "Project Management Office"),
        ("RACI", "Responsible, Accountable, Consulted, Informed"), ("TCPI", "To-Complete Performance Index"), ("TCO", "Total Cost of Ownership – coût total de possession"), ("TRI / VAN", "Taux de rendement interne / Valeur actuelle nette"), ("WACC / CMPC", "Weighted Average Cost of Capital – coût moyen pondéré du capital")]
table(d, [["Sigle", "Signification"]] + [list(a) for a in ABBR], widths=[2.2, 8], size=9.5, bold_first=True)

# ============================================================ CHAPITRE 1
h(d, "Chapitre 1 – Cadrage, diagnostic des documents existants et méthode", 1, page_break=True)
h(d, "1.1 Contexte et problématique", 2)
para(d, "Un entrepôt logistique de 15 000 m² doit être construit à Tanger en 18 mois pour porter la capacité de stockage de l'entreprise de 40 %. Le dossier initial (diaporama et rapport Word) présente la démarche PMBOK® et un calcul de rentabilité, mais ne permet pas de décider : les budgets sont contradictoires, les flux de trésorerie ne sont pas construits, l'EVM repose sur des coefficients arbitraires et aucune quantification des risques n'est menée.")
para(d, "La problématique est la suivante : **comment piloter de façon intégrée la performance d'un projet d'investissement en reliant, dans un modèle unique et vérifiable, les dix domaines du PMBOK® (périmètre, délais, coûts, qualité, ressources, communications, risques, approvisionnements, parties prenantes, intégration) et la création de valeur financière (VAN, TRI, DSCR) ?**")
h(d, "1.2 Objectifs et livrables", 2)
bl(d, ["Auditer les deux documents existants et corriger leurs erreurs, en conservant leur contenu pertinent.", "Construire un modèle unique (Python) alimentant tous les livrables, avec une tolérance de contrôle documentée.", "Appliquer les dix domaines du PMBOK® 6e édition à un cas chiffré avec trois scénarios (pessimiste, central, optimiste).", "Quantifier l'incertitude : PERT, Monte Carlo corrélé (10 000 tirages), contingence P80, stress tests.", "Livrer un classeur Excel PMIS à formules natives, une application Dash, une présentation de 40 diapositives, ce rapport et 49 visualisations commentées."])
h(d, "1.3 Méthodologie", 2)
para(d, "La démarche suit cinq étapes : (1) analyse critique des documents ; (2) reconstruction des hypothèses dans un fichier de configuration unique ; (3) calcul (CPM, PERT, EVM, finance, risques, Monte Carlo) ; (4) restitution (Excel, Dash, PowerPoint, Word, graphiques) ; (5) contrôle croisé automatique entre Excel (formules recalculées) et Python. Le principe directeur est qu'**un chiffre n'est jamais saisi à la main dans un livrable** : il est généré à partir du modèle, puis vérifié.")
table(d, [["Livrable", "Contenu", "Technologie"], ["Présentation", "40 diapositives 16:9, graphiques natifs modifiables, notes de l'orateur, navigation", "python-pptx"], ["Rapport", "Ce document (5 chapitres, annexes, APA 7)", "python-docx, champs Word"], ["Classeur PMIS", "32 feuilles, 216 noms définis, 4 tableaux de bord, sélecteur de scénario", "xlsxwriter, formules natives"], ["Application", "Plotly Dash (16 modules de pilotage, 39 tests pytest)", "Dash, pandas, pytest"], ["Visualisations", "49 graphiques SVG/PNG + 10 interactifs HTML", "matplotlib, Plotly"]], "Livrables et technologies", widths=[2, 6, 3.5], size=9.5, bold_first=True)
h(d, "1.4 Audit des documents existants", 2)
para(d, f"L'audit a recensé {len(AU.ANOMALIES)} anomalies, classées par gravité. Les anomalies critiques remettent en cause toutes les conclusions chiffrées du dossier d'origine ; elles sont toutes traitées dans le nouveau modèle et la feuille Audit_Initial du classeur Excel les documente avec les formules de recalcul.")
an = pd.DataFrame(AU.ANOMALIES, columns=["id", "gravite", "source", "constat", "correction"])
table(d, [["Id", "Gravité", "Source", "Constat", "Correction apportée"]] + [[r.id, r.gravite, r.source, r.constat, r.correction] for r in an.itertuples()], "Anomalies relevées dans les documents existants", widths=[1.1, 1.8, 2.0, 5.8, 4.6], size=8, status_col=1, align=["c", "c", "l", "l", "l"])
sd = R["audit_sens"]
para(d, f"Le cas d'origine (investissement de 5 M DH, flux de 1,2 à 1,5 M DH sur 5 ans, taux de 10 %) est reproductible : VAN = {kd(AU.npv(0.10, AU.CF0))} DH, TRI = {pc(AU.irr(AU.CF0))}, délai de récupération simple de 3,63 ans et actualisé de 4,69 ans, indice de profitabilité de 1,058. Le tableau de sensibilité publié contient en revanche trois valeurs fausses, comme le montre le recalcul ci-dessous.")
table(d, [["Cas", "VAN publiée (DH)", "VAN recalculée (DH)", "Statut"]] + [[r.scenario, kd(r.doc_van), kd(r.van), r.status] for r in sd.itertuples()], "Recalcul du tableau de sensibilité d'origine", widths=[4, 2.5, 2.5, 1.5], size=9, status_col=3, align=["l", "r", "r", "c"])
h(d, "1.5 Décisions de cadrage et hypothèses", 2)
para(d, f"Les trois budgets du dossier d'origine étant incompatibles (333 DH/m² est environ dix fois inférieur au coût de construction d'un entrepôt logistique équipé), le budget des lots est rebasé à {M(PMB, 0)} M MAD, soit une baseline de {M(COST_BASELINE, 0)} M MAD avec 10 % de contingence, cohérente avec la fourchette de 8 à 12 M€ de la diapositive 3 (≈ 8,1 M€). Une réserve de management de {M(MGMT_RESERVE, 0)} M MAD, hors baseline, porte l'enveloppe de financement à {M(FUNDING, 0)} M MAD.")
table(d, [["Paramètre", "Valeur", "Commentaire"], ["Surface / durée", "15 000 m² / 18 mois (78 semaines)", "démarrage le 5 janvier 2026"], ["Budget des lots (BAC)", f"{M(PMB)} M MAD", "performance measurement baseline"], ["Contingence", f"{M(CONTINGENCY)} M MAD (10 %)", "réponse aux risques identifiés"], ["Réserve de management", f"{M(MGMT_RESERVE)} M MAD", "hors baseline, autorisation du sponsor"],
           ["Financement", "55 % dette / 45 % fonds propres", f"taux {pc(FIN['kd'])}, différé 12 mois"], ["Impôt sur les sociétés", "20 %", "hypothèse à valider (loi de finances en vigueur)"], ["Exploitation", "10 ans + valeur résiduelle", "montée en charge 55 % → 100 %"], ["Mois d'état", "Mois 9 (semaine 39)", "base de l'EVM et du Monte Carlo conditionné"]], "Hypothèses de référence (fictives)", widths=[3, 4.5, 5], size=9.5, bold_first=True)
callout(d, "Limite.", "Toutes les hypothèses sont fictives. Les valeurs sensibles (taux d'IS, loyers, prime de risque, coût de la dette) doivent être validées avant toute décision réelle.", fill="FEF3C7", border="F59E0B")

# ============================================================ CHAPITRE 2
h(d, "Chapitre 2 – Cadre théorique : PMBOK®, indicateurs et modèles", 1, page_break=True)
h(d, "2.1 Le PMBOK® : de la 6e à la 8e édition", 2)
para(d, "Le *Guide du corpus de connaissances en management de projet* (PMI, 2017) structure le métier en 49 processus répartis dans cinq groupes de processus (initialisation, planification, exécution, surveillance et maîtrise, clôture) et dix domaines de connaissance. La 7e édition (PMI, 2021) abandonne cette logique de processus au profit de 12 principes et 8 domaines de performance ; la 8e édition, publiée fin 2025, en propose une version rationalisée. Ce travail retient la 6e édition comme référentiel principal car sa matrice processus × domaines permet de tracer chaque calcul ; les apports des éditions récentes (valeur, adaptabilité, approche hybride) sont intégrés dans les recommandations.")
table(d, [["Édition", "Structure", "Apport pour ce travail"]] + [list(e) for e in pmbok.EDITIONS], "Comparaison synthétique des éditions du PMBOK® Guide", widths=[2.2, 5, 6.5], size=9, bold_first=True)
callout(d, "À vérifier.", "Le contenu détaillé de la 8e édition est donné d'après la présentation publique du PMI ; il doit être confirmé sur le guide publié avant citation précise.", fill="FEF3C7", border="F59E0B")
FIG("c42_editions_PMBOK")
h(d, "2.2 Groupes de processus et phases du cycle de vie", 2)
para(d, "Il faut distinguer deux dimensions souvent confondues : les **groupes de processus** (comment on manage) et les **phases du cycle de vie** (ce que l'on construit). Les six phases du cas – études et permis, terrassement et fondations, structure et enveloppe, second œuvre et fluides, équipements et WMS, tests et réception – parcourent chacune, à l'échelle de la phase ou du projet, les cinq groupes de processus.")
FIG("c41_cycle_de_vie")
h(d, "2.3 La matrice des 49 processus", 2)
para(d, "La matrice ci-dessous croise les 49 processus avec les dix domaines et les cinq groupes ; elle est reproduite dans la feuille PMBOK_49 du classeur Excel avec des formules de dénombrement (COUNTIFS) et un contrôle de somme (CtrlPMBOK). Elle montre que la planification concentre 24 processus (49 %) et la surveillance-maîtrise 12.")
FIG("c02_matrice_49_processus")
FIG("c01_mindmap_10_domaines")
h(d, "2.4 Modèles et formules utilisés", 2)
para(d, "Les principaux modèles quantitatifs sont résumés ci-après ; leur implémentation est documentée en annexe (documentation des formules) et dans la feuille Dictionnaire du classeur.")
h(d, "2.4.1 Délais : CPM, PERT et probabilité de respect de la date", 3)
para(d, "Pour chaque activité i de durée d, la passe avant calcule les dates au plus tôt et la passe arrière les dates au plus tard ; la marge totale identifie les activités critiques.")
E("ES_i = max_{j∈Pred(i)} EF_j ,  EF_i = ES_i + d_i")
E("LF_i = min_{k∈Succ(i)} LS_k ,  LS_i = LF_i − d_i ,  MT_i = LS_i − ES_i")
para(d, "Avec trois estimations (optimiste O, modale M, pessimiste P), la loi bêta-PERT donne l'espérance et la variance de la durée. Sur le chemin critique, les variances s'additionnent et la probabilité de terminer avant une échéance D se déduit de la loi normale (approximation de Malcolm et al., 1959).")
E("t_e = (O + 4M + P) / 6 ,  σ² = ((P − O) / 6)² ,  P(T ≤ D) = Φ((D − μ) / σ)")
h(d, "2.4.2 Coûts : valeur acquise (EVM)", 3)
para(d, "Les indicateurs de la valeur acquise (Fleming & Koppelman, 2016 ; PMI, 2019) comparent la valeur planifiée (PV), la valeur acquise (EV) et le coût réel (AC). Quatre estimations à l'achèvement (EAC) sont calculées, selon la nature de l'écart observé.")
E("CV = EV − AC ,  SV = EV − PV ,  CPI = EV / AC ,  SPI = EV / PV")
E("EAC₁ = BAC / CPI ,  EAC₂ = AC + (BAC − EV)")
E("EAC₃ = AC + (BAC − EV) / (CPI × SPI) ,  EAC₄ = AC + ETC ascendant")
E("TCPI_BAC = (BAC − EV) / (BAC − AC) ,  TCPI_EAC = (BAC − EV) / (EAC − AC)")
E("VAC = BAC − EAC")
h(d, "2.4.3 Finance : WACC, VAN, TRI, DSCR", 3)
para(d, "Le coût des fonds propres est obtenu par le modèle d'équilibre des actifs financiers (Sharpe, 1964), avec un bêta endetté déduit du bêta désendetté par la formule de Hamada (1972) ; le coût moyen pondéré du capital en découle (Modigliani & Miller, 1958 ; Brealey et al., 2020). Les frais financiers ne sont pas déduits des flux (ils sont dans le WACC), ce qui évite tout double comptage ; les intérêts intercalaires pendant la construction sont capitalisés dans la dette.")
E("β_L = β_U × (1 + (1 − t) × D/E) ,  k_e = r_f + β_L × ERP")
E("WACC = E/V × k_e + D/V × k_d × (1 − t)")
E("VAN = Σ_t FCF_t / (1 + r)^{τ_t} ,  IP = 1 + VAN / PV(CAPEX)")
E("DSCR_t = CFADS_t / (Intérêts_t + Principal_t)")
para(d, "Le TRI est le taux qui annule la VAN ; il est calculé comme un XIRR sur les mêmes dates que l'actualisation (τ = jours / 365), de sorte que VAN et TRI sont cohérents.")
h(d, "2.4.4 Risques : EMV et simulation de Monte Carlo", 3)
E("EMV = P × Impact ,  Score = Probabilité (1–5) × Impact (1–5)")
E("Contingence_P80 = max(Q₈₀(Coût final) − BAC, 0)")
para(d, "La simulation tire 10 000 jeux de variables aléatoires corrélés au moyen d'une copule gaussienne (Nelsen, 2006) : événements de risque (probabilités du registre), dérive de coût, retard, prix, volume, coûts d'exploitation, valeur résiduelle et choc de WACC. Chaque tirage recalcule le CPM, le coût final et la VAN. La graine (20260105) est fixée pour la reproductibilité. Deux versions sont produites : *ex ante* (départ du projet) et *conditionnée* aux 9 mois déjà réalisés (coûts connus), qui est la version retenue pour le pilotage.")
h(d, "2.5 Architecture du système de pilotage", 2)
para(d, "Les calculs sont écrits une seule fois dans un paquet Python (models/) ; le classeur Excel recalcule indépendamment les mêmes indicateurs avec des formules natives, et un script compare les deux (139 contrôles). L'application Dash, la présentation et ce rapport lisent le même dictionnaire de résultats.")
FIG("c43_architecture_PMIS")
FIG("c40_gouvernance")

# ============================================================ CHAPITRE 3
h(d, "Chapitre 3 – Application des dix domaines au cas d'étude", 1, page_break=True)
para(d, "Chaque section présente une fiche synthétique du domaine (définition, objectifs, processus, entrées, outils, sorties, application, indicateurs, formules, interactions, recommandations) puis les résultats chiffrés et les visualisations correspondantes.")
DT = pmbok.domain_text(R)
LAB = [("definition", "Définition"), ("objectives", "Objectifs"), ("inputs", "Entrées"), ("tools", "Outils et techniques"), ("outputs", "Sorties"), ("application", "Application au cas"), ("kpis", "Indicateurs (KPI)"), ("formulas", "Formules"), ("interactions", "Interactions"), ("recos", "Recommandations")]
def BV(v, unit, cur=False):
    """Format français des valeurs du plan de bénéfices (virgule décimale, taux en %)."""
    if v is None or (cur and v == 0.0): return "—"
    if unit == "%": return (f"{v * 100:.1f}".replace(".", ",") + " %") if cur else f"{v * 100:.0f} %"
    return (f"{v:.1f}" if isinstance(v, float) else str(v)).replace(".", ",")


def fiche(i):
    procs = [f"{n} {l}" for n, l, dm, g in pmbok.PROCESSES if dm == i]
    rows = [["Rubrique", "Contenu"], ["Processus (6e éd.)", " ; ".join(procs)]] + [[lab, DT[i][k].replace("M DH", "M MAD").replace("kDH", "kMAD")] for k, lab in LAB]
    table(d, rows, f"Fiche du domaine « {pmbok.DOMAINS[i][0]} » ({pmbok.DOMAINS[i][1]})", widths=[3.2, 13], size=8.5, bold_first=True, zebra=True)

# ---- 3.1 Intégration
h(d, "3.1 Gestion de l'intégration du projet", 2); fiche(0)
chg = pd.DataFrame(ds.CHANGES, columns=["id", "sem", "obj", "cout", "delai", "statut", "decideur"]); appr = chg[chg.statut == "Approuvé"]
para(d, f"La charte (4.1) fixe l'objectif de +40 % de capacité de stockage, le budget de {M(COST_BASELINE, 0)} M MAD, la durée de 78 semaines et les jalons calculés par le CPM. Le journal compte {len(chg)} demandes de changement dont {len(appr)} approuvées pour un impact de {M(appr.cout.sum(), 2)} M MAD, soit {pc(appr.cout.sum() / CONTINGENCY, 0)} de la contingence consommée avant la moitié du chantier ; {len(ds.DECISIONS)} décisions structurantes sont tracées.")
table(d, [["Id", "Sem.", "Objet", "Coût (MAD)", "Délai (sem.)", "Statut", "Décideur"]] + [[r.id, r.sem, r.obj, kd(r.cout), r.delai, r.statut, r.decideur] for r in chg.itertuples()], "Journal des demandes de changement", widths=[1.2, 1.0, 5.6, 2, 1.6, 1.9, 2.4], size=8.5, align=["c", "c", "l", "r", "c", "c", "l"])
table(d, [["Id", "Sem.", "Décision", "Décideur"]] + [list(x) for x in ds.DECISIONS], "Journal des décisions", widths=[0.9, 0.9, 9, 3], size=8.5, align=["c", "c", "l", "l"])
table(d, [["Bénéfice attendu", "Cible", "Unité", "Valeur actuelle", "Horizon"]] + [[b[0].replace("M DH", "M MAD"), BV(b[1], b[2]), b[2].replace("M DH", "M MAD"), BV(b[3], b[2], True), b[4]] for b in ds.BENEFITS], "Plan de gestion des bénéfices", widths=[5, 1.5, 2, 2.5, 2.5], size=8.5)
FIG("c44_interactions")

# ---- 3.2 Périmètre
h(d, "3.2 Gestion du périmètre", 2); fiche(1)
para(d, f"Le WBS décompose le projet en six phases et 40 lots de travail dont les budgets sont rattachés à la CBS : études, ingénierie, permis, assurances et management de projet ({pc(CBS_SHARE['ETU'])}), gros œuvre ({pc(CBS_SHARE['GO'])}), second œuvre ({pc(CBS_SHARE['SO'])}) et équipements et WMS ({pc(CBS_SHARE['EQP'])}). Vingt-deux exigences sont tracées vers des lots et des tests de réception ; aucune exigence n'est orpheline et aucun lot n'est sans exigence (contrôle Excel N_ExigTracees).")
FIG("c03_WBS"); FIG("c05_treemap_budget"); FIG("c04_sunburst_structure")
req = ds.REQUIREMENTS
table(d, [["Id", "Exigence", "Source", "Lots", "Vérification"]] + [list(r) for r in req], "Matrice de traçabilité des exigences", widths=[0.8, 6.2, 2.6, 1.8, 3.5], size=8, align=["c", "l", "l", "l", "l"])
FIG("c48_matrice_tracabilite")

# ---- 3.3 Échéancier
h(d, "3.3 Gestion de l'échéancier", 2); fiche(2)
crit = bc[bc.critical == 1]
para(d, f"Les 40 activités sont reliées par {int(sum(len([x for x in s.split(',') if x]) for s in acts.preds))} dépendances de type fin-début. La passe avant donne une durée de {int(R['T'])} semaines ; {len(R['critical'])} activités ont une marge totale nulle ({', '.join(R['critical'])}). Avec les durées bêta-PERT, la durée espérée du chemin critique est de {nf(R['pert']['mu'], 1)} semaines (σ = {nf(R['pert']['sd'], 2)}) : la probabilité de terminer en 78 semaines n'est que de {pc(R['pert']['p_on_time'])} et celle de terminer avec au plus 4 semaines de retard (82 semaines) de {pc(R['pert']['p_plus4'], 0)}. Une date P80 d'environ {nf(R['pert']['mu'] + 0.8416 * R['pert']['sd'], 0)} semaines serait plus prudente.")
FIG("c06_gantt"); FIG("c07_reseau_PERT_CPM"); FIG("c08_marges")
cw = {k: v for k, v in R["crash"]["crash_weeks"].items() if v > 0}
para(d, f"**Optimisation.** Le nivellement des ressources sous contraintes de capacité, résolu en programmation par contraintes (OR-Tools CP-SAT, statut {R['leveling']['status']}), allonge la durée à {R['leveling']['makespan']} semaines. Le crashing, formulé en programme linéaire, permet de gagner 4 semaines (78 → 74) en accélérant d'une semaine les activités {', '.join(cw)} pour un surcoût de {kd(R['crash']['cost'])} MAD, très inférieur au coût d'un mois de retard ({kd(DELAY_COST_PER_MONTH)} MAD). Ces deux optimisations sont calculées en Python ; elles ne sont pas recalculées dynamiquement dans Excel (limite documentée).")
FIG("c46_heatmap_retards"); FIG("c47_courbe_avancement")
h(d, "Activités, durées et marges (extrait de la baseline)", 3)
table(d, [["Id", "Activité", "d (sem.)", "ES", "EF", "MT", "Crit."]] + [[r.id, r.name, int(r.dur), int(r.ES), int(r.EF), int(r.TF), "●" if r.critical else ""] for r in bc.itertuples()], "Baseline CPM des 40 activités", widths=[0.9, 7.5, 1.4, 1, 1, 1, 1], size=8, align=["c", "l", "c", "c", "c", "c", "c"])

# ---- 3.4 Coûts
h(d, "3.4 Gestion des coûts", 2); fiche(3)
para(d, f"La baseline des coûts atteint {M(COST_BASELINE, 0)} M MAD (BAC {M(PMB, 0)} M + contingence {M(CONTINGENCY, 0)} M) ; la valeur planifiée suit une courbe en S par lot. À la fin du mois 9, la valeur planifiée est de {M(ev['PV'])} M MAD, la valeur acquise de {M(ev['EV'])} M et le coût réel de {M(ev['AC'])} M : CV = {M(ev['CV'], 2)} M, SV = {M(ev['SV'], 2)} M, CPI = {nf(ev['CPI'], 3)} et SPI = {nf(ev['SPI'], 3)}. L'avancement physique ({pc(ev['pct_complete'])}) est inférieur à l'avancement planifié ({pc(ev['pct_planned'])}) alors que la dépense atteint {pc(ev['pct_spent'])} du BAC.")
table(d, [["Méthode d'estimation à l'achèvement", "EAC (M MAD)", "VAC (M MAD)"], ["BAC / CPI (dérive typique)", M(ev["EAC_typical"]), M(ev["VAC_typical"])], ["AC + BAC − EV (écart atypique)", M(ev["EAC_atypical"]), M(ev["VAC_atypical"])], ["AC + (BAC − EV) / (CPI × SPI)", M(ev["EAC_cpi_spi"]), M(ev["VAC_cpi_spi"])], ["Ré-estimation ascendante (retenue)", M(ev["EAC_bottom_up"]), M(ev["VAC_bottom_up"])]], "Estimations à l'achèvement", widths=[6.5, 3, 3], size=9.5, align=["l", "r", "r"], bold_first=True)
para(d, f"L'estimation ascendante ({M(ev['EAC_selected'])} M MAD) est retenue car elle intègre les causes connues de dérive lot par lot. L'indice TCPI par rapport au BAC vaut {nf(ev['TCPI_BAC'])} et celui par rapport à l'EAC {nf(ev['TCPI_EAC'])}. La contingence consommée est de {M(ev['contingency_used'])} M MAD ({pc(ev['contingency_used'] / CONTINGENCY, 0)}) et la contingence restante de {M(ev['contingency_left'])} M.")
FIG("c10_courbes_en_S"); FIG("c12_CPI_SPI"); FIG("c11_waterfall_ecarts")
h(d, "3.4.1 Financement et structure des ressources", 3)
para(d, f"Les emplois de {M(C['uses'])} M MAD comprennent le budget, les intérêts intercalaires capitalisés ({M(C['idc'], 2)} M) et les frais de dossier ({M(C['fee'], 2)} M). Ils sont couverts par {M(C['equity'])} M de fonds propres et {M(C['debt0'])} M de dette. Le diagramme de Sankey ci-dessous présente la répartition.")
FIG("c09_sankey_financement")

# ---- 3.5 Qualité
h(d, "3.5 Gestion de la qualité", 2); fiche(4)
cf = R["conf"]; imr = R["imr"]; coq = R["coq"]
para(d, f"Sur {int(cf.inspections.sum())} contrôles réalisés à date, {int(cf.conformes.sum())} sont conformes du premier coup, soit **{pc(cf.conformes.sum() / cf.inspections.sum())}** (seuil de 95 %). Les non-conformités se concentrent sur le béton (résistance, ségrégation), les soudures de charpente et l'étanchéité de toiture (analyse de Pareto : les trois premières causes représentent {pc(R['pareto'].cum.iloc[2], 0)} des défauts). La carte de contrôle individuelle I-MR de la résistance du béton à 28 jours donne une moyenne de {nf(imr['mean'], 1)} MPa, un écart-type estimé de {nf(imr['sigma'], 2)} MPa (étendue mobile moyenne / 1,128), des limites de contrôle de {nf(imr['lcl'], 1)} à {nf(imr['ucl'], 1)} MPa et un **Cpk de {nf(imr['cpk'])}** pour une limite inférieure de spécification de 30 MPa : le procédé est stable mais non capable (cible 1,33).")
E("σ̂ = MR̄ / 1,128 ,  LCS/LCI = X̄ ± 2,66 × MR̄")
E("Cpk = (X̄ − LSL) / (3σ̂)")
para(d, f"Le coût de la qualité s'élève à {M(coq['total'])} M MAD ({pc(coq['pct_of_ac'])} des dépenses réelles) : prévention {M(coq['prevention'], 2)} M, évaluation {M(coq['appraisal'], 2)} M, défaillances internes {M(coq['internal_failure'], 2)} M et externes {M(coq['external_failure'], 2)} M ; le coût de la non-qualité (défaillances) représente {pc(coq['failure_pct_of_ac'])} des dépenses réelles.")
FIG("c22_pareto"); FIG("c31_carte_controle"); FIG("c32_heatmap_conformite"); FIG("c33_cout_qualite"); FIG("c21_ishikawa"); FIG("c21b_5_pourquoi")

# ---- 3.6 Ressources
h(d, "3.6 Gestion des ressources", 2); fiche(5)
para(d, "Dix profils de ressources (chef de projet, bureau d'études, conducteurs de travaux, équipes de gros œuvre, charpentiers, installateurs, consultants IT, etc.) sont affectés aux 40 activités avec une charge en unités par semaine. La comparaison à la capacité disponible révèle des surcharges sur les équipes MEP (R06) et sur les installateurs racking (R08), concentrées autour des semaines 56 à 61 ; elles expliquent l'allongement à 82 semaines lors du nivellement. La matrice RACI attribue à chaque lot un unique approbateur (A) et au moins un responsable (R).")
table(d, [["Id", "Ressource", "Type", "Capacité", "Coût (MAD/u·sem.)"]] + [[r[0], r[1], r[2], r[3], kd(r[4])] for r in ds.RESOURCES], "Catalogue des ressources", widths=[0.9, 5, 3.5, 1.6, 2.5], size=8.5, align=["c", "l", "l", "c", "r"])
FIG("c23_heatmap_ressources"); FIG("c23b_histogramme_ressources"); FIG("c17_matrice_RACI")

# ---- 3.7 Communications
h(d, "3.7 Gestion des communications", 2); fiche(6)
n = len(stk)
para(d, f"Avec {n} parties prenantes, le nombre de canaux de communication potentiels est n(n−1)/2 = {n * (n - 1) // 2} ; centraliser le reporting via le PMO réduit ce nombre. Le plan prévoit rapports hebdomadaires de chantier, tableau de bord mensuel du CODIR (EVM, risques, trésorerie), reporting trimestriel aux banques, bulletin mensuel aux riverains et formulaire de demande de changement.")
E("C = n(n − 1) / 2")
table(d, [["Information", "Destinataires", "Fréquence", "Canal", "Responsable"]] + [list(x) for x in ds.COMM_PLAN], "Plan de gestion des communications", widths=[3.4, 3.0, 2.5, 3.5, 2.5], size=8.5)
FIG("c34_reseau_communication")

# ---- 3.8 Risques
h(d, "3.8 Gestion des risques", 2); fiche(7)
para(d, f"Le registre compte {len(rk)} risques répartis en catégories (technique, coûts, délais, externe, ressources, qualité, juridique). Pour chacun, la probabilité, l'impact coût (minimum, mode, maximum) et l'impact délai sont estimés ; le score est le produit probabilité × impact sur une échelle 1–5 (probabilité : seuils de 10, 20, 35 et 55 % ; impact coût : 0,3, 1, 2 et 4 M MAD ; impact délai : 2, 4, 8 et 14 semaines). L'EMV inhérente totale est de {M(rk.emv_inh.sum())} M MAD ; après réponses elle tombe à {M(rk.emv_res.sum())} M MAD ({pc(1 - rk.emv_res.sum() / rk.emv_inh.sum(), 0)} de réduction), soit {nf(rk.emv_res.sum() / ev['contingency_left'])} fois la contingence restante de {M(ev['contingency_left'])} M : les réponses ne suffisent pas à rendre le budget sûr. Cinq risques sont critiques (score ≥ 15) avant réponse et deux après.")
tp = rk.sort_values("emv_inh", ascending=False).head(10)
table(d, [["Id", "Risque", "Catég.", "P", "Score", "EMV inh. (kMAD)", "EMV rés. (kMAD)", "Stratégie"]] + [[r.id, r.name, r.category, pc(r.p_inh, 0), int(r.score), kd(r.emv_inh / 1e3), kd(r.emv_res / 1e3), r.strategy] for r in tp.itertuples()], "Dix principaux risques par EMV", widths=[1.0, 4.3, 2.7, 1.0, 1.2, 1.6, 1.6, 2.3], size=8, align=["c", "l", "l", "c", "c", "r", "r", "l"])
FIG("c13_matrice_risques")
t = R["tree"]
para(d, f"**Arbre de décision.** Faut-il commander une étude géotechnique complémentaire (0,35 M MAD) ? Avec une probabilité de sol défavorable de {pc(t['p_bad'], 0)}, l'EMV sans étude est de {M(t['emv_no'], 2)} M et celle avec étude de {M(t['emv_yes'], 2)} M : la valeur de l'information est de {M(t['value_of_information'], 2)} M MAD (écart calculé avant arrondi des deux EMV). Décision : **{t['decision'].lower()}**.")
FIG("c30_arbre_decision")

# ---- 3.9 Approvisionnements
h(d, "3.9 Gestion des approvisionnements", 2); fiche(8)
best = sup.Score.idxmax()
para(d, f"Huit offres (fictives) pour la charpente métallique sont évaluées par un score pondéré dont les poids somment à 100 % (prix 20 %, qualité 15 %, délais 15 %, fiabilité 10 %, risques 10 %, capacité technique 10 %, coût total de possession 20 %). Les critères de coût sont normalisés par le minimum/valeur, les critères qualitatifs notés sur 10 puis ramenés sur 100. L'offre **{best.replace(' (fictif)', '')}** obtient {sup.Score.max():.1f}/100 et le rang 1 ; elle est la plus chère mais présente la meilleure combinaison qualité, délais et risque. La robustesse est testée par 2 000 perturbations aléatoires (Dirichlet) des poids : elle reste première dans {pc(R['supp_robust'][best], 0)} des cas.")
E("Score_i = Σ_k w_k × S_ik ,  Σ_k w_k = 100 %")
E("S_ik(coût) = 100 × min_j c_jk / c_ik")
table(d, [["Rang", "Fournisseur", "Prix (MAD)", "Délai (sem.)", "TCO (MAD)", "Score"]] + [[int(r.Rang), i.replace(" (fictif)", ""), kd(r.price), int(r.lead_weeks), kd(r.tco), nf(r.Score, 1)] for i, r in sup.sort_values("Rang").iterrows()], "Classement des offres", widths=[1, 5, 2.5, 2, 2.5, 1.5], size=9, align=["c", "l", "r", "c", "r", "r"])
FIG("c18_radar_fournisseurs"); FIG("c45_comparatif_offres")

# ---- 3.10 Parties prenantes
h(d, "3.10 Gestion des parties prenantes", 2); fiche(9)
para(d, f"Les {n} parties prenantes sont positionnées selon leur pouvoir et leur intérêt (échelle 1–5), avec le niveau d'engagement actuel et souhaité. L'écart moyen d'engagement est de {nf(stk.gap.mean())} ; {int((stk.gap >= 2).sum())} parties présentent un écart de 2 niveaux : {', '.join(stk[stk.gap >= 2].name)}. La priorité est calculée par pouvoir × intérêt × (1 + écart).")
table(d, [["Id", "Partie prenante", "Pouv.", "Int.", "Act.", "Souh.", "Quadrant", "Attentes"]] + [[r.id, r.name, r.power, r.interest, r.current, r.desired, r.quadrant, r.expectations] for r in stk.itertuples()], "Registre des parties prenantes", widths=[0.8, 3.8, 1, 0.9, 0.9, 1, 2, 5], size=8, align=["c", "l", "c", "c", "c", "c", "l", "l"])
FIG("c19_pouvoir_interet"); FIG("c35_matrice_engagement", width=12.6); FIG("c36_reseau_parties_prenantes", width=11.8)

# ============================================================ CHAPITRE 4
h(d, "Chapitre 4 – Performance financière et analyse de l'incertitude", 1, page_break=True)
h(d, "4.1 Coût du capital et structure de financement", 2)
para(d, f"Avec un taux sans risque de {pc(FIN['rf'])}, une prime de risque de marché de {pc(FIN['erp'])}, un bêta désendetté de {nf(FIN['beta_u'])} et une structure cible de 55 % de dette, le bêta endetté est de {nf(w['beta_l'])}, le coût des fonds propres de {pc(w['ke'])} (prime de taille de {pc(FIN['size_premium'])} incluse), le coût de la dette après impôt (IS de {pc(OPS['tax_rate'], 0)}) de {pc(w['kd_after_tax'])} et le **WACC de base de {pc(w['wacc'], 2)}**. Selon le scénario, le taux d'actualisation appliqué est de {pc(P_['wacc'])} (pessimiste), {pc(C['wacc'])} (central) et {pc(O_['wacc'])} (optimiste).")
h(d, "4.2 Flux de trésorerie et rentabilité", 2)
para(d, f"Le modèle est mensuel pendant les 18 mois de construction, puis annuel sur 10 ans d'exploitation avec valeur résiduelle. Le flux libre est FCF = EBITDA − impôt − variation du BFR − CAPEX + valeur terminale. Au scénario central, le CAPEX actualisé est de {M(C['pv_capex'])} M MAD, la valeur actuelle des flux d'exploitation de {M(C['pv_op'])} M, d'où une VAN de **{M(C['npv'])} M MAD**, un TRI de {pc(C['irr'])}, un indice de profitabilité de {nf(C['pi'])}, une récupération simple en {nf(C['payback'], 1)} ans et actualisée en {nf(C['payback_disc'], 1)} ans. La marge d'EBITDA de l'année 4 est de {pc(C['ebitda_margin_y4'], 0)} et le ROIC de {pc(C['roic_y4'])}.")
FIG("c26_cash_flows"); FIG("c27_VAN_taux")
h(d, "4.3 Scénarios", 2)
sc = ["Pessimiste", "Central", "Optimiste"]
table(d, [["Indicateur", "Pessimiste", "Central", "Optimiste"], ["CAPEX (M MAD)"] + [M(R["ind"][k]["capex"]) for k in sc], ["WACC"] + [pc(R["ind"][k]["wacc"]) for k in sc], ["VAN (M MAD)"] + [M(R["ind"][k]["npv"]) for k in sc], ["TRI"] + [pc(R["ind"][k]["irr"]) for k in sc], ["Indice de profitabilité"] + [nf(R["ind"][k]["pi"]) for k in sc],
           ["Récupération simple (ans)"] + [nf(R["ind"][k]["payback"], 1) for k in sc], ["Récupération actualisée (ans)"] + [("jamais" if np.isnan(R["ind"][k]["payback_disc"]) else nf(R["ind"][k]["payback_disc"], 1)) for k in sc], ["DSCR minimal"] + [nf(R["ind"][k]["dscr_min"]) for k in sc], ["DSCR moyen"] + [nf(R["ind"][k]["dscr_avg"]) for k in sc], ["TRI actionnaires"] + [pc(R["ind"][k]["irr_equity"]) for k in sc]],
      "Résultats financiers par scénario", widths=[4, 2.5, 2.5, 2.5], size=9.5, align=["l", "r", "r", "r"], bold_first=True)
para(d, f"Au scénario pessimiste, la VAN est de {M(P_['npv'])} M MAD, le TRI de {pc(P_['irr'])} et le DSCR minimal de {nf(P_['dscr_min'])} : la dette ne serait pas servie (covenant de 1,20). Le risque est donc financier avant d'être économique.")
FIG("c38_scenarios")
h(d, "4.4 Sensibilité, stress tests et seuils de rentabilité", 2)
rv = R["reverse"]
para(d, f"Le tornado fait varier une variable à la fois ; le prix (niveau des loyers et tarifs, libellé « prix de vente » dans le modèle) et le volume d'occupation dominent. L'analyse inverse (VAN = 0) donne les seuils suivants : prix −{nf((1 - rv['price_mult_for_NPV0']) * 100, 1)} %, volume −{nf((1 - rv['volume_mult_for_NPV0']) * 100, 1)} % (occupation de croisière d'équilibre de {pc(rv['occupancy_ss_for_NPV0'], 0)}), dépassement de CAPEX +{nf(rv['capex_overrun_pct_for_NPV0'] * 100, 1)} %, coûts d'exploitation +{nf((rv['opex_mult_for_NPV0'] - 1) * 100, 1)} %, WACC de {pc(rv['wacc_for_NPV0'])} et retard de mise en service de {rv['delay_months_for_NPV0']:.0f} mois.")
table(d, [["Variable", "Cas défavorable", "VAN (M)", "Cas favorable", "VAN (M)", "Amplitude (M)"]] + [[r.variable, r.low_label, M(r.npv_low), r.high_label, M(r.npv_high), M(r.swing)] for r in R["tornado"].itertuples()], "Sensibilité de la VAN (une variable à la fois)", widths=[4.5, 2, 1.8, 2, 1.8, 2], size=9, align=["l", "c", "r", "c", "r", "r"])
table(d, [["Stress test", "VAN (M MAD)"]] + [[r.stress, M(r.npv)] for r in R["stress"].itertuples()], "Stress tests nommés", widths=[10, 2.5], size=9.5, align=["l", "r"])
FIG("c14_tornado"); FIG("c24_matrice_VAN"); FIG("c25_surface_3D_VAN")
h(d, "4.5 Simulation de Monte Carlo", 2)
q = np.percentile(R["mc_df"].npv.values, [5, 10, 50, 90, 95]); fc = R["mc_df"].final_cost
para(d, f"Les {mc['n']:,} tirages".replace(",", " ") + f" (graine {mc['seed']}) conditionnés aux résultats du mois 9 donnent une VAN moyenne de {M(R['mc_df'].npv.mean())} M MAD, un percentile P10 de {M(q[1])} M, une médiane de {M(q[2])} M et un P90 de {M(q[3])} M. La probabilité de VAN négative est de **{pc(mc['p_npv_neg'], 1)}** et la perte moyenne dans les 10 % de cas les plus défavorables de {M(mc['es_npv_p10'])} M. Le coût final a pour médiane {M(fc.median())} M MAD, pour P80 {M(fc.quantile(.8))} M et pour P90 {M(fc.quantile(.9))} M ; P(coût > baseline de 88 M) = {pc(mc['p_cost_gt_baseline'], 0)} et P(coût > enveloppe de 90 M) = {pc(mc['p_cost_gt_funding'], 0)}.")
from models.montecarlo import TRI as _TRI
_m = {k: sum(v) / 3 for k, v in _TRI.items()}
para(d, f"**Pourquoi la VAN moyenne simulée ({M(R['mc_df'].npv.mean())} M MAD) est-elle très inférieure à la VAN du scénario central ({M(C['npv'])} M MAD) ?** Le scénario central décrit le plan sans aléas. La simulation part de l'avancement réel du mois 9 (CPI de {nf(ev['CPI'], 2)}), tire les variables dans des lois triangulaires dont la moyenne est défavorable (volume à {pc(_m['vol'], 0)} du plan, prix à {pc(_m['price'], 0)}, coûts d'exploitation à {pc(_m['opex'], 0)}, valeur résiduelle à {pc(_m['rv'], 0)}, gros œuvre à {pc(_m['go'], 0)}), ajoute {len(R['mc_meta']['event_freq'])} événements du registre des risques et prolonge la durée espérée du chemin critique à {nf(R['pert']['mu'], 1)} semaines au lieu de {int(R['T'])}. L'écart mesure le coût attendu de l'incertitude ; c'est la distribution, et non la VAN centrale, qui doit guider la décision d'investissement.")
table(d, [["Indicateur", "Ex ante", "Conditionné au mois 9"], ["P(VAN < 0)", pc(mc0["p_npv_neg"], 1), pc(mc["p_npv_neg"], 1)], ["P(coût final > baseline)", pc(mc0["p_cost_gt_baseline"], 1), pc(mc["p_cost_gt_baseline"], 1)], ["P(coût final > enveloppe)", pc(mc0["p_cost_gt_funding"], 1), pc(mc["p_cost_gt_funding"], 1)], ["P(retard > 3 mois)", pc(mc0["p_delay_gt3m"], 1), pc(mc["p_delay_gt3m"], 1)], ["Contingence P80 (M MAD)", M(mc0["contingency_p80"], 2), M(mc["contingency_p80"], 2)], ["Contingence P90 (M MAD)", M(mc0["contingency_p90"], 2), M(mc["contingency_p90"], 2)], ["Exposition attendue (M MAD)", M(mc0["expected_exposure"], 2), M(mc["expected_exposure"], 2)], ["Perte moyenne dans les 10 % pires (M MAD)", M(mc0["es_npv_p10"], 2), M(mc["es_npv_p10"], 2)]],
      "Résultats de Monte Carlo : versions ex ante et conditionnée", widths=[6, 3, 3.5], size=9.5, align=["l", "r", "r"], bold_first=True)
callout(d, "Interprétation.", f"La version ex ante, plus large, correspond à la situation du comité d'investissement au démarrage : la contingence P80 y est de {M(mc0['contingency_p80'])} M MAD, supérieure aux 8 M prévus. La version conditionnée, retenue pour le pilotage, intègre les {M(ev['AC'])} M MAD déjà dépensés ; elle ramène la contingence P80 à {M(mc['contingency_p80'])} M, soit à peine plus que la contingence prévue.")
FIG("c15_histogramme_MC_VAN", width=13.4); FIG("c16_courbes_cumulatives", width=14.5); FIG("c28_fan_chart", width=13.8); FIG("c29_boxplot_retard", width=14.2)

# ============================================================ CHAPITRE 5
h(d, "Chapitre 5 – Pilotage intégré, outils et recommandations", 1, page_break=True)
h(d, "5.1 Système d'alertes et de recommandations (règles déterministes)", 2)
para(d, "Le système n'est pas de l'intelligence artificielle : il applique 18 règles transparentes, chacune définie par un indicateur, un sens (plus bas = plus grave, ou l'inverse), un seuil d'attention, un seuil critique et une recommandation. Les mêmes règles sont écrites en Python (models/rules.py) et en formules Excel (feuille Alertes) ; le script de vérification compare les 18 valeurs et les 18 statuts. Cette conception rend chaque alerte auditable et reproductible ; un modèle prédictif pourrait s'y ajouter ultérieurement.")
fmtv = lambda r: (f"{r.value * 100:.1f} %".replace(".", ",") if "%" in r.fmt else nf(r.value, 2))
table(d, [["Id", "Domaine", "Indicateur", "Valeur", "Statut"]] + [[r.id, r.domain, r.indicator, fmtv(r), r.status] for r in AL.sort_values("id").itertuples()], "État des 18 alertes au mois 9 (scénario central)", widths=[1, 2.3, 8, 1.7, 2], size=8.5, status_col=4, align=["c", "l", "l", "r", "c"])
para(d, f"Résultat : {int((AL.status == 'CRITIQUE').sum())} alertes critiques, {int((AL.status == 'ATTENTION').sum())} d'attention et {int((AL.status == 'OK').sum())} indicateurs dans la cible. Les recommandations associées aux alertes critiques sont les suivantes.")
for r in AL[AL.status == "CRITIQUE"].itertuples():
    callout(d, f"{r.id} – {r.indicator} ({fmtv(r)}).", r.recommendation, fill="FEF2F2", border="EF4444")
h(d, "5.2 Tableaux de bord et PMIS", 2)
para(d, "Le classeur Excel PMIS contient 32 feuilles : pilotage (Accueil, Guide), hypothèses, charte, matrice des 49 processus, WBS/CBS, échéancier et Gantt, EVM, finance (financement, flux, scénarios, sensibilité), Monte Carlo, registres (risques, qualité, parties prenantes, communication, changements), alertes et KPI, quatre tableaux de bord (exécutif, financier, projet, risques), audit initial, contrôles et dictionnaire. Le sélecteur de scénario (liste déroulante de l'Accueil) recalcule l'ensemble des indicateurs et des graphiques ; l'essai dans Excel réel avec les trois scénarios a confirmé les écarts relatifs ≤ 4·10⁻⁸ par rapport à Python.")
FIG("c37_dashboard_global")
h(d, "5.3 Feuille de route et gouvernance du pilotage", 2)
FIG("c20_roadmap")
h(d, "5.4 Recommandations de management", 2)
bl(d, ["**Sécuriser le prix et l'occupation** : pré-commercialisation et baux fermes avant l'engagement final de la dette ; la VAN s'annule pour une baisse de prix de 5 %.", f"**Protéger le délai** : annoncer une date P80, accélérer d'une semaine A03, D05, F02 et F03 (surcoût de 0,12 M MAD) et prévoir une réserve de délai de {int(round(R['pert']['mu'] - R['T']))} à {int(round(R['pert']['mu'] + 0.8416 * R['pert']['sd'] - R['T']))} semaines (P50 à P80).", "**Relever la contingence** de 8,0 à environ 8,5 M MAD (P80) et la réserve de management à 3 M MAD.", "**Traiter la qualité** : points d'arrêt sur le béton et le dallage, plan de prévention, objectif de Cpk ≥ 1,33.", "**Renforcer le covenant** : au scénario pessimiste le DSCR tombe à 0,41 ; négocier un différé plus long ou un soutien des actionnaires.", "**Industrialiser le pilotage** : revues mensuelles du CODIR sur le PMIS, seuil d'escalade des changements à 250 kMAD."], style="List Number")
h(d, "5.5 Validation, limites et perspectives", 2)
para(d, "La vérification a combiné quatre approches : (1) un moteur de calcul indépendant évaluant le classeur Excel hors ligne ; (2) Excel 16 réel, avec bascule des trois scénarios par la liste déroulante ; (3) la comparaison de 139 valeurs entre le classeur et le modèle Python (CPM, PERT, EVM, EAC, WACC, scénarios, DSCR, Monte Carlo, risques, qualité, parties prenantes, offres, alertes, audit) ; (4) 16 contrôles d'intégrité internes au classeur. Résultat : 139 valeurs concordantes sur 139 et 16 contrôles sur 16 satisfaits ; les seules erreurs #N/A du classeur sont volontaires (valeurs EV/AC au-delà du mois d'état et délai de récupération actualisé « non atteint »).")
table(d, [["Limite / non réalisé", "Alternative ou justification"], ["Données fictives", "Méthode démontrée, conclusions non transposables à un projet réel."], ["Pas de VBA, Power Query ni Power Pivot", "Formules natives et tableaux structurés ; aucune dépendance aux macros."], ["Tirages Monte Carlo figés dans Excel", "Tirages issus de Python ; la VAN de chaque ligne est recalculée en formule. Simulation relançable dans l'application Dash."], ["Nivellement (CP-SAT) et crashing (LP) en Python", "Résultats exposés dans Excel (feuille Echeancier) et Dash ; Solveur Excel utilisable manuellement."], ["XLOOKUP limité à une cellule d'affichage", "Fonction disponible uniquement dans Microsoft 365 ; INDEX/EQUIV partout ailleurs."], ["Taux d'IS de 20 % et détails du PMBOK® 8", "À valider (loi de finances en vigueur ; guide publié)."]], "Limites assumées", widths=[5.5, 10], size=9)
h(d, "5.6 Conclusion générale", 2)
para(d, f"Le projet d'entrepôt logistique est financièrement viable au scénario central (VAN de {M(C['npv'])} M MAD, TRI de {pc(C['irr'])} pour un WACC de {pc(w['wacc'], 2)}), mais sa marge de sécurité est étroite : il perd sa rentabilité pour une baisse de prix de 5 % ou un retard de {rv['delay_months_for_NPV0']:.0f} mois, et il est exposé à un risque de défaut de service de la dette au scénario pessimiste. Les dérives observées à mi-parcours (CPI de {nf(ev['CPI'], 2)}, SPI de {nf(ev['SPI'], 2)}) restent absorbables par la baseline, mais la probabilité de tenir 78 semaines est de {pc(R['pert']['p_on_time'])}. La contribution principale de ce travail est de relier, dans un modèle unique et vérifié, les dix domaines du PMBOK® et la création de valeur financière, et de la restituer par des outils (Excel, Dash, présentation) directement exploitables par le pilotage mensuel. Les perspectives sont l'intégration de données réelles (ERP, planning), l'ajout de modèles prédictifs aux règles d'alerte et l'adoption d'une approche hybride pour les équipements et le WMS, conformément aux éditions récentes du PMBOK®.")

# ============================================================ BIBLIOGRAPHIE
h(d, "Bibliographie (APA 7e édition)", 1, page_break=True)
REFS = ["Brealey, R. A., Myers, S. C., & Allen, F. (2020). *Principles of corporate finance* (13th ed.). McGraw-Hill Education.", "Damodaran, A. (2012). *Investment valuation: Tools and techniques for determining the value of any asset* (3rd ed.). Wiley.", "Fleming, Q. W., & Koppelman, J. M. (2016). *Earned value project management* (4th ed.). Project Management Institute.",
        "Hamada, R. S. (1972). The effect of the firm's capital structure on the systematic risk of common stocks. *The Journal of Finance, 27*(2), 435–452.", "Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature, 585*, 357–362.", "Kelley, J. E., & Walker, M. R. (1959). Critical-path planning and scheduling. *Proceedings of the Eastern Joint Computer Conference*, 160–173.",
        "Kerzner, H. (2017). *Project management: A systems approach to planning, scheduling, and controlling* (12th ed.). Wiley.", "Malcolm, D. G., Roseboom, J. H., Clark, C. E., & Fazar, W. (1959). Application of a technique for research and development program evaluation. *Operations Research, 7*(5), 646–669.", "Modigliani, F., & Miller, M. H. (1958). The cost of capital, corporation finance and the theory of investment. *The American Economic Review, 48*(3), 261–297.",
        "Montgomery, D. C. (2019). *Introduction to statistical quality control* (8th ed.). Wiley.", "Nelsen, R. B. (2006). *An introduction to copulas* (2nd ed.). Springer.", "Plotly Technologies Inc. (2015). *Collaborative data science*. Plotly Technologies Inc.", "Project Management Institute. (2017). *A guide to the project management body of knowledge (PMBOK® guide)* (6th ed.). Author.",
        "Project Management Institute. (2019). *The standard for earned value management*. Author.", "Project Management Institute. (2021). *A guide to the project management body of knowledge (PMBOK® guide) and the standard for project management* (7th ed.). Author.", "Sharpe, W. F. (1964). Capital asset prices: A theory of market equilibrium under conditions of risk. *The Journal of Finance, 19*(3), 425–442.",
        "Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272.", "Vose, D. (2008). *Risk analysis: A quantitative guide* (3rd ed.). Wiley."]
for r in REFS:
    par = d.add_paragraph(); pf = par.paragraph_format; pf.left_indent = Cm(1.0); pf.first_line_indent = Cm(-1.0); pf.space_after = Pt(5)
    for i, t in enumerate(r.split("*")):
        if t: run = par.add_run(t); run.italic = (i % 2 == 1)
p(d, "Références réglementaires marocaines mentionnées dans le cas (citées à titre indicatif, à vérifier dans leur version en vigueur) : loi n° 12-03 relative aux études d'impact sur l'environnement ; loi n° 12-90 relative à l'urbanisme ; loi n° 65-99 formant Code du travail. La 8e édition du PMBOK® Guide (PMI, 2025) n'est mentionnée qu'à titre de comparaison ; ses détails restent à vérifier sur le guide publié.", italic=True, size=9.5, color=GREY)

# ============================================================ ANNEXES
h(d, "Annexes", 1, page_break=True)
h(d, "Annexe A – Matrice des 49 processus du PMBOK® (6e édition)", 2)
table(d, [["N°", "Processus", "Domaine", "Groupe"]] + [[n_, l_, pmbok.DOMAINS[dm][0], pmbok.GROUPS[g]] for n_, l_, dm, g in pmbok.PROCESSES], "Les 49 processus", widths=[1, 8.5, 3, 3.5], size=8.5, align=["c", "l", "l", "l"])
h(d, "Annexe B – Registre complet des risques", 2)
table(d, [["Id", "Risque", "Catég.", "P inh.", "P rés.", "Score", "Sc. rés.", "EMV inh. (k)", "EMV rés. (k)", "Propriétaire"]] + [[r.id, r.name, r.category, pc(r.p_inh, 0), pc(r.p_res, 0), int(r.score), int(r.score_res), kd(r.emv_inh / 1e3), kd(r.emv_res / 1e3), r.owner] for r in rk.itertuples()], "Registre des 25 risques", widths=[1.0, 3.5, 3.1, 1.1, 1.1, 1.1, 1.1, 1.5, 1.5, 2.5], size=7.5, align=["c", "l", "l", "c", "c", "c", "c", "r", "r", "l"])
h(d, "Annexe C – Règles d'alerte et seuils", 2)
table(d, [["Id", "Domaine", "Indicateur", "Sens", "Attention", "Critique"]] + [[r[0], r[1], r[2], "plus bas = grave" if r[3] == "lower" else "plus haut = grave", r[4], r[5]] for r in RL.RULES], "Les 18 règles déterministes", widths=[1.2, 2.3, 6.2, 2.7, 1.8, 1.7], size=8.5, align=["c", "l", "l", "l", "c", "c"])
h(d, "Annexe D – Dictionnaire de données (extrait du classeur)", 2)
table(d, [["Feuille", "Champ / zone", "Description", "Unité"]] + [list(x) for x in xl_e.FIELDS], "Dictionnaire des champs", widths=[3.1, 3.0, 7.6, 1.8], size=8)
h(d, "Annexe E – Documentation des formules", 2)
table(d, [["Domaine", "Formule"]] + [list(x) for x in xl_e.FORMULAS], "Formules du modèle (Excel et Python)", widths=[2.5, 13], size=8.5, bold_first=True)
h(d, "Annexe F – Structure du classeur Excel PMIS", 2)
table(d, [["Feuille", "Rôle", "Saisie", "Restitution"]] + [list(x) for x in xl_e.SHEET_INFO], "Feuilles du classeur", widths=[3.1, 5.3, 3.9, 3.8], size=8)
h(d, "Annexe G – Contrôle de cohérence entre livrables", 2)
table(d, [["Élément", "Valeur", "Où la retrouver"], ["Exigences / changements / décisions", f"{len(ds.REQUIREMENTS)} / {len(ds.CHANGES)} / {len(ds.DECISIONS)}", "Registres Excel, annexes, Dash"], ["Activités / dépendances", f"40 / {int(sum(len([x for x in s.split(',') if x]) for s in acts.preds))}", "Echeancier, Gantt, présentation"], ["Risques / parties prenantes", f"{len(rk)} / {len(stk)}", "Risques, Parties_Prenantes"], ["Règles d'alerte", "18", "Alertes, rules.py, Dash"], ["VAN centrale", f"{M(C['npv'], 3)} M MAD", "Accueil, Scenarios, Dash, présentation"], ["EAC retenu", f"{M(ev['EAC_selected'], 3)} M MAD", "EVM, Dash_Projet"], ["P(finir ≤ 78 sem.)", pc(R['pert']['p_on_time']), "Echeancier, Alertes"]], "Chiffres communs à tous les livrables", widths=[5, 3.5, 6], size=9)

# ============================================================ PAGINATION
for i, s in enumerate(d.sections): footer_pages(s, "Benchrif M. Y. – Encadrant : Prof. R. El Fellahi – Données fictives")
d.core_properties.title = "Pilotage intégré et optimisation de la performance d'un projet d'investissement selon les 10 domaines PMBOK"; d.core_properties.author = "Mohamed Youssef Benchrif"
d.save(OUT); print("OK", OUT)
