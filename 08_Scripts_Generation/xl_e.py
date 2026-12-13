"""Feuilles Excel E : audit des documents d'origine, contrôles d'intégrité, dictionnaire de données, navigation d'accueil."""
import numpy as np
from xl_core import *
from xl_a import POS, FIRST, N
from models.config import *
from models import audit as AU
from xl_d import _status_cf

SHEET_INFO = [
 ("Accueil", "Pilotage global", "Scénario actif (liste déroulante)", "Cartes KPI, état des contrôles, navigation"),
 ("Guide", "Mode d'emploi, conventions, limites", "—", "—"),
 ("Hypotheses", "Toutes les hypothèses saisies (budget, calendrier, finances, scénarios, seuils)", "Cellules jaunes", "Noms définis, scénario sélectionné Sc_*"),
 ("WBS_CBS", "Découpage (40 activités), budgets par lot, CBS, phases", "Budgets, parts CBS (Hypotheses)", "BudgetLots, contrôle budget"),
 ("Echeancier", "PERT/CPM : ES, EF, LS, LF, marges, chemin critique, probabilité de délai", "O, M, P, relations, retards réels", "T_Base, T_TE, T_Prev, N_Crit, PERT_*"),
 ("Gantt", "Diagramme de Gantt (mise en forme conditionnelle)", "—", "Visualisation par semaine"),
 ("Ressources", "RBS, matrice d'affectation, charge hebdomadaire, RACI", "Unités par activité, capacités", "Surcharges, contrôle RACI"),
 ("EVM", "Valeur acquise par lot, indicateurs et 4 EAC", "Avancement %, k réel, k prévisionnel", "EV_*, EAC_*, TCPI_*, Cont_*"),
 ("EVM_Mensuel", "PV / EV / AC mensuels (courbe en S)", "Poids de décaissement (Hypotheses)", "Courbes X:AC"),
 ("Flux_Tresorerie", "Modèle de flux libres du scénario actif", "Hypotheses + scénario", "VAN_Sel, TRI_Sel, IP_Sel, Payback_Sel"),
 ("Financement", "Dette, intérêts intercalaires, DSCR, TRI actionnaires", "Structure de financement", "Dette0, IDC, DSCRmin, TRIeq"),
 ("Scenarios", "Trois modèles complets et synthèse comparée", "Table des scénarios (Hypotheses)", "VAN_Scn, TRI_Scn"),
 ("Sensibilite", "Tornado, grille prix × volume, VAN vs taux, stress tests, seuils", "—", "S_Base, tableaux"),
 ("Monte_Carlo", "10 000 tirages corrélés (graine fixe) + VAN en formule", "Tirages Python figés ; hypothèses financières", "MC_* (statistiques, contingence P80/P90)"),
 ("PMBOK_49", "Matrice 49 processus × 10 domaines × 5 groupes", "—", "CtrlPMBOK"),
 ("Charte", "Charte du projet, jalons calculés, critères de succès", "—", "—"),
 ("Risques", "Registre de 25 risques : scores, EMV, niveaux", "Probabilités, coûts, retards, réponses", "EMV_Inh, EMV_Res, N_RisqCrit"),
 ("Matrice_Risques", "Matrice 5×5 inhérente et résiduelle", "—", "Identifiants par case"),
 ("Approvisionnements", "Scoring multicritère et TCO des offres", "Notes, poids", "AO_Gagnant, CtrlPoidsAO"),
 ("Qualite", "Pareto, coût de la qualité, conformité, carte I-MR, Cpk", "Données de contrôle", "TauxConf, Cpk, COQ_Total, COQ_NC_pct"),
 ("Parties_Prenantes", "Pouvoir/intérêt, engagement, priorités", "Notes d'engagement", "EcartEngagement"),
 ("Communication", "Plan de communication, canaux n(n−1)/2", "—", "—"),
 ("Registres", "Exigences, changements, décisions, bénéfices", "Statuts, impacts", "Chg_Cout, Chg_PctCont, N_ExigTracees"),
 ("Alertes", "18 règles déterministes (aucune IA)", "Seuils", "N_AlertCrit, N_AlertWarn"),
 ("KPI", "Indicateurs par domaine PMBOK avec sparklines", "—", "—"),
 ("Dash_Executif / Dash_Financier / Dash_Projet / Dash_Risques", "Quatre tableaux de bord natifs", "—", "Graphiques rafraîchis automatiquement"),
 ("Audit_Initial", "Reproduction du cas d'origine (5 M DH) et anomalies A01–A13", "Flux d'origine", "Écarts vs documents"),
 ("Controles", "Contrôles d'intégrité et écarts vs références", "—", "CheckGlobal"),
 ("Dictionnaire", "Ce tableau, champs, noms définis, formules", "—", "—"),
]

