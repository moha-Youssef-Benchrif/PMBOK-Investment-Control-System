"""Feuilles Excel C : accueil, guide, PMBOK, charte, risques, achats, qualité, parties prenantes, communication, registres."""
import numpy as np
from xl_core import *
from xl_a import POS, FIRST, N
from models.config import *
from models import dataset as ds, pmbok, analysis as an

DOM_SHEET = ["Charte / Registres", "Echeancier (périmètre : WBS_CBS)", "Echeancier / Gantt", "EVM / Flux_Tresorerie", "Qualite", "Ressources", "Communication", "Risques / Monte_Carlo", "Approvisionnements", "Parties_Prenantes"]


def build_home(B, R):
    ws = B.sheet("Accueil", "Investment Project Control System – PMBOK® Intelligence", "Pilotage intégré d'un projet d'investissement (entrepôt logistique de 15 000 m², Tanger). Données FICTIVES à visée pédagogique.", NAVY, [30, 18, 18, 18, 18, 18, 18, 18, 18], nav=False)
    B.home = ws; F = B.F
    ws.write(3, 0, "Scénario actif ▶", B.f(bold=True, font_size=12, font_color=BLUE)); ws.write(3, 1, "Central", B.f(bold=True, font_size=12, font_color="#0000FF", bg_color="#FFF9DB", border=2, border_color=BLUE, align="center", locked=False))
    ws.data_validation(3, 1, 3, 1, {"validate": "list", "source": ["Pessimiste", "Central", "Optimiste"], "input_title": "Scénario", "input_message": "Choisir Pessimiste, Central ou Optimiste : tous les tableaux se recalculent."})
    B.name("Scenario", "'Accueil'!$B$4")
    ws.write(3, 2, "← liste déroulante : pilote les feuilles Flux_Tresorerie, Financement, Rentabilité et les tableaux de bord", F("note"))
    cards = [("VAN (M MAD)", "=VAN_Sel/1000000", "0.0"), ("TRI", "=TRI_Sel", "0.0%"), ("WACC", "=WACC_Sel", "0.0%"), ("CPI", "=EV_CPI", "0.00"), ("SPI", "=EV_SPI", "0.00"),
             ("EAC retenu (M MAD)", "=EAC_bu/1000000", "0.0"), ("P(VAN < 0)", "=MC_pneg", "0%"), ("DSCR minimal", "=DSCRmin", "0.00"), ("Risques critiques", "=N_RisqCrit", "0"), ("Alertes critiques", "=N_AlertCrit", "0")]
    for i, (l, fo, nf) in enumerate(cards):
        r0 = 5 + (i // 5) * 3; c0 = i % 5
        ws.write_formula(r0, c0, fo, B.f(bold=True, font_size=20, font_color=NAVY, align="center", bg_color=LGREY, border=1, border_color=MGREY, num_format=nf)); ws.write(r0 + 1, c0, l, F("kpil")); ws.set_row(r0, 34)
    ws.write(11, 0, "État des contrôles :", F("lbl")); ws.write_formula(11, 1, "=CheckGlobal", B.f(bold=True, font_color=GREEN))
    ws.conditional_format(11, 1, 11, 1, {"type": "text", "criteria": "containing", "value": "ANOMALIE", "format": B.f(bold=True, font_color="white", bg_color=RED)})
    ws.write(13, 0, "Navigation", F("sec")); [ws.write(13, c, "", F("sec")) for c in range(1, 6)]
    return ws


def build_guide(B, R):
    ws = B.sheet("Guide", "Guide d'utilisation et conventions", "À lire avant de modifier le classeur.", "#64748B", [30, 110])
    F = B.F; rows = [
        ("Objet", "Classeur de pilotage d'un projet d'investissement selon les 10 domaines du PMBOK® 6e édition : périmètre, échéancier (PERT/CPM), coûts (EVM), financement et rentabilité (VAN, TRI, DSCR), risques (Monte Carlo), achats, qualité, parties prenantes, communication."),
        ("Cas d'étude", "Entrepôt logistique de 15 000 m² à Tanger, 18 mois de construction. Le budget (80 M MAD de lots + 10 % de contingence) rebase les trois budgets incohérents du dossier initial ; le cas d'origine (5 M MAD) est reproduit et audité dans la feuille Audit_Initial. TOUTES LES DONNÉES SONT FICTIVES (pédagogiques)."),
        ("Comment l'utiliser", "1) Choisir le scénario sur la feuille Accueil (liste déroulante). 2) Modifier uniquement les cellules bleues sur fond jaune (feuille Hypotheses, mais aussi k réels dans EVM, avancement, registres). 3) Lire les résultats dans les tableaux de bord Dash_*. 4) Vérifier la feuille Controles (tous les tests doivent être OK)."),
        ("Code couleur", "Bleu sur fond jaune = saisie ; noir = formule ; vert = lien vers une autre feuille ; rouge = alerte ; bandeau bleu marine = en-tête."),
        ("Flux de calcul", "Hypotheses → WBS_CBS → Echeancier (CPM) → Gantt / Ressources → EVM_Mensuel (courbe en S, poids de décaissement) → Flux_Tresorerie → Financement → Scenarios / Sensibilite / Monte_Carlo → KPI / Alertes / Dash_*."),
        ("Formules clés", "CPM : passes avant/arrière par références directes (aucune circularité). VAN en forme fermée : SUMPRODUCT sur 18 décaissements mensuels et 10 flux d'exploitation (identique aux tableaux détaillés, contrôlée dans Controles). TRI : XIRR sur dates réelles. Le modèle exclut les frais financiers des flux (déjà dans le WACC) : pas de double comptage."),
        ("Monte Carlo", "Les 10 000 tirages corrélés (copule gaussienne, graine 20260105) sont générés par le modèle Python (models/montecarlo.py) puis figés dans la feuille Monte_Carlo ; la VAN de chaque ligne est recalculée par une formule Excel. Modifier les hypothèses financières met à jour les VAN et toutes les statistiques ; les distributions d'entrée, elles, ne se régénèrent que via Python."),
        ("Limites connues", "Pas de macro VBA, ni Power Query / Power Pivot / Python dans Excel (non générés par l'outil de construction) ; Solveur et Valeur cible à lancer manuellement pour les seuils non affines (WACC, retard). Le nivellement de ressources (CP-SAT) et le crashing (programmation linéaire) sont calculés en Python (voir rapport) ; le classeur affiche les charges et les surcharges mais ne re-nivelle pas automatiquement."),
        ("Hypothèses à valider", "Taux d'IS de 20 % (à confirmer avec la loi de finances en vigueur), tarifs de location et coûts d'exploitation (fictifs), éditions 7 et 8 du PMBOK® (présentées à titre de comparaison – vérifier sur les guides publiés)."),
        ("Protection", "Les feuilles de restitution (Accueil, Alertes, KPI, tableaux de bord, Controles, Dictionnaire, Audit_Initial, Guide, PMBOK_49, Matrice_Risques) sont protégées SANS mot de passe pour éviter les écrasements de formules : Révision > Ôter la protection de la feuille. Seules les cellules de saisie (jaunes) restent modifiables. Les feuilles de calcul ne sont pas protégées."),
        ("Compatibilité", "Excel 2019 / Microsoft 365 (fonctions MAXIFS, XIRR, TEXTJOIN, XLOOKUP). Le recalcul automatique doit être activé."),
    ]
    for i, (a, b) in enumerate(rows):
        ws.write(3 + i, 0, a, F("lbl")); ws.write(3 + i, 1, b, F("txt")); ws.set_row(3 + i, 62)


def build_pmbok(B, R):
    ws = B.sheet("PMBOK_49", "Matrice des 49 processus PMBOK® 6e édition (10 domaines × 5 groupes)", "Distinction groupes de processus (comment on pilote) ≠ phases du cycle de vie (ce que l'on construit).", "#0EA5E9", [8, 22, 22, 54, 34])
    F = B.F; h = 3
    for j, t in enumerate(["Réf.", "Domaine", "Groupe de processus", "Processus", "Où il est traité dans ce classeur"]): ws.write(h, j, t, F("h"))
    where = {0: "Accueil, Charte, Registres", 1: "WBS_CBS, Registres (traçabilité)", 2: "Echeancier, Gantt", 3: "WBS_CBS, EVM, Flux_Tresorerie", 4: "Qualite", 5: "Ressources", 6: "Communication", 7: "Risques, Matrice_Risques, Monte_Carlo", 8: "Approvisionnements", 9: "Parties_Prenantes"}
    for i, (ref, name, d, g) in enumerate(pmbok.PROCESSES):
        rr = h + 1 + i
        ws.write(rr, 0, ref, F("txt")); ws.write(rr, 1, pmbok.DOMAINS[d][0], F("txt")); ws.write(rr, 2, pmbok.GROUPS[g], F("txt")); ws.write(rr, 3, name, F("txt")); ws.write(rr, 4, where[d], F("txt"))
    e1, e2 = h + 2, h + 1 + len(pmbok.PROCESSES)
    c0 = 7; ws.write(h - 1, c0, "Synthèse : nombre de processus par domaine et par groupe (COUNTIFS)", F("sec"))
    ws.write(h, c0, "Domaine", F("h"))
    for g, gn in enumerate(pmbok.GROUPS): ws.write(h, c0 + 1 + g, gn, F("h"))
    ws.write(h, c0 + 6, "Total", F("h")); ws.set_column(c0, c0, 20); ws.set_column(c0 + 1, c0 + 6, 14)
    for d, (dn, de) in enumerate(pmbok.DOMAINS):
        rr = h + 1 + d; ws.write(rr, c0, dn, F("txt"))
        for g, gn in enumerate(pmbok.GROUPS): ws.write_formula(rr, c0 + 1 + g, f'=COUNTIFS($B${e1}:$B${e2},${cn(c0)}{rr+1},$C${e1}:$C${e2},{cn(c0+1+g)}${h+1})', F("calc", "0;;"))
        ws.write_formula(rr, c0 + 6, f"=SUM({cn(c0+1)}{rr+1}:{cn(c0+5)}{rr+1})", F("calc", "0", bold=True))
    rr = h + 11; ws.write(rr, c0, "Total", F("lbl"))
    for g in range(6): ws.write_formula(rr, c0 + 1 + g, f"=SUM({cn(c0+1+g)}{h+2}:{cn(c0+1+g)}{h+11})", F("calc", "0", bold=True))
    ws.write(rr + 1, c0, "Contrôle = 49", F("txt")); ws.write_formula(rr + 1, c0 + 6, f'=IF({cn(c0+6)}{rr+1}=49,"OK","ERREUR")', F("calc")); B.name("CtrlPMBOK", A("PMBOK_49", rr + 1, c0 + 6))
    ws.conditional_format(h + 1, c0 + 1, h + 10, c0 + 5, {"type": "cell", "criteria": ">", "value": 0, "format": B.f(bg_color="#DBEAFE", bold=True)})
    ws.freeze_panes(h + 1, 0); ws.autofilter(h, 0, h + len(pmbok.PROCESSES), 4)


def build_charte(B, R):
    ws = B.sheet("Charte", "Charte du projet et Business Case", "Document d'autorisation (processus 4.1) : objectifs, périmètre, jalons, contraintes et critères de succès, liés aux calculs du classeur.", BLUE, [34, 70, 18])
    F = B.F; r = 3
    def row(a, b, fo=None, nf=None):
        nonlocal r
        ws.write(r, 0, a, F("lbl"))
        if fo: ws.write_formula(r, 1, fo, F("calc", nf, align="left"))
        else: ws.write(r, 1, b, F("txt"))
        r += 1
    row("Projet", PROJECT["name"]); row("Sponsor", "Direction générale / CODIR"); row("Chef de projet", PROJECT["author"] + " (rôle pédagogique)"); row("Encadrant", PROJECT["tutor"])
    ws.set_row(r, 32); row("Objectif stratégique", "Augmenter de 40 % la capacité de stockage et créer une plateforme logistique automatisée à Tanger (services 3PL)."); ws.set_row(r, 46); row("Périmètre", "Terrassement, structure métallique, enveloppe, second œuvre, fluides, racking, convoyeurs, WMS, tests et réception. Hors périmètre : extension des quais (phase 2).")
    row("Surface utile", "", "=Surface", "#,##0 \"m²\""); row("Durée de construction", "", '=DureeMois&" mois ("&DureeSem&" semaines) – début le "&DAY(DateDebut)&"/"&MONTH(DateDebut)&"/"&YEAR(DateDebut)', None)
    row("Budget (BAC)", "", "=PMB", "#,##0 \"MAD\""); row("Contingence", "", "=Contingence", "#,##0 \"MAD\""); row("Baseline des coûts", "", "=BaseCout", "#,##0 \"MAD\""); row("Réserve de management", "", "=ReserveMgmt", "#,##0 \"MAD\"")
    row("VAN du projet (scénario actif)", "", "=VAN_Sel", "#,##0 \"MAD\""); row("TRI / WACC", "", '=ROUND(TRI_Sel*100,2)&" % / "&ROUND(WACC_Sel*100,2)&" %"'); row("Délai de récupération", "", '=ROUND(Payback_Sel,1)&" ans après la mise en service"')
    r += 1; ws.write(r, 0, "Jalons (calculés par l'échéancier)", F("sec")); ws.write(r, 1, "", F("sec")); ws.write(r, 2, "", F("sec")); r += 1
    ws.write(r, 0, "Jalon", F("h")); ws.write(r, 1, "Date prévisionnelle (baseline)", F("h")); ws.write(r, 2, "Semaine", F("h")); r += 1
    sr = POS["sch_row"]
    for lab, id_ in [("Permis de construire obtenu (A05)", "A05"), ("Fondations terminées (B04)", "B04"), ("Charpente montée (C04)", "C04"), ("Hors d'eau / hors d'air (C05)", "C05"), ("Essais FAT/SAT terminés (F02)", "F02"), ("Réception et clôture (F05)", "F05")]:
        e = sr[id_] + 1; ws.write(r, 0, lab, F("txt")); ws.write_formula(r, 1, f"=DateDebut+7*Echeancier!N{e}", F("calc", "dd/mm/yyyy", align="left")); ws.write_formula(r, 2, f"=Echeancier!N{e}", F("calc", "0")); r += 1
    r += 1; ws.write(r, 0, "Critères de succès", F("sec")); ws.write(r, 1, "", F("sec")); ws.write(r, 2, "", F("sec")); r += 1
    for a, b in [("Coût", "EAC ≤ baseline des coûts (BAC + contingence) ; CPI ≥ 0,95"), ("Délai", "Mise en service ≤ 18 mois + 1 mois de tolérance ; SPI ≥ 0,95"), ("Rentabilité", "VAN > 0 au scénario central ; TRI > WACC ; DSCR ≥ 1,20"), ("Qualité", "Conformité au premier contrôle ≥ 95 % ; béton RC28 ≥ 30 MPa"), ("Sécurité", "Zéro accident grave ; plan HSE appliqué")]:
        ws.write(r, 0, a, F("lbl")); ws.write(r, 1, b, F("txt")); r += 1
    ws.write(r + 1, 0, "Contraintes et hypothèses", F("lbl")); ws.merge_range(r + 1, 1, r + 1, 2, "Cadre réglementaire marocain (Rokhas, loi 12-03, loi 65-99, RPS 2000) ; financement 55 % dette / 45 % fonds propres ; IS 20 % (à valider) ; prix de l'acier révisable.", F("txt")); ws.set_row(r + 1, 44)


def build_risks(B, R):
    ws = B.sheet("Risques", "Registre des risques : scores, EMV et niveaux", "Score = probabilité (1–5) × impact (1–5) ; niveaux : Faible ≤ 5, Modéré 6–11, Majeur 12–14, Critique ≥ 15. EMV = probabilité × coût moyen.", RED,
                 [6, 44, 17, 8, 7, 7, 11, 11, 11, 7, 7, 7, 13, 11, 11, 7, 7, 7, 7, 7, 7, 12, 12, 10, 10, 6, 40, 16])
    F = B.F; rk = R["risks"]; h = 3
    heads = ["Id", "Risque", "Catégorie", "Activité", "P inh.", "P rés.", "Coût min", "Coût probable", "Coût max", "Retard min", "Retard prob.", "Retard max", "Coût moyen expert (risques continus)", "Mode MC", "Coût moyen (MAD)", "Retard moyen",
             "P (1-5)", "P rés. (1-5)", "I coût", "I retard", "Impact I", "EMV inhérente", "EMV résiduelle", "Score", "Score rés.", "Rang EMV", "Réponse prévue", "Niveau"]
    for j, t in enumerate(heads): ws.write(h, j, t, F("h"))
    ws.set_row(h, 42)
    cexp = {"R03": 2.5e6, "R06": 3.0e6, "R10": 1.2e6, "R11": 0.8e6, "R21": 4.0e6, "R22": 3.0e6, "R23": 1.0e6}
    e1, e2 = h + 2, h + 1 + len(rk)
    for i, r_ in enumerate(rk.itertuples()):
        rr = h + 1 + i; e = rr + 1
        ws.write(rr, 0, r_.id, F("txt")); ws.write(rr, 1, r_.name, F("txt")); ws.write(rr, 2, r_.category, F("txt")); ws.write(rr, 3, r_.activity, F("txt"))
        ws.write(rr, 4, r_.p_inh, F("inp", "0%")); ws.write(rr, 5, r_.p_res, F("inp", "0%"))
        for j, v in enumerate([r_.c_min, r_.c_mode, r_.c_max]): ws.write(rr, 6 + j, v, F("inp", "#,##0"))
        for j, v in enumerate([r_.d_min, r_.d_mode, r_.d_max]): ws.write(rr, 9 + j, v, F("inp", "0"))
        ws.write(rr, 12, cexp.get(r_.id, 0), F("inp", "#,##0")); ws.write(rr, 13, r_.mc_mode, F("inp"))
        ws.write_formula(rr, 14, f'=IF(N{e}="event",AVERAGE(G{e}:I{e}),M{e})', F("calc", "#,##0")); ws.write_formula(rr, 15, f"=AVERAGE(J{e}:L{e})", F("calc", "0.0"))
        sc = lambda c: f"=1+({c}{e}>=0.1)+({c}{e}>=0.2)+({c}{e}>=0.35)+({c}{e}>=0.55)"
        ws.write_formula(rr, 16, sc("E"), F("calc", "0")); ws.write_formula(rr, 17, sc("F"), F("calc", "0"))
        ws.write_formula(rr, 18, f"=1+(O{e}>=300000)+(O{e}>=1000000)+(O{e}>=2000000)+(O{e}>=4000000)", F("calc", "0")); ws.write_formula(rr, 19, f"=1+(P{e}>=2)+(P{e}>=4)+(P{e}>=8)+(P{e}>=14)", F("calc", "0"))
        ws.write_formula(rr, 20, f"=MAX(S{e},T{e})", F("calc", "0", bold=True)); ws.write_formula(rr, 21, f"=E{e}*O{e}", F("calc", "#,##0")); ws.write_formula(rr, 22, f"=F{e}*O{e}", F("calc", "#,##0"))
        ws.write_formula(rr, 23, f"=Q{e}*U{e}", F("calc", "0", bold=True)); ws.write_formula(rr, 24, f"=R{e}*U{e}", F("calc", "0"))
        ws.write_formula(rr, 25, f"=RANK(V{e},$V${e1}:$V${e2},0)+COUNTIF($V${e1}:V{e},V{e})-1", F("calc", "0")); ws.write(rr, 26, r_.response, F("txt"))
        ws.write_formula(rr, 27, f'=IF(X{e}>=15,"Critique",IF(X{e}>=12,"Majeur",IF(X{e}>=6,"Modéré","Faible")))', F("calc"))
    t = h + 1 + len(rk); ws.write(t, 1, "TOTAL / DÉNOMBREMENT", F("lbl"))
    ws.write_formula(t, 21, f"=SUM(V{e1}:V{e2})", F("calc", "#,##0", bold=True)); ws.write_formula(t, 22, f"=SUM(W{e1}:W{e2})", F("calc", "#,##0", bold=True)); B.name("EMV_Inh", A("Risques", t, 21)); B.name("EMV_Res", A("Risques", t, 22))
    ws.write(t + 1, 1, "Risques critiques (score ≥ seuil)", F("txt")); ws.write_formula(t + 1, 23, f'=COUNTIF(X{e1}:X{e2},">="&Seuil_Risque)', F("calc", "0", bold=True)); B.name("N_RisqCrit", A("Risques", t + 1, 23))
    ws.write_formula(t + 1, 24, f'=COUNTIF(Y{e1}:Y{e2},">="&Seuil_Risque)', F("calc", "0", bold=True)); B.name("N_RisqCritRes", A("Risques", t + 1, 24))
    ws.write(t + 2, 1, "Réduction d'EMV par les réponses", F("txt")); ws.write_formula(t + 2, 22, "=1-EMV_Res/EMV_Inh", F("calc", "0.0%", bold=True))
    ws.write(t + 3, 1, "Contingence disponible / EMV résiduelle (couverture)", F("txt")); ws.write_formula(t + 3, 22, "=Contingence/EMV_Res", F("calc", "0.0\"×\"", bold=True))
    ws.conditional_format(h + 1, 27, t - 1, 27, {"type": "cell", "criteria": "==", "value": '"Critique"', "format": B.f(bg_color=RED, font_color="white", bold=True)})
    ws.conditional_format(h + 1, 27, t - 1, 27, {"type": "cell", "criteria": "==", "value": '"Majeur"', "format": B.f(bg_color="#FDBA74")})
    ws.conditional_format(h + 1, 23, t - 1, 24, {"type": "data_bar", "bar_color": "#F87171", "min_type": "num", "min_value": 0, "max_type": "num", "max_value": 25})
    ws.freeze_panes(h + 1, 2); ws.autofilter(h, 0, t - 1, 27)
    POS["risk"] = (e1, e2, h + 1, t - 1)
    # EMV par catégorie
    c0 = 30
    ws.write(h - 1, c0, "EMV par catégorie", F("sec")); ws.write(h, c0, "Catégorie", F("h")); ws.write(h, c0 + 1, "EMV inh.", F("h")); ws.write(h, c0 + 2, "EMV rés.", F("h")); ws.set_column(c0, c0, 22); ws.set_column(c0 + 1, c0 + 2, 13)
    cats = sorted(rk.category.unique())
    for i, c_ in enumerate(cats):
        ws.write(h + 1 + i, c0, c_, F("txt")); ws.write_formula(h + 1 + i, c0 + 1, f"=SUMIF($C${e1}:$C${e2},{cn(c0)}{h+2+i},$V${e1}:$V${e2})", F("calc", "#,##0")); ws.write_formula(h + 1 + i, c0 + 2, f"=SUMIF($C${e1}:$C${e2},{cn(c0)}{h+2+i},$W${e1}:$W${e2})", F("calc", "#,##0"))
    POS["risk_cat"] = (h + 1, h + len(cats), c0)


def build_risk_matrix(B, R):
    ws = B.sheet("Matrice_Risques", "Matrice des risques 5 × 5 (inhérente et résiduelle)", "Chaque case compte les risques du registre et liste leurs identifiants (formules matricielles).", RED, [14] + [20] * 5 + [4, 14] + [20] * 5)
    F = B.F; e1, e2 = POS["risk"][:2]
    for blk, (pc, sc_, title, c0) in enumerate([("Q", "U", "Risque inhérent", 0), ("R", "U", "Risque résiduel", 7)]):
        ws.write(2, c0, title, F("sec"))
        for I in range(1, 6): ws.write(4, c0 + I, f"Impact {I}", F("h"))
        for P in range(5, 0, -1):
            rr = 5 + (5 - P); ws.write(rr, c0, f"Probabilité {P}", F("h")); ws.set_row(rr, 48)
            for I in range(1, 6):
                s = P * I; col = "#FECACA" if s >= 15 else "#FED7AA" if s >= 12 else "#FEF3C7" if s >= 6 else "#D1FAE5"
                fm = B.f(bg_color=col, border=1, border_color="white", text_wrap=True, align="center", valign="vcenter", font_size=9)
                ws.write_array_formula(rr, c0 + I, rr, c0 + I, f'{{=TEXTJOIN(", ",TRUE,IF((Risques!${pc}${e1}:${pc}${e2}={P})*(Risques!$U${e1}:$U${e2}={I}),Risques!$A${e1}:$A${e2},""))}}', fm)
    ws.write(12, 0, "Dénombrement", F("sec"))
    for blk, (pc, c0) in enumerate([("Q", 0), ("R", 7)]):
        ws.write(13, c0, "Nombre de risques" + (" (inh.)" if blk == 0 else " (rés.)"), F("txt")); ws.write_formula(13, c0 + 1, f"=COUNTA(Risques!$A${e1}:$A${e2})", F("calc", "0"))
    ws.write(14, 0, "Zone critique (score ≥ 15) inhérent", F("txt")); ws.write_formula(14, 1, "=N_RisqCrit", F("calc", "0")); ws.write(14, 7, "Zone critique résiduelle", F("txt")); ws.write_formula(14, 8, "=N_RisqCritRes", F("calc", "0"))


def build_procurement(B, R):
    ws = B.sheet("Approvisionnements", "Appel d'offres charpente métallique : scoring multicritère et TCO", "8 offres FICTIVES. Notes normalisées sur 100 ; score = Σ poids × note ; somme des poids contrôlée à 100 %.", "#0EA5E9", [42, 13, 9, 9, 9, 9, 9, 13, 13, 13, 14, 9, 9, 9, 9, 9, 9, 9, 9, 8])
    F = B.F; s = ds.suppliers(); h = 6
    ws.write(2, 0, "Poids des critères", F("lbl"))
    for j, (c, w) in enumerate(zip(ds.SUPPLIER_CRITERIA, ds.SUPPLIER_WEIGHTS)): ws.write(3, 11 + j, c, F("h")); ws.write(4, 11 + j, w, F("inp", "0%"))
    ws.write(4, 10, "Poids", F("lbl")); ws.write(4, 18, "", F("txt")); ws.write_formula(4, 18, "=SUM(L5:R5)", F("calc", "0%", bold=True)); ws.write(3, 18, "Somme", F("h"))
    ws.write(5, 10, "Contrôle", F("lbl")); ws.write_formula(5, 11, '=IF(ABS(S5-1)<0.000001,"OK : poids = 100 %","ERREUR : poids ≠ 100 %")', F("calc")); B.name("CtrlPoidsAO", A("Approvisionnements", 5, 11))
    for j, t in enumerate(["Fournisseur (fictif)", "Prix (MAD)", "Délai (sem.)", "Qualité /10", "Fiabilité /10", "Risque /10 (10 = faible)", "Capacité /10", "Maintenance + garantie 10 ans", "Pénalités attendues", "Logistique", "TCO (MAD)"]): ws.write(h, j, t, F("h"))
    for j, c in enumerate(ds.SUPPLIER_CRITERIA): ws.write(h, 11 + j, "Note " + c, F("h"))
    ws.write(h, 18, "SCORE", F("h2")); ws.write(h, 19, "Rang", F("h2")); ws.set_row(h, 44)
    n = len(s); e1, e2 = h + 2, h + 1 + n
    for i, r_ in enumerate(s.itertuples()):
        rr = h + 1 + i; e = rr + 1
        ws.write(rr, 0, r_.supplier, F("txt")); ws.write(rr, 1, r_.price, F("inp", "#,##0")); ws.write(rr, 2, r_.lead_weeks, F("inp", "0"))
        for j, v in enumerate([r_.quality, r_.reliability, r_.risk, r_.capacity]): ws.write(rr, 3 + j, v, F("inp", "0.0"))
        for j, v in enumerate([r_.maint, r_.penalty, r_.logistics]): ws.write(rr, 7 + j, v, F("inp", "#,##0"))
        ws.write_formula(rr, 10, f"=B{e}+H{e}+I{e}+J{e}", F("calc", "#,##0", bold=True))
        ws.write_formula(rr, 11, f"=100*MIN($B${e1}:$B${e2})/B{e}", F("calc", "0.0")); ws.write_formula(rr, 12, f"=D{e}*10", F("calc", "0.0")); ws.write_formula(rr, 13, f"=100*MIN($C${e1}:$C${e2})/C{e}", F("calc", "0.0"))
        ws.write_formula(rr, 14, f"=E{e}*10", F("calc", "0.0")); ws.write_formula(rr, 15, f"=F{e}*10", F("calc", "0.0")); ws.write_formula(rr, 16, f"=G{e}*10", F("calc", "0.0")); ws.write_formula(rr, 17, f"=100*MIN($K${e1}:$K${e2})/K{e}", F("calc", "0.0"))
        ws.write_formula(rr, 18, f"=SUMPRODUCT(L{e}:R{e},$L$5:$R$5)", F("calc", "0.0", bold=True)); ws.write_formula(rr, 19, f"=RANK(S{e},$S${e1}:$S${e2},0)", F("calc", "0", bold=True))
    ws.conditional_format(h + 1, 19, h + n, 19, {"type": "cell", "criteria": "==", "value": 1, "format": B.f(bg_color="#D1FAE5", bold=True)})
    ws.conditional_format(h + 1, 18, h + n, 18, {"type": "data_bar", "bar_color": "#60A5FA", "min_type": "num", "min_value": 60, "max_type": "num", "max_value": 100})
    t = h + n + 2
    ws.write(t, 0, "Offre recommandée", F("lbl")); ws.write_formula(t, 1, f"=INDEX(A{e1}:A{e2},MATCH(1,T{e1}:T{e2},0))", F("calc", bold=True)); B.name("AO_Gagnant", A("Approvisionnements", t, 1))
    ws.write(t + 1, 0, "Score du gagnant", F("lbl")); ws.write_formula(t + 1, 1, f"=MAX(S{e1}:S{e2})", F("calc", "0.0")); ws.write(t + 2, 0, "Offre la moins chère", F("lbl")); ws.write_formula(t + 2, 1, f"=INDEX(A{e1}:A{e2},MATCH(MIN(B{e1}:B{e2}),B{e1}:B{e2},0))", F("calc"))
    ws.write(t + 3, 0, "Rang de l'offre la moins chère", F("lbl")); ws.write_formula(t + 3, 1, f"=INDEX(T{e1}:T{e2},MATCH(MIN(B{e1}:B{e2}),B{e1}:B{e2},0))", F("calc", "0"))
    ws.write(t + 4, 0, "Surcoût du gagnant sur le prix mini (MAD)", F("lbl")); ws.write_formula(t + 4, 1, f"=INDEX(B{e1}:B{e2},MATCH(1,T{e1}:T{e2},0))-MIN(B{e1}:B{e2})", F("calc", "#,##0"))
    ws.write(t + 5, 0, "TCO du gagnant − TCO minimal (MAD)", F("lbl")); ws.write_formula(t + 5, 1, f"=INDEX(K{e1}:K{e2},MATCH(1,T{e1}:T{e2},0))-MIN(K{e1}:K{e2})", F("calc", "#,##0"))
    POS["ao"] = (e1, e2)
    ws.freeze_panes(h + 1, 1)


def build_quality(B, R):
    ws = B.sheet("Qualite", "Maîtrise de la qualité : Pareto, carte de contrôle I-MR, conformité, coût de la qualité", "Données FICTIVES. Cpk calculé avec σ = MR̄ / 1,128 ; limites I-MR = X̄ ± 2,66·MR̄.", "#10B981", [34, 10, 10, 10, 10, 3, 8, 12, 12, 12, 12, 12])
    F = B.F; h = 3
    ws.write(h - 1, 0, "1. Pareto des non-conformités", F("sec"))
    for j, t in enumerate(["Cause", "Nombre", "% ", "% cumulé"]): ws.write(h, j, t, F("h"))
    nc = ds.NCR_CAUSES; e1, e2 = h + 2, h + 1 + len(nc)
    for i, (c, n_) in enumerate(nc):
        rr = h + 1 + i; ws.write(rr, 0, c, F("txt")); ws.write(rr, 1, n_, F("inp", "0")); ws.write_formula(rr, 2, f"=B{rr+1}/SUM($B${e1}:$B${e2})", F("calc", "0.0%")); ws.write_formula(rr, 3, f"=SUM($C${e1}:C{rr+1})", F("calc", "0.0%"))
    POS["pareto"] = (h + 1, h + len(nc))
    p0 = h + len(nc) + 3; ws.write(p0 - 1, 0, "2. Coût de la qualité (MAD, à date d'état)", F("sec"))
    for i, (l, k) in enumerate([("Prévention", "prevention"), ("Évaluation", "appraisal"), ("Défaillances internes", "internal_failure"), ("Défaillances externes", "external_failure")]):
        ws.write(p0 + i, 0, l, F("txt")); ws.write(p0 + i, 1, ds.COQ[k], F("inp", "#,##0"))
    ws.write(p0 + 4, 0, "Coût total de la qualité", F("lbl")); ws.write_formula(p0 + 4, 1, f"=SUM(B{p0+1}:B{p0+4})", F("calc", "#,##0", bold=True)); B.name("COQ_Total", A("Qualite", p0 + 4, 1))
    ws.write(p0 + 5, 0, "% des dépenses réelles (AC)", F("txt")); ws.write_formula(p0 + 5, 1, "=COQ_Total/EV_AC", F("calc", "0.0%")); ws.write(p0 + 6, 0, "Coût de non-conformité / AC", F("txt")); ws.write_formula(p0 + 6, 1, f"=(B{p0+3}+B{p0+4})/EV_AC", F("calc", "0.0%")); B.name("COQ_NC_pct", A("Qualite", p0 + 6, 1))
    POS["coq"] = (p0, p0 + 3)
    q0 = p0 + 10; ws.write(q0 - 1, 0, "3. Conformité au premier contrôle", F("sec"))
    for j, t in enumerate(["Nature du contrôle", "Inspections", "Conformes", "Taux", "Défauts /100"]): ws.write(q0, j, t, F("h"))
    for i, (c, n_, k) in enumerate(an.INSPECTIONS):
        rr = q0 + 1 + i; e = rr + 1; ws.write(rr, 0, c, F("txt")); ws.write(rr, 1, n_, F("inp", "0")); ws.write(rr, 2, k, F("inp", "0")); ws.write_formula(rr, 3, f"=C{e}/B{e}", F("calc", "0.0%")); ws.write_formula(rr, 4, f"=100*(1-D{e})", F("calc", "0.0"))
    f1, f2 = q0 + 2, q0 + 1 + len(an.INSPECTIONS); tt = q0 + 2 + len(an.INSPECTIONS)
    ws.write(tt, 0, "TOTAL", F("lbl")); ws.write_formula(tt, 1, f"=SUM(B{f1}:B{f2})", F("calc", "0", bold=True)); ws.write_formula(tt, 2, f"=SUM(C{f1}:C{f2})", F("calc", "0", bold=True)); ws.write_formula(tt, 3, f"=C{tt+1}/B{tt+1}", F("calc", "0.0%", bold=True)); B.name("TauxConf", A("Qualite", tt, 3))
    ws.conditional_format(q0 + 1, 3, q0 + len(an.INSPECTIONS), 3, {"type": "3_color_scale", "min_color": "#F87171", "mid_color": "#FDE68A", "max_color": "#34D399"})
    POS["conf"] = (q0 + 1, q0 + len(an.INSPECTIONS))
    # I-MR à droite
    c0 = 6; ws.write(h - 1, c0, "4. Carte de contrôle individuelle I-MR – résistance du béton à 28 jours (MPa)", F("sec"))
    for j, t in enumerate(["Lot", "RC28", "MR", "X̄", "LCS", "LCI", "LSL"]): ws.write(h, c0 + j, t, F("h"))
    x = ds.concrete_samples(); n = len(x); a1, a2 = h + 2, h + 1 + n
    for i, v in enumerate(x):
        rr = h + 1 + i; e = rr + 1; ws.write(rr, c0, i + 1, F("calc", "0")); ws.write(rr, c0 + 1, float(v), F("inp", "0.0"))
        if i: ws.write_formula(rr, c0 + 2, f"=ABS({cn(c0+1)}{e}-{cn(c0+1)}{e-1})", F("calc", "0.00"))
        ws.write_formula(rr, c0 + 3, "=XBar", F("calc", "0.00")); ws.write_formula(rr, c0 + 4, "=LCS_X", F("calc", "0.00")); ws.write_formula(rr, c0 + 5, "=LCI_X", F("calc", "0.00")); ws.write_formula(rr, c0 + 6, "=LSL", F("calc", "0.0"))
    s0 = h + n + 3
    X = f"${cn(c0+1)}${a1}:${cn(c0+1)}${a2}"; M = f"${cn(c0+2)}${a1+1}:${cn(c0+2)}${a2}"
    for i, (l, fo, nf, nm) in enumerate([("Spécification inférieure (LSL, MPa)", None, "0.0", "LSL"), ("Moyenne X̄", f"=AVERAGE({X})", "0.00", "XBar"), ("Étendue mobile moyenne MR̄", f"=AVERAGE({M})", "0.000", "MRBar"),
                                         ("σ estimé = MR̄ / 1,128", "=MRBar/1.128", "0.000", "SigmaIMR"), ("LCS = X̄ + 2,66·MR̄", "=XBar+2.66*MRBar", "0.00", "LCS_X"), ("LCI = X̄ − 2,66·MR̄", "=XBar-2.66*MRBar", "0.00", "LCI_X"),
                                         ("Cpk = (X̄ − LSL) / 3σ", "=(XBar-LSL)/(3*SigmaIMR)", "0.00", "Cpk"), ("Lots hors limites de contrôle", f'=COUNTIF({X},">"&LCS_X)+COUNTIF({X},"<"&LCI_X)', "0", "N_OOC"), ("Lots sous la spécification", f'=COUNTIF({X},"<"&LSL)', "0", "N_SousLSL")]):
        ws.write(s0 + i, c0, l, F("txt")); ws.merge_range(s0 + i, c0, s0 + i, c0 + 3, l, F("txt"))
        if fo: ws.write_formula(s0 + i, c0 + 4, fo, F("calc", nf, bold=True))
        else: ws.write(s0 + i, c0 + 4, 30.0, F("inp", nf))
        B.name(nm, A("Qualite", s0 + i, c0 + 4))
    POS["imr"] = (a1 - 1, a2 - 1, c0)
    pa, pb = POS["pareto"]
    ch = B.wb.add_chart({"type": "column"}); ch.add_series({"name": "Nombre", "categories": f"='Qualite'!$A${pa+1}:$A${pb+1}", "values": f"='Qualite'!$B${pa+1}:$B${pb+1}", "fill": {"color": BLUE}})
    ln = B.wb.add_chart({"type": "line"}); ln.add_series({"name": "% cumulé", "categories": f"='Qualite'!$A${pa+1}:$A${pb+1}", "values": f"='Qualite'!$D${pa+1}:$D${pb+1}", "y2_axis": True, "line": {"color": RED, "width": 2.25}, "marker": {"type": "circle", "size": 5}})
    ch.combine(ln); ch.set_title({"name": "Pareto des non-conformités", "name_font": {"size": 11, "color": NAVY}}); ch.set_legend({"position": "bottom", "font": {"size": 8}}); ch.set_x_axis({"num_font": {"size": 7, "rotation": -35}}); ch.set_y_axis({"name": "Nombre"}); ln.set_y2_axis({"num_format": "0%", "min": 0, "max": 1}); ch.set_size({"width": 560, "height": 320})
    ws.insert_chart(pb + 28, 0, ch)
    i1, i2, ic = POS["imr"]
    ch2 = B.wb.add_chart({"type": "line"})
    for nm_, col_, colr, dash in [("RC28 (MPa)", ic + 1, BLUE, None), ("X̄", ic + 3, GREEN, "dash"), ("LCS", ic + 4, RED, "dash"), ("LCI", ic + 5, RED, "dash"), ("LSL (spécification)", ic + 6, ORANGE, "square_dot")]:
        ser = {"name": nm_, "categories": f"='Qualite'!${cn(ic)}${i1+2}:${cn(ic)}${i2+2}", "values": f"='Qualite'!${cn(col_)}${i1+2}:${cn(col_)}${i2+2}", "line": {"color": colr, "width": 1.75 if dash else 2.25}}
        if dash: ser["line"]["dash_type"] = dash
        else: ser["marker"] = {"type": "circle", "size": 4, "fill": {"color": BLUE}}
        ch2.add_series(ser)
    ch2.set_title({"name": "Carte de contrôle individuelle – résistance du béton à 28 jours", "name_font": {"size": 11, "color": NAVY}}); ch2.set_legend({"position": "bottom", "font": {"size": 8}}); ch2.set_y_axis({"name": "MPa", "min": 20, "max": 45}); ch2.set_x_axis({"name": "Lot"}); ch2.set_size({"width": 640, "height": 320})
    ws.insert_chart(s0 + 11, ic, ch2)
    ws.freeze_panes(3, 0)


def build_stakeholders(B, R):
    ws = B.sheet("Parties_Prenantes", "Parties prenantes : pouvoir / intérêt, engagement et priorités", "Quadrant : Gérer de près (pouvoir ≥ 4 et intérêt ≥ 4), Maintenir satisfait (pouvoir ≥ 4), Informer (intérêt ≥ 4), Surveiller. Priorité = pouvoir × intérêt × (1 + écart).", "#14B8A6", [6, 36, 8, 8, 10, 10, 8, 20, 10, 8, 46, 48])
    F = B.F; h = 3
    for j, t in enumerate(["Id", "Partie prenante", "Pouvoir", "Intérêt", "Engagement actuel", "Engagement souhaité", "Écart", "Quadrant", "Priorité", "Rang", "Attentes", "Stratégie d'engagement"]): ws.write(h, j, t, F("h"))
    ws.set_row(h, 36); n = len(ds.STAKEHOLDERS); e1, e2 = h + 2, h + 1 + n
    for i, (id_, nm, p, it, cur, des, att, strat) in enumerate(ds.STAKEHOLDERS):
        rr = h + 1 + i; e = rr + 1
        ws.write(rr, 0, id_, F("txt")); ws.write(rr, 1, nm, F("txt")); ws.write(rr, 2, p, F("inp", "0")); ws.write(rr, 3, it, F("inp", "0")); ws.write(rr, 4, cur, F("inp", "0")); ws.write(rr, 5, des, F("inp", "0"))
        ws.write_formula(rr, 6, f"=F{e}-E{e}", F("calc", "0")); ws.write_formula(rr, 7, f'=IF(AND(C{e}>=4,D{e}>=4),"Gérer de près",IF(C{e}>=4,"Maintenir satisfait",IF(D{e}>=4,"Informer","Surveiller")))', F("calc"))
        ws.write_formula(rr, 8, f"=C{e}*D{e}*(1+G{e})", F("calc", "0", bold=True)); ws.write_formula(rr, 9, f"=RANK(I{e},$I${e1}:$I${e2},0)", F("calc", "0")); ws.write(rr, 10, att, F("txt")); ws.write(rr, 11, strat, F("txt"))
    ws.conditional_format(h + 1, 6, h + n, 6, {"type": "cell", "criteria": ">=", "value": 2, "format": B.f(bg_color="#FECACA", bold=True)}); ws.conditional_format(h + 1, 6, h + n, 6, {"type": "cell", "criteria": "==", "value": 1, "format": B.f(bg_color="#FEF3C7")})
    t = h + n + 2; ws.write(t, 1, "Écart moyen d'engagement", F("lbl")); ws.write_formula(t, 6, f"=AVERAGE(G{e1}:G{e2})", F("calc", "0.00", bold=True)); B.name("EcartEngagement", A("Parties_Prenantes", t, 6))
    ws.write(t + 1, 1, "Parties prenantes à gérer de près", F("lbl")); ws.write_formula(t + 1, 6, f'=COUNTIF(H{e1}:H{e2},"Gérer de près")', F("calc", "0", bold=True)); ws.write(t + 2, 1, "Écarts ≥ 2 niveaux", F("lbl")); ws.write_formula(t + 2, 6, f'=COUNTIF(G{e1}:G{e2},">=2")', F("calc", "0", bold=True))
    POS["stake"] = (h + 1, h + n)
    ch = B.wb.add_chart({"type": "scatter"})
    ch.add_series({"name": "Parties prenantes", "categories": f"='Parties_Prenantes'!$D${e1}:$D${e2}", "values": f"='Parties_Prenantes'!$C${e1}:$C${e2}", "marker": {"type": "circle", "size": 9, "fill": {"color": BLUE}}, "data_labels": {"custom": [{"value": x[0]} for x in ds.STAKEHOLDERS], "position": "right"}})
    ch.set_title({"name": "Matrice pouvoir / intérêt"}); ch.set_x_axis({"name": "Intérêt", "min": 0, "max": 6, "major_gridlines": {"visible": True}}); ch.set_y_axis({"name": "Pouvoir", "min": 0, "max": 6}); ch.set_legend({"none": True}); ch.set_size({"width": 520, "height": 380})
    ws.insert_chart(t + 4, 1, ch)
    ws.freeze_panes(h + 1, 2)


def build_comm(B, R):
    ws = B.sheet("Communication", "Plan de communication et canaux", "Nombre de canaux = n(n−1)/2 : il croît quadratiquement avec le nombre d'acteurs.", "#6366F1", [44, 30, 18, 34, 22])
    F = B.F; h = 3
    for j, t in enumerate(["Information", "Destinataires", "Fréquence", "Canal", "Responsable"]): ws.write(h, j, t, F("h"))
    for i, row in enumerate(ds.COMM_PLAN):
        for j, v in enumerate(row): ws.write(h + 1 + i, j, v, F("txt"))
    t = h + len(ds.COMM_PLAN) + 3; ws.write(t - 1, 0, "Canaux de communication = n(n−1)/2", F("sec"))
    ws.write(t, 0, "Nombre d'acteurs n", F("h")); ws.write(t, 1, "Canaux", F("h"))
    for i, n_ in enumerate([5, 8, 12, 15, 20, 25, 30]): ws.write(t + 1 + i, 0, n_, F("inp", "0")); ws.write_formula(t + 1 + i, 1, f"=A{t+2+i}*(A{t+2+i}-1)/2", F("calc", "0", bold=True))
    ws.write(t + 9, 0, "Nombre de parties prenantes recensées", F("lbl")); ws.write_formula(t + 9, 1, f"=COUNTA(Parties_Prenantes!A{POS['stake'][0]+1}:A{POS['stake'][1]+1})", F("calc", "0")); ws.write(t + 10, 0, "Canaux correspondants", F("lbl")); ws.write_formula(t + 10, 1, f"=B{t+10}*(B{t+10}-1)/2", F("calc", "0", bold=True))
    POS["comm"] = (t + 1, t + 7)


def build_registers(B, R):
    ws = B.sheet("Registres", "Registres : exigences et traçabilité, demandes de changement, décisions, bénéfices", "L'avancement d'une exigence = moyenne de l'avancement physique des lots qui la réalisent.", "#64748B", [8, 56, 22, 14, 14, 12, 14, 20])
    F = B.F; h = 3; ws.write(h - 1, 0, "1. Exigences et traçabilité", F("sec"))
    for j, t in enumerate(["Id", "Exigence", "Source", "Lots liés", "Avancement", "Statut", "", "Critère de test"]): ws.write(h, j, t, F("h"))
    n = len(ds.REQUIREMENTS)
    for i, (id_, ex, src, lots, test) in enumerate(ds.REQUIREMENTS):
        rr = h + 1 + i; e = rr + 1; refs = ",".join(f"INDEX(EVM!$K${FIRST+1}:$K${FIRST+N},MATCH(\"{l}\",EVM!$A${FIRST+1}:$A${FIRST+N},0))" for l in lots.split(","))
        ws.write(rr, 0, id_, F("txt")); ws.write(rr, 1, ex, F("txt")); ws.write(rr, 2, src, F("txt")); ws.write(rr, 3, lots, F("txt")); ws.write_formula(rr, 4, f"=AVERAGE({refs})", F("calc", "0%"))
        ws.write_formula(rr, 5, f'=IF(E{e}>=1,"Réalisée",IF(E{e}>0,"En cours","À démarrer"))', F("calc")); ws.write(rr, 6, "", F("txt")); ws.write(rr, 7, test, F("txt"))
    ws.write(h + n + 1, 1, "Exigences avec au moins un lot lié", F("lbl")); ws.write_formula(h + n + 1, 4, f'=COUNTIF(D{h+2}:D{h+1+n},"?*")', F("calc", "0", bold=True)); B.name("N_ExigTracees", A("Registres", h + n + 1, 4))
    ws.write(h + n + 2, 1, "Nombre d'exigences", F("lbl")); ws.write_formula(h + n + 2, 4, f"=COUNTA(A{h+2}:A{h+1+n})", F("calc", "0", bold=True))
    c0 = h + n + 6; ws.write(c0 - 1, 0, "2. Demandes de changement", F("sec"))
    for j, t in enumerate(["Id", "Objet", "Décideur", "Semaine", "Impact coût (MAD)", "Impact délai (sem.)", "Statut", ""]): ws.write(c0, j, t, F("h"))
    m = len(ds.CHANGES)
    for i, (id_, wk, obj, cost, dl, st, dec) in enumerate(ds.CHANGES):
        rr = c0 + 1 + i; ws.write(rr, 0, id_, F("txt")); ws.write(rr, 1, obj, F("txt")); ws.write(rr, 2, dec, F("txt")); ws.write(rr, 3, wk, F("inp", "0")); ws.write(rr, 4, cost, F("inp", "#,##0")); ws.write(rr, 5, dl, F("inp", "0")); ws.write(rr, 6, st, F("inp")); ws.write(rr, 7, "", F("txt"))
    ws.data_validation(c0 + 1, 6, c0 + m, 6, {"validate": "list", "source": ["Approuvé", "Rejeté", "En analyse"]})
    a1, a2 = c0 + 2, c0 + 1 + m
    ws.write(c0 + m + 1, 1, "Impact coût des changements approuvés", F("lbl")); ws.write_formula(c0 + m + 1, 4, f'=SUMIF(G{a1}:G{a2},"Approuvé",E{a1}:E{a2})', F("calc", "#,##0", bold=True)); B.name("Chg_Cout", A("Registres", c0 + m + 1, 4))
    ws.write_formula(c0 + m + 1, 5, f'=SUMIF(G{a1}:G{a2},"Approuvé",F{a1}:F{a2})', F("calc", "0", bold=True))
    ws.write(c0 + m + 2, 1, "Part de la contingence absorbée par les changements", F("lbl")); ws.write_formula(c0 + m + 2, 4, "=Chg_Cout/Contingence", F("calc", "0.0%", bold=True)); B.name("Chg_PctCont", A("Registres", c0 + m + 2, 4))
    ws.write(c0 + m + 3, 1, "Impact en cours d'analyse", F("lbl")); ws.write_formula(c0 + m + 3, 4, f'=SUMIF(G{a1}:G{a2},"En analyse",E{a1}:E{a2})', F("calc", "#,##0"))
    d0 = c0 + m + 7; ws.write(d0 - 1, 0, "3. Journal des décisions", F("sec"))
    for j, t in enumerate(["Id", "Décision", "Décideur", "Semaine"]): ws.write(d0, j, t, F("h"))
    for i, (id_, wk, txt, who) in enumerate(ds.DECISIONS): ws.write(d0 + 1 + i, 0, id_, F("txt")); ws.write(d0 + 1 + i, 1, txt, F("txt")); ws.write(d0 + 1 + i, 2, who, F("txt")); ws.write(d0 + 1 + i, 3, wk, F("inp", "0"))
    b0 = d0 + len(ds.DECISIONS) + 4; ws.write(b0 - 1, 0, "4. Plan de gestion des bénéfices", F("sec"))
    for j, t in enumerate(["", "Indicateur", "Unité", "Cible", "Actuel", "Horizon"]): ws.write(b0, j, t, F("h"))
    live = {"VAN du projet (M DH)": "=VAN_Sel/1000000", "Taux de conformité au premier contrôle": "=TauxConf", "Délai de mise en service (mois)": "=DureeMois+Retard_Prev/SemParMois"}
    for i, (ind, tgt, unit, cur, hor) in enumerate(ds.BENEFITS):
        rr = b0 + 1 + i; ws.write(rr, 0, "", F("txt")); ws.write(rr, 1, ind, F("txt")); ws.write(rr, 2, unit, F("txt")); ws.write(rr, 3, tgt, F("inp", "0.0%" if unit == "%" else "0.00"))
        if ind in live: ws.write_formula(rr, 4, live[ind], F("link", "0.0%" if unit == "%" else "0.0"))
        elif cur is None: ws.write(rr, 4, "n/d", F("txt"))
        else: ws.write(rr, 4, cur, F("inp", "0.0%" if unit == "%" else "0.00"))
        ws.write(rr, 5, hor, F("txt"))
    ws.freeze_panes(3, 0)


def build_rest(B, R):
    import xl_d, xl_e
    build_guide(B, R); build_pmbok(B, R); build_charte(B, R); build_risks(B, R); build_risk_matrix(B, R); build_procurement(B, R); build_quality(B, R); build_stakeholders(B, R); build_comm(B, R); build_registers(B, R)
    xl_d.build_alerts(B, R); xl_d.build_kpi(B, R); xl_d.build_dash_exec(B, R); xl_d.build_dash_fin(B, R); xl_d.build_dash_proj(B, R); xl_d.build_dash_risk(B, R)
    xl_e.build_audit(B, R); xl_e.build_controls(B, R); xl_e.build_dictionary(B, R); xl_e.finish_home(B)


ORDER = ["Accueil", "Guide", "Hypotheses", "Charte", "PMBOK_49", "WBS_CBS", "Echeancier", "Gantt", "Ressources", "EVM", "EVM_Mensuel", "Flux_Tresorerie", "Financement", "Scenarios", "Sensibilite", "Monte_Carlo",
         "Risques", "Matrice_Risques", "Approvisionnements", "Qualite", "Parties_Prenantes", "Communication", "Registres", "Alertes", "KPI", "Dash_Executif", "Dash_Financier", "Dash_Projet", "Dash_Risques", "Audit_Initial", "Controles", "Dictionnaire"]
PROTECT = ["Accueil", "Guide", "PMBOK_49", "Matrice_Risques", "Alertes", "KPI", "Dash_Executif", "Dash_Financier", "Dash_Projet", "Dash_Risques", "Audit_Initial", "Controles", "Dictionnaire"]


def finalize(B):
    """Ordre logique des onglets, protection légère (sans mot de passe) des feuilles de restitution, feuille active."""
    objs = B.wb.worksheets_objs; byname = {w.name: w for w in objs}
    assert set(ORDER) == set(byname), (set(byname) ^ set(ORDER))
    new = [byname[n] for n in ORDER]
    for i, w in enumerate(new): w.index = i
    objs[:] = new
    for n in PROTECT:
        byname[n].protect("", {"select_locked_cells": True, "select_unlocked_cells": True, "format_columns": True, "format_rows": True, "autofilter": True, "sort": True})
    byname["Accueil"].activate(); byname["Accueil"].set_first_sheet()