NAME_DESC = {
 "PMB": "Budget du projet à l'achèvement (BAC), hors contingence", "BaseCout": "Baseline des coûts = BAC + contingence", "Contingence": "Réserve pour risques identifiés (10 % du BAC)", "ReserveMgmt": "Réserve de management (inconnus inconnus), hors baseline",
 "Enveloppe": "Enveloppe de financement = baseline + réserve de management", "Scenario": "Scénario actif (Accueil)", "WACC0": "WACC de base (CAPM, Hamada, structure cible)", "WACC_Sel": "WACC appliqué au scénario actif",
 "VAN_Sel": "VAN du scénario actif (MAD)", "TRI_Sel": "TRI du scénario actif (XIRR)", "IP_Sel": "Indice de profitabilité", "Payback_Sel": "Délai de récupération simple (années après mise en service)", "PaybackAct_Sel": "Délai de récupération actualisé",
 "T_Base": "Durée CPM baseline (semaines)", "T_TE": "Durée CPM sur durées PERT espérées", "T_Prev": "Fin prévisionnelle (semaines)", "N_Crit": "Nombre d'activités critiques", "PERT_mu": "Durée espérée PERT du chemin critique", "PERT_sd": "Écart-type PERT",
 "PERT_p78": "P(fin ≤ 78 semaines)", "Retard_Prev": "T_Prev − T_Base (semaines)", "EV_PV": "Valeur planifiée à date", "EV_EV": "Valeur acquise à date", "EV_AC": "Coût réel à date", "EV_CPI": "Indice de performance des coûts EV/AC",
 "EV_SPI": "Indice de performance des délais EV/PV", "EV_BAC": "BAC dans la feuille EVM", "EAC_typ": "EAC = BAC / CPI", "EAC_aty": "EAC = AC + BAC − EV", "EAC_cs": "EAC = AC + (BAC − EV)/(CPI·SPI)", "EAC_bu": "EAC ascendant (retenu)",
 "TCPI_BAC": "Indice de performance à atteindre pour finir au BAC", "TCPI_EAC": "TCPI vis-à-vis de l'EAC", "Cont_Util": "Contingence consommée", "Cont_Rest": "Contingence restante", "DSCRmin": "DSCR minimal sur la durée de la dette",
 "TRIeq": "TRI actionnaires", "Dette0": "Dette à la mise en service (intérêts intercalaires inclus)", "IDC": "Intérêts intercalaires capitalisés", "MC_mean": "VAN moyenne Monte Carlo", "MC_p10": "VAN P10 (Monte Carlo)", "MC_pneg": "P(VAN < 0)",
 "MC_c80": "Coût final P80", "MC_cont80": "Contingence recommandée P80", "EMV_Inh": "EMV inhérente totale", "EMV_Res": "EMV résiduelle totale", "TauxConf": "Conformité au premier contrôle", "Cpk": "Capabilité du procédé (béton)",
 "AO_Gagnant": "Offre classée 1re par le scoring", "CheckGlobal": "Synthèse des contrôles d'intégrité", "N_AlertCrit": "Nombre d'alertes critiques", "Surface": "Surface utile (m²)", "DateDebut": "Date de démarrage du chantier", "DureeMois": "Durée de construction (mois)",
}

FIELDS = [
 ("Hypotheses", "Colonnes B:D du tableau des scénarios", "Multiplicateurs (CAPEX, prix, volume, opex, valeur résiduelle), retard en mois, décalages de WACC et de coût de la dette", "ratio / mois / points"),
 ("Echeancier", "O / M / P", "Durées optimiste / modale / pessimiste d'une activité", "semaines"), ("Echeancier", "te", "Durée espérée PERT = (O + 4M + P) / 6", "semaines"), ("Echeancier", "Variance", "((P − O) / 6)²", "semaines²"),
 ("Echeancier", "ES / EF / LS / LF", "Début au plus tôt / fin au plus tôt / début au plus tard / fin au plus tard", "semaines"), ("Echeancier", "MT / ML", "Marge totale (LS − ES) / marge libre", "semaines"),
 ("EVM", "% avancement", "Avancement physique mesuré du lot (0–100 %)", "%"), ("EVM", "k réel", "Coefficient AC / EV du lot à date", "ratio"), ("EVM", "k prévisionnel", "Coefficient de dérive attendu sur le reste à faire", "ratio"),
 ("Risques", "P inh. / P rés.", "Probabilité avant / après réponse", "%"), ("Risques", "Coût min / probable / max", "Triangulaire du coût si le risque survient", "MAD"), ("Risques", "Score", "Probabilité (1–5) × Impact (1–5)", "points"),
 ("Risques", "EMV", "Probabilité × coût moyen", "MAD"), ("Approvisionnements", "TCO", "Prix + maintenance/garantie + pénalités attendues + logistique", "MAD"), ("Approvisionnements", "Score", "Σ poids × notes normalisées (0–100)", "points"),
 ("Qualite", "MR / LCS / LCI", "Étendue mobile / limites X̄ ± 2,66·MR̄", "MPa"), ("Qualite", "Cpk", "(X̄ − LSL) / (3σ), σ = MR̄/1,128", "ratio"), ("Parties_Prenantes", "Priorité", "Pouvoir × intérêt × (1 + écart d'engagement)", "points"),
 ("Flux_Tresorerie", "FCF", "EBITDA − impôt − ΔBFR − CAPEX + valeur terminale (avant frais financiers)", "MAD"), ("Flux_Tresorerie", "Facteur d'actualisation", "(1 + WACC)^(−t), t = jours / 365", "ratio"),
 ("Financement", "DSCR", "CFADS / service de la dette", "ratio"), ("Monte_Carlo", "Tirages", "Variables corrélées (copule gaussienne, graine 20260105) issues du modèle Python", "—"), ("Alertes", "Statut", "OK / ATTENTION / CRITIQUE selon deux seuils par règle", "—"),
]

FORMULAS = [
 ("CPM", "ES = max(EF des prédécesseurs) ; EF = ES + d ; LF = min(LS des successeurs) ; LS = LF − d ; MT = LS − ES ; critique si MT = 0"),
 ("PERT", "te = (O + 4M + P)/6 ; σ² = ((P − O)/6)² ; P(T ≤ D) = Φ((D − μ)/σ), μ et σ sur le chemin critique"),
 ("EVM", "CV = EV − AC ; SV = EV − PV ; CPI = EV/AC ; SPI = EV/PV ; EAC = BAC/CPI | AC + BAC − EV | AC + (BAC − EV)/(CPI·SPI) | AC + Σ reste à faire ré-estimé ; TCPI = (BAC − EV)/(BAC − AC)"),
 ("WACC", "ke = rf + β_L (ERP) + primes ; β_L = β_U (1 + (1 − t) D/E) ; WACC = E/V ke + D/V kd (1 − t)"),
 ("VAN", "VAN = Σ FCF_t / (1 + WACC)^t, t en années (jours / 365) ; forme fermée SUMPRODUCT identique au tableau détaillé"),
 ("TRI", "Taux tel que VAN = 0 (XIRR sur dates réelles) ; IP = VA(flux d'exploitation) / VA(CAPEX) ; payback = année où le cumul devient ≥ 0 (interpolation linéaire)"),
 ("Dette", "Intérêts intercalaires capitalisés pendant la construction ; 1 an de différé ; annuités constantes PMT ; DSCR = CFADS / service ; TRI actionnaires = XIRR des flux aux actionnaires"),
 ("EMV", "EMV = probabilité × impact moyen ; réduction = 1 − EMV résiduelle / EMV inhérente"),
 ("Monte Carlo", "VAN_i = f(CAPEX_i, retard_i, prix_i, volume_i, opex_i, WACC_i) ; P10…P90 = PERCENTILE.INC ; contingence P80 = max(coût P80 − BAC ; 0)"),
 ("Scoring", "Note normalisée : min/valeur × 100 pour les critères « coût », valeur × 10 pour les notes /10 ; score = Σ poids × note"),
 ("I-MR", "σ = MR̄ / 1,128 ; LCS/LCI = X̄ ± 2,66 MR̄ ; Cpk = (X̄ − LSL)/(3σ)"),
]


def build_audit(B, R):
    ws = B.sheet("Audit_Initial", "Audit des documents d'origine : cas à 5 M DH reproduit et recalculé", "Les chiffres des documents sont reproduits en formules, comparés aux valeurs publiées, puis les 13 anomalies sont listées.", "#64748B", [34, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14])
    F = B.F; c0 = AU.CF0
    ws.write(3, 0, "1. Flux d'origine (MAD) et indicateurs recalculés", F("sec")); ws.write(4, 0, "Taux d'actualisation", F("lbl")); ws.write(4, 1, 0.10, F("inp", "0.0%")); B.name("AuTaux", A("Audit_Initial", 4, 1))
    ws.write(5, 0, "Année", F("h"))
    for t in range(6): ws.write(5, 1 + t, t, F("h"))
    labs = ["Flux", "Facteur d'actualisation", "Flux actualisé", "Cumul", "Cumul actualisé", "Récup. simple (fraction)", "Récup. actualisée (fraction)"]
    for i, l in enumerate(labs): ws.write(6 + i, 0, l, F("txt"))
    for t in range(6):
        c = cn(1 + t); p = cn(t)
        ws.write(6, 1 + t, float(c0[t]), F("inp", "#,##0")); ws.write_formula(7, 1 + t, f"=1/(1+AuTaux)^{c}$6", F("calc", "0.0000")); ws.write_formula(8, 1 + t, f"={c}7*{c}8", F("calc", "#,##0"))
        ws.write_formula(9, 1 + t, f"=SUM($B$7:{c}7)", F("calc", "#,##0")); ws.write_formula(10, 1 + t, f"=SUM($B$9:{c}9)", F("calc", "#,##0"))
        if t == 0: ws.write(11, 1, 0, F("calc", "0.00")); ws.write(12, 1, 0, F("calc", "0.00"))
        else:
            ws.write_formula(11, 1 + t, f"=IF(AND({p}10<0,{c}10>=0),({c}$6-1)+(-{p}10)/{c}7,0)", F("calc", "0.00")); ws.write_formula(12, 1 + t, f"=IF(AND({p}11<0,{c}11>=0),({c}$6-1)+(-{p}11)/{c}9,0)", F("calc", "0.00"))
    ind = [("VAN", "=SUM(B9:G9)", "#,##0", "AuVAN"), ("TRI", "=IRR(B7:G7)", "0.00%", "AuTRI"), ("Délai de récupération simple (ans)", "=SUM(C12:G12)", "0.00", "AuPB"), ("Délai de récupération actualisé (ans)", "=SUM(C13:G13)", "0.00", "AuPBD"), ("Indice de profitabilité", "=1+AuVAN/-B7", "0.000", "AuIP")]
    for i, (l, fo, nf, nm) in enumerate(ind): ws.write(14 + i, 0, l, F("lbl")); ws.write_formula(14 + i, 1, fo, F("calc", nf, bold=True)); B.name(nm, A("Audit_Initial", 14 + i, 1))
    ws.write(14, 3, "Document : VAN 289 486 DH ; TRI 12,2 % ; récupération 3,63 ans ; IP 1,058 (à comparer ci-contre)", B.f(italic=True, font_color="#64748B"))
    # EVM d'origine
    r = 21; ws.write(r, 0, "2. EVM d'origine (BAC = 5 M DH ; mois 6/18 ; EV = 0,90 PV ; AC = 1,05 PV)", F("sec"))
    evm0 = [("BAC", "=5000000", "#,##0"), ("PV = BAC × 6/18", "=B23*6/18", "#,##0"), ("EV = 0,90 × PV", "=0.9*B24", "#,##0"), ("AC = 1,05 × PV", "=1.05*B24", "#,##0"), ("CPI = EV/AC", "=B25/B26", "0.000"), ("SPI = EV/PV", "=B25/B24", "0.000"),
            ("EAC = BAC/CPI", "=B23/B27", "#,##0"), ("EAC atypique = AC + BAC − EV", "=B26+B23-B25", "#,##0"), ("EAC = AC + (BAC − EV)/(CPI·SPI)", "=B26+(B23-B25)/(B27*B28)", "#,##0"), ("TCPI = (BAC − EV)/(BAC − AC)", "=(B23-B25)/(B23-B26)", "0.000"), ("VAC = BAC − EAC", "=B23-B29", "#,##0")]
    for i, (l, fo, nf) in enumerate(evm0): ws.write(r + 1 + i, 0, l, F("txt")); ws.write_formula(r + 1 + i, 1, fo, F("calc", nf, bold=(i in (4, 5, 6))))
    B.name("AuCPI", A("Audit_Initial", r + 5, 1)); B.name("AuEAC", A("Audit_Initial", r + 7, 1))
    # sensibilité recalculée
    s0 = 36; ws.write(s0, 0, "3. Tableau de sensibilité du rapport : recalcul exact", F("sec"))
    for j, t in enumerate(["Cas", "CAPEX t0", "Coef. flux", "Taux", "F0", "F1", "F2", "F3", "F4", "F5", "VAN recalculée", "TRI recalculé", "VAN du document", "TRI du document", "Écart VAN", "Statut"]): ws.write(s0 + 1, j, t, F("h"))
    ws.set_column(9, 15, 14)
    cases = [("Cas de base", 5e6, 1.0, .10, 289486, .122), ("CAPEX +10 %", 5.5e6, 1.0, .10, -210514, .091), ("Flux annuels −10 %", 5e6, .9, .10, -42300, .097), ("Taux d'actualisation 12 %", 5e6, 1.0, .12, -68200, None), ("Flux +10 %", 5e6, 1.1, .10, 614280, .148), ("EAC EVM (+16,7 % de CAPEX)", 5833333, 1.0, .10, -544000, .075)]
    for i, (n_, cx, k, r_, dv, dt) in enumerate(cases):
        rr = s0 + 2 + i; e = rr + 1
        ws.write(rr, 0, n_, F("txt")); ws.write(rr, 1, cx, F("inp", "#,##0")); ws.write(rr, 2, k, F("inp", "0.00")); ws.write(rr, 3, r_, F("inp", "0%"))
        ws.write_formula(rr, 4, f"=-B{e}", F("calc", "#,##0"))
        for t in range(5): ws.write_formula(rr, 5 + t, f"=C{e}*${cn(2+t)}$7", F("calc", "#,##0"))
        ws.write_formula(rr, 10, f"=E{e}+NPV(D{e},F{e}:J{e})", F("calc", "#,##0", bold=True)); ws.write_formula(rr, 11, f"=IRR(E{e}:J{e})", F("calc", "0.0%"))
        ws.write(rr, 12, dv, F("inp", "#,##0")); (ws.write(rr, 13, dt, F("inp", "0.0%")) if dt is not None else ws.write(rr, 13, "n/c", F("txt"))); ws.write_formula(rr, 14, f"=K{e}-M{e}", F("calc", "#,##0")); ws.write_formula(rr, 15, f'=IF(ABS(O{e})<2000,"Exact","Erroné")', F("calc", bold=True, align="center"))
    ws.conditional_format(s0 + 2, 15, s0 + 7, 15, {"type": "cell", "criteria": "==", "value": '"Erroné"', "format": B.f(bg_color="#FECACA", font_color="#991B1B", bold=True)}); ws.conditional_format(s0 + 2, 15, s0 + 7, 15, {"type": "cell", "criteria": "==", "value": '"Exact"', "format": B.f(bg_color="#D1FAE5", font_color="#065F46", bold=True)})
    ws.write(s0 + 9, 0, "Nombre de VAN erronées dans le document", F("lbl")); ws.write_formula(s0 + 9, 3, f'=COUNTIF(P{s0+3}:P{s0+8},"Erroné")', F("calc", "0", bold=True)); B.name("AuNbErr", A("Audit_Initial", s0 + 9, 3))
    # anomalies
    a0 = s0 + 12; ws.write(a0 - 1, 0, "4. Registre des anomalies et corrections", F("sec"))
    for j, (t, c0_, c1_) in enumerate([("Id", 0, 0), ("Gravité", 1, 1), ("Source", 2, 3), ("Constat", 4, 9), ("Correction apportée", 10, 14)]):
        (ws.merge_range(a0, c0_, a0, c1_, t, F("h")) if c1_ > c0_ else ws.write(a0, c0_, t, F("h")))
    for i, (id_, gr, src, cst, cor) in enumerate(AU.ANOMALIES):
        rr = a0 + 1 + i; ws.write(rr, 0, id_, F("txt")); ws.write(rr, 1, gr, F("txt")); ws.merge_range(rr, 2, rr, 3, src, F("txt")); ws.merge_range(rr, 4, rr, 9, cst, F("txt")); ws.merge_range(rr, 10, rr, 14, cor, F("txt")); ws.set_row(rr, 78)
    ws.conditional_format(a0 + 1, 1, a0 + len(AU.ANOMALIES), 1, {"type": "cell", "criteria": "==", "value": '"Critique"', "format": B.f(bg_color="#FECACA", bold=True)})
    POS["audit_n"] = len(AU.ANOMALIES)


def build_controls(B, R):
    ws = B.sheet("Controles", "Contrôles d'intégrité et écarts vs valeurs de référence", "Les contrôles d'intégrité doivent tous être OK. Les écarts vs références sont informatifs : ils signalent que les hypothèses ont été modifiées par rapport à la livraison.", GREEN, [6, 62, 18, 18, 12, 40])
    F = B.F; sm = POS["scn_summary"]; chk = sm[1]["chk"] + 1
    for j, t in enumerate(["#", "Contrôle d'intégrité", "Valeur", "Attendu", "Statut", "Commentaire"]): ws.write(3, j, t, F("h"))
    items = [("Total des lots − PMB (MAD)", "=CtrlBudget", "=0", "ABS(C{e}-D{e})<0.5", "Budget réparti = BAC"), ("Somme des parts CBS", "=CtrlParts", "=1", "ABS(C{e}-D{e})<0.000001", "100 %"), ("Somme des poids de décaissement", "=CtrlPoids", "=1", "ABS(C{e}-D{e})<0.000001", "100 %"),
             ("Matrice RACI : un seul A par ligne", "=CtrlRACI", '="OK"', "C{e}=D{e}", "Responsabilité unique"), ("Matrice PMBOK : 49 processus", "=CtrlPMBOK", '="OK"', "C{e}=D{e}", "10 domaines × 5 groupes"), ("Poids du scoring des offres = 100 %", "=LEFT(CtrlPoidsAO,2)", '="OK"', "C{e}=D{e}", ""),
             ("VAN forme fermée − tableau (scénario actif, MAD)", "=ChkVAN", "=0", "ABS(C{e}-D{e})<1", "Deux calculs indépendants de la VAN"), ("VAN forme fermée − tableau (Pessimiste)", f"=Scenarios!C{chk}", "=0", "ABS(C{e}-D{e})<1", ""), ("VAN forme fermée − tableau (Central)", f"=Scenarios!D{chk}", "=0", "ABS(C{e}-D{e})<1", ""),
             ("VAN forme fermée − tableau (Optimiste)", f"=Scenarios!E{chk}", "=0", "ABS(C{e}-D{e})<1", ""), ("Plan de financement : écart de bouclage (MAD)", "=ChkFin", "=0", "ABS(C{e}-D{e})<1", "Équilibre du plan de financement"), ("Monte Carlo : écart max VAN Excel − Python (MAD)", "=MC_chk", "=0", "ABS(C{e}-D{e})<1", "Les 10 000 VAN recalculées en formule = Python"),
             ("EV ≤ BAC", "=EV_EV", "=EV_BAC", "C{e}<=D{e}", "Valeur acquise bornée"), ("Scénario sélectionné valide", '=IF(OR(Scenario="Pessimiste",Scenario="Central",Scenario="Optimiste"),1,0)', "=1", "C{e}=D{e}", "Liste déroulante de l'Accueil"),
             ("Mois d'état entre 0 et 18", "=MoisEtat", "=18", "AND(C{e}>=0,C{e}<=D{e})", ""), ("Durée baseline CPM = durée contractuelle", "=T_Base", "=DureeSem", "ABS(C{e}-D{e})<0.001", "78 semaines")]
    r0 = 4
    for i, (l, fo, att, ok, com) in enumerate(items):
        rr = r0 + i; e = rr + 1; ws.write(rr, 0, i + 1, F("calc", "0")); ws.write(rr, 1, l, F("txt")); ws.write_formula(rr, 2, fo, F("link", "#,##0.00")); ws.write_formula(rr, 3, att, F("calc", "#,##0.00"))
        ws.write_formula(rr, 4, f'=IF({ok.format(e=e)},"OK","ERREUR")', F("calc", bold=True, align="center")); ws.write(rr, 5, com, F("txt"))
    r1, r2 = r0 + 1, r0 + len(items)
    ws.conditional_format(r0, 4, r2 - 1, 4, {"type": "cell", "criteria": "==", "value": '"ERREUR"', "format": B.f(bg_color="#FECACA", font_color="#991B1B", bold=True)}); ws.conditional_format(r0, 4, r2 - 1, 4, {"type": "cell", "criteria": "==", "value": '"OK"', "format": B.f(bg_color="#D1FAE5", font_color="#065F46", bold=True)})
    ws.write(r2 + 1, 1, "Synthèse des contrôles d'intégrité", F("lbl")); ws.write_formula(r2 + 1, 2, f'=COUNTIF(E{r1}:E{r2},"ERREUR")', F("calc", "0", bold=True)); ws.write(r2 + 1, 3, "erreur(s)", F("txt"))
    ws.write_formula(r2 + 2, 1, f'=IF(C{r2+2}=0,"✔ Tous les contrôles d\'intégrité sont OK","⚠ ANOMALIE : "&C{r2+2}&" contrôle(s) en erreur – voir la feuille Controles")', F("calc", bold=True)); B.name("CheckGlobal", A("Controles", r2 + 2, 1))
    # références
    q0 = r2 + 6; ws.write(q0 - 1, 1, "Écarts vs valeurs de référence livrées (informatif)", F("sec"))
    for j, t in enumerate(["#", "Indicateur", "Valeur actuelle", "Référence livrée", "Statut", "Tolérance"]): ws.write(q0, j, t, F("h"))
    ind = R["ind"]["Central"]; mc = R["mc"]; ev = R["evm"]
    refs = [("Durée baseline CPM (sem.)", "=T_Base", R["T"], 0.001, "0.0"), ("Durée PERT μ (sem.)", "=PERT_mu", R["pert"]["mu"], 0.001, "0.00"), ("CPI", "=EV_CPI", ev["CPI"], 0.001, "0.000"), ("SPI", "=EV_SPI", ev["SPI"], 0.001, "0.000"), ("EAC ascendant (MAD)", "=EAC_bu", ev["EAC_bottom_up"], 0.001, "#,##0"),
            ("WACC de base", "=WACC0", ind["wacc_base"], 0.001, "0.00%"), ("VAN – scénario central (MAD)", f"=Scenarios!D{sm[1]['npv']+1}", ind["npv"], 0.001, "#,##0"), ("TRI – scénario central", f"=Scenarios!D{sm[1]['irr']+1}", ind["irr"], 0.001, "0.00%"),
            ("DSCR minimal (scénario actif)", "=DSCRmin", ind["dscr_min"], 0.001, "0.000"), ("VAN moyenne Monte Carlo (MAD)", "=MC_mean", None, 0.01, "#,##0"), ("P(VAN < 0) Monte Carlo", "=MC_pneg", mc["p_npv_neg"], 0.01, "0.0%")]
    for i, (l, fo, ref, tol, nf) in enumerate(refs):
        rr = q0 + 1 + i; e = rr + 1; ws.write(rr, 0, i + 1, F("calc", "0")); ws.write(rr, 1, l, F("txt")); ws.write_formula(rr, 2, fo, F("link", nf))
        if ref is None: ws.write(rr, 3, float(R["mc_df"].npv.mean()), F("calc", nf))
        else: ws.write(rr, 3, float(ref), F("calc", nf))
        ws.write_formula(rr, 4, f'=IF(ABS(C{e}-D{e})<=F{e}*MAX(ABS(D{e}),0.000001),"= référence","≠ référence")', F("calc", align="center", bold=True)); ws.write(rr, 5, tol, F("inp", "0.0%"))
    ws.conditional_format(q0 + 1, 4, q0 + len(refs), 4, {"type": "cell", "criteria": "==", "value": '"≠ référence"', "format": B.f(bg_color="#FEF3C7", font_color="#92400E", bold=True)})
    ws.write(q0 + len(refs) + 2, 1, "Si vous modifiez les hypothèses, des écarts vs référence sont normaux. Seules les erreurs d'intégrité ci-dessus signalent un défaut de modèle.", F("note"))


def build_dictionary(B, R):
    ws = B.sheet("Dictionnaire", "Dictionnaire de données, noms définis et documentation des formules", "Index des feuilles, champs principaux, plages nommées avec valeur en direct, et formules clés.", "#64748B", [34, 58, 38, 40, 18])
    F = B.F; r = 3
    ws.write(r, 0, "1. Index des feuilles", F("sec")); r += 1
    for j, t in enumerate(["Feuille", "Rôle", "Saisies", "Sorties clés"]): ws.write(r, j, t, F("h"))
    for i, (s, role, inp, out) in enumerate(SHEET_INFO):
        rr = r + 1 + i; first = s.split(" / ")[0]
        (ws.write_url(rr, 0, f"internal:'{first}'!A1", B.f(font_color=BLUE, underline=1, border=1, border_color=MGREY), s) if first in B.sheets else ws.write(rr, 0, s, F("txt"))); ws.write(rr, 1, role, F("txt")); ws.write(rr, 2, inp, F("txt")); ws.write(rr, 3, out, F("txt")); ws.set_row(rr, 30)
    r += len(SHEET_INFO) + 3; ws.write(r - 1, 0, "2. Champs principaux", F("sec"))
    for j, t in enumerate(["Feuille", "Champ", "Définition", "Unité"]): ws.write(r, j, t, F("h"))
    for i, (s, ch, d, u) in enumerate(FIELDS): rr = r + 1 + i; ws.write(rr, 0, s, F("txt")); ws.write(rr, 1, ch, F("txt")); ws.write(rr, 2, d, F("txt")); ws.write(rr, 3, u, F("txt")); ws.set_row(rr, 30)
    r += len(FIELDS) + 3; ws.write(r - 1, 0, "3. Formules clés", F("sec"))
    for j, t in enumerate(["Thème", "Formule"]): ws.write(r, j, t, F("h"))
    for i, (t, f_) in enumerate(FORMULAS): rr = r + 1 + i; ws.write(rr, 0, t, F("lbl")); ws.merge_range(rr, 1, rr, 3, f_, F("txt")); ws.set_row(rr, 34)
    r += len(FORMULAS) + 3; ws.write(r - 1, 0, "4. Plages nommées (valeur en direct pour les scalaires)", F("sec"))
    for j, t in enumerate(["Nom", "Référence", "Description", "Valeur"]): ws.write(r, j, t, F("h"))
    names = sorted(B.names, key=lambda x: x[0].lower())
    for i, (nm, ref) in enumerate(names):
        rr = r + 1 + i; ws.write(rr, 0, nm, F("lbl")); ws.write(rr, 1, ref, F("txt")); ws.write(rr, 2, NAME_DESC.get(nm, ""), F("txt"))
        scalar = ":" not in ref
        (ws.write_formula(rr, 3, f"=IFERROR({nm},\"n/d\")", F("link", "General")) if scalar else ws.write(rr, 3, "plage", F("txt")))
    ws.freeze_panes(3, 1)


def finish_home(B):
    ws = B.home; F = B.F
    groups = [("Cadrage et intégration", ["Guide", "Charte", "Registres", "PMBOK_49"]), ("Périmètre, délais, ressources", ["Hypotheses", "WBS_CBS", "Echeancier", "Gantt", "Ressources"]),
              ("Coûts, financement, rentabilité", ["EVM", "EVM_Mensuel", "Flux_Tresorerie", "Financement", "Scenarios", "Sensibilite"]), ("Risques, achats, qualité, parties prenantes, communication", ["Risques", "Matrice_Risques", "Monte_Carlo", "Approvisionnements", "Qualite", "Parties_Prenantes", "Communication"]),
              ("Pilotage", ["Alertes", "KPI", "Dash_Executif", "Dash_Financier", "Dash_Projet", "Dash_Risques"]), ("Audit et contrôle", ["Audit_Initial", "Controles", "Dictionnaire"])]
    titles = dict(B.nav); r = 14
    for g, lst in groups:
        ws.write(r, 0, g, F("lbl")); r += 1
        for s in lst:
            if s in B.sheets: ws.write_url(r, 0, f"internal:'{s}'!A1", B.f(font_color=BLUE, underline=1), s); ws.merge_range(r, 1, r, 8, titles.get(s, ""), B.f(font_color="#475569")); r += 1
        r += 1
    ws.write(r, 0, "Données fictives à visée pédagogique – PMBOK® est une marque du Project Management Institute (PMI).", F("note"))
