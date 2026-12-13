"""Feuilles Excel A : Hypothèses, WBS/CBS, Échéancier (CPM/PERT), Gantt, Ressources, EVM."""
import numpy as np
from xl_core import *
from models.config import *
from models import dataset as ds, pmbok

POS = {}          # positions partagées entre modules
FIRST, N = 5, 40  # première ligne (0-based) des tables d'activités et nombre d'activités
PV_SUM, EV_SUM, AC_SUM = 45, 90, 135   # lignes (0-based) des totaux mensuels dans EVM_Mensuel


def build_hypotheses(B, R):
    ws = B.sheet("Hypotheses", "Hypothèses et paramètres (source unique des calculs)", "Cellules bleues sur fond jaune = saisies ; noir = formules ; vert = liens. Toutes les données sont FICTIVES (pédagogiques).", BLUE, [46, 17, 17, 17, 17, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14])
    F = B.F; r = [3]

    def sec(t): r[0] += 1; ws.write(r[0], 0, t, F("sec")); [ws.write(r[0], c, "", F("sec")) for c in range(1, 4)]; r[0] += 1

    def row(label, name, val, nf=None, unit="", note="", kind="inp"):
        ws.write(r[0], 0, label, F("txt"))
        if isinstance(val, str) and val.startswith("="): ws.write_formula(r[0], 1, val, F("calc", nf))
        else: ws.write(r[0], 1, val, F(kind, nf))
        ws.write(r[0], 2, unit, F("txt")); ws.write(r[0], 3, note, F("note"))
        if name: B.name(name, A("Hypotheses", r[0], 1))
        r[0] += 1; return r[0] - 1

    ws.merge_range(2, 0, 2, 3, "Le scénario actif se choisit sur la feuille Accueil (liste déroulante, plage nommée « Scenario »).", F("note"))
    sec("1. Projet")
    row("Nom du projet", None, PROJECT["name"], kind="inp"); ws.set_column(1, 1, 17)
    row("Surface utile", "Surface", PROJECT["area_m2"], "#,##0", "m²")
    row("Date de démarrage (lundi)", "DateDebut", (PROJECT["start"] - __import__("datetime").date(1899, 12, 30)).days, "dd/mm/yyyy", "date")
    row("Durée de construction", "DureeMois", PROJECT["duration_months"], "0", "mois")
    row("Durée de construction (baseline)", "DureeSem", PROJECT["duration_weeks"], "0", "semaines")
    row("Semaines par mois", "SemParMois", "=DureeSem/DureeMois", "0.000", "sem./mois")
    row("Semaine de la date d'état", "SemEtat", PROJECT["status_week"], "0", "semaine", "Fin du mois 9")
    row("Mois de la date d'état", "MoisEtat", PROJECT["status_month"], "0", "mois")
    sec("2. Budget (MAD)")
    row("Performance Measurement Baseline = BAC (hors contingence)", "PMB", PMB, "#,##0", "MAD", "Somme des budgets des 40 lots de travail")
    row("Contingence (% du BAC)", "ContPct", CONTINGENCY_PCT, "0.0%", "%")
    row("Contingence", "Contingence", "=PMB*ContPct", "#,##0", "MAD", "Dans la baseline des coûts, gérée par le chef de projet")
    row("Baseline des coûts (BAC + contingence)", "BaseCout", "=PMB+Contingence", "#,##0", "MAD", "Valeur de CAPEX retenue dans le modèle financier")
    row("Réserve de management", "ReserveMgmt", MGMT_RESERVE, "#,##0", "MAD", "Hors baseline : autorisation du sponsor requise")
    row("Enveloppe de financement", "Enveloppe", "=BaseCout+ReserveMgmt", "#,##0", "MAD")
    for k, nm in (("ETU", "PartETU"), ("GO", "PartGO"), ("SO", "PartSO"), ("EQP", "PartEQP")): row(f"Part CBS – {CBS_LABEL[k]}", nm, CBS_SHARE[k], "0.0%", "% du BAC")
    row("Contrôle : somme des parts CBS", "CtrlParts", "=PartETU+PartGO+PartSO+PartEQP", "0.0%", "doit = 100 %")
    row("Part bâtiment (ETU + GO + SO)", "PartBat", "=PartETU+PartGO+PartSO", "0.0%", "%")
    row("Part équipements", "PartEquip", "=PartEQP", "0.0%", "%")
    row("Coût de prolongation du chantier", "CoutRetardMois", DELAY_COST_PER_MONTH, "#,##0", "MAD/mois")
    sec("3. Exploitation (10 ans)")
    row("Tarif stockage", "TarifStock", OPS["tariff_storage"], "#,##0", "MAD/m² occupé/an")
    row("Tarif services logistiques (3PL)", "TarifServ", OPS["tariff_services"], "#,##0", "MAD/m² occupé/an")
    row("Inflation des prix de vente", "InflPrix", OPS["price_inflation"], "0.0%", "%/an")
    row("Inflation des coûts", "InflCout", OPS["cost_inflation"], "0.0%", "%/an")
    fo = OPS["fixed_opex"]; first = r[0]
    for k, v in fo.items(): row(f"Opex fixe – {k.replace('_', ' ')}", None, v, "#,##0", "MAD/an (année 1)")
    row("Total opex fixe (année 1)", "OpexFixe", f"=SUM(B{first+1}:B{r[0]})", "#,##0", "MAD/an")
    row("Coût variable", "CoutVar", OPS["var_cost_per_m2"], "#,##0", "MAD/m² occupé/an")
    row("Impôt sur les sociétés (à valider)", "TauxIS", OPS["tax_rate"], "0.0%", "%", "Hypothèse : IS 20 % (bénéfice < 100 M DH) – à valider avec la LF en vigueur")
    row("BFR en % du chiffre d'affaires", "BFRpct", OPS["bfr_pct"], "0.0%", "%")
    row("Amortissement bâtiment", "AmortBat", OPS["dep_building_years"], "0", "ans")
    row("Amortissement équipements", "AmortEquip", OPS["dep_equipment_years"], "0", "ans")
    row("Valeur de revente bâtiment (% du coût bâtiment)", "VRpct", OPS["residual_building_pct"], "0%", "%")
    row("Valeur nette comptable du bâtiment à N=10", "VNCpct", OPS["nbv_building_end"], "0%", "%")
    row("Taux d'amortissement annuel (sur CAPEX)", "TxAmort", "=PartBat/AmortBat+PartEquip/AmortEquip", "0.0000%", "%/an")
    sec("4. Financement et WACC")
    row("Fonds propres", "PartFP", FIN["equity_pct"], "0%", "%")
    row("Dette", "PartDette", "=1-PartFP", "0%", "%")
    row("Coût de la dette avant impôt", "CoutDette", FIN["kd"], "0.00%", "%")
    row("Taux sans risque", "TauxSR", FIN["rf"], "0.00%", "%")
    row("Prime de risque marché", "PrimeMarche", FIN["erp"], "0.00%", "%")
    row("Bêta désendetté", "BetaU", FIN["beta_u"], "0.00")
    row("Prime de taille / pays", "PrimeTaille", FIN["size_premium"], "0.00%", "%")
    row("Durée de la dette (1 an de différé + annuités)", "DureeDette", FIN["debt_years"], "0", "ans")
    row("Frais de dossier bancaire", "FraisDossier", FIN["upfront_fee"], "0.00%", "% de la dette")
    row("Bêta endetté (Hamada)", "BetaL", "=BetaU*(1+(1-TauxIS)*PartDette/PartFP)", "0.000")
    row("Coût des fonds propres (CAPM)", "CoutFP", "=TauxSR+BetaL*PrimeMarche+PrimeTaille", "0.00%", "%")
    row("WACC de base", "WACC0", "=PartFP*CoutFP+PartDette*CoutDette*(1-TauxIS)", "0.00%", "%", "Les frais financiers sont exclus des flux : ils sont déjà dans le WACC (pas de double comptage)")
    sec("5. Seuils d'alerte")
    for lab, nm, v, nf in [("CPI – attention", "Seuil_CPI_att", THRESHOLDS["cpi_warn"], "0.00"), ("CPI – critique", "Seuil_CPI_crit", THRESHOLDS["cpi_crit"], "0.00"),
                           ("SPI – attention", "Seuil_SPI_att", THRESHOLDS["spi_warn"], "0.00"), ("SPI – critique", "Seuil_SPI_crit", THRESHOLDS["spi_crit"], "0.00"),
                           ("EAC/BAC − 1 – attention", "Seuil_EAC_att", THRESHOLDS["eac_over_bac_warn"], "0.0%"), ("EAC/BAC − 1 – critique", "Seuil_EAC_crit", THRESHOLDS["eac_over_bac_crit"], "0.0%"),
                           ("Score de risque critique", "Seuil_Risque", THRESHOLDS["risk_critical_score"], "0"), ("DSCR minimal (covenant)", "Seuil_DSCR", THRESHOLDS["dscr_min"], "0.00"),
                           ("Consommation de contingence – attention", "Seuil_Cont", THRESHOLDS["contingency_burn_warn"], "0%")]:
        row(lab, nm, v, nf)
    sec("6. Scénarios (multiplicateurs appliqués au cas central)")
    hr = r[0]
    for j, t in enumerate(["Paramètre", "Pessimiste", "Central", "Optimiste", "SÉLECTION"]): ws.write(hr, j, t, F("h"))
    r[0] += 1
    params = [("CAPEX (×)", "capex_mult", "Sc_capex", "0.00"), ("Retard de mise en service (mois)", "delay_m", "Sc_delay", "0.0"), ("Prix (×)", "price_mult", "Sc_prix", "0.00"), ("Volume / occupation (×)", "vol_mult", "Sc_vol", "0.00"),
              ("Coûts d'exploitation (×)", "opex_mult", "Sc_opex", "0.00"), ("Décalage de WACC (points)", "wacc_shift", "Sc_wacc", "0.00%"), ("Valeur résiduelle (×)", "rv_mult", "Sc_rv", "0.00"), ("Décalage du coût de la dette (points)", "kd_shift", "Sc_kd", "0.00%")]
    POS["scn_rows"] = {}
    for lab, key, nm, nf in params:
        ws.write(r[0], 0, lab, F("txt"))
        for j, sname in enumerate(["Pessimiste", "Central", "Optimiste"]): ws.write(r[0], 1 + j, SCENARIOS[sname][key], F("inp", nf))
        ws.write_formula(r[0], 4, f"=INDEX(B{r[0]+1}:D{r[0]+1},MATCH(Scenario,$B${hr+1}:$D${hr+1},0))", F("calc", nf, bold=True)); B.name(nm, A("Hypotheses", r[0], 4))
        POS["scn_rows"][key] = r[0]; r[0] += 1
    ws.write(r[0], 0, "WACC du scénario actif", F("txt")); ws.write_formula(r[0], 4, "=WACC0+PartDette*(1-TauxIS)*Sc_kd+Sc_wacc", F("calc", "0.00%", bold=True)); B.name("WACC_Sel", A("Hypotheses", r[0], 4)); r[0] += 1
    POS["scn_hdr"] = hr
    sec("7. Vecteurs d'exploitation (années 1 à 10)")
    v0 = r[0]
    labels = ["Année k", "Taux d'occupation", "Chiffre d'affaires de base (MAD)", "Opex fixe (MAD)", "Opex variable de base (MAD)", "Variation du CA (MAD)"]
    for i, l in enumerate(labels): ws.write(v0 + i, 0, l, F("lbl"))
    ws.set_column(1, 12, 15)
    for k in range(10):
        c = 1 + k; cl = cn(c)
        ws.write(v0, c, k + 1, F("h")); ws.write(v0 + 1, c, OPS["occupancy_ramp"][k], F("inp", "0%"))
        ws.write_formula(v0 + 2, c, f"=Surface*{cl}{v0+2}*(TarifStock+TarifServ)*(1+InflPrix)^({cl}{v0+1}-1)", F("calc", "#,##0"))
        ws.write_formula(v0 + 3, c, f"=OpexFixe*(1+InflCout)^({cl}{v0+1}-1)", F("calc", "#,##0"))
        ws.write_formula(v0 + 4, c, f"=Surface*{cl}{v0+2}*CoutVar*(1+InflCout)^({cl}{v0+1}-1)", F("calc", "#,##0"))
        ws.write_formula(v0 + 5, c, f"={cl}{v0+3}-" + (f"{cn(c-1)}{v0+3}" if k else "0"), F("calc", "#,##0"))
    for nm, i in (("OpK", 0), ("Ramp", 1), ("OpR", 2), ("OpF", 3), ("OpV", 4), ("OpDR", 5)): B.name(nm, f"'Hypotheses'!$B${v0+i+1}:$K${v0+i+1}")
    r[0] = v0 + 7
    sec("8. Calendrier des décaissements de CAPEX (mois 1 à 18)")
    m0 = r[0]
    for i, l in enumerate(["Mois m", "Jours depuis le démarrage = ARRONDI(365·m/12)", "t (années) = jours/365", "Poids de décaissement (courbe en S de la baseline PV)"]): ws.write(m0 + i, 0, l, F("lbl"))
    for m in range(1, 19):
        c = m; cl = cn(c)
        ws.write(m0, c, m, F("h")); ws.write_formula(m0 + 1, c, f"=ROUND(365*{cl}{m0+1}/12,0)", F("calc", "0")); ws.write_formula(m0 + 2, c, f"={cl}{m0+2}/365", F("calc", "0.0000"))
        ws.write_formula(m0 + 3, c, f"=(EVM_Mensuel!{cn(2+m)}{PV_SUM+1}-EVM_Mensuel!{cn(1+m)}{PV_SUM+1})/(EVM_Mensuel!U{PV_SUM+1}-EVM_Mensuel!C{PV_SUM+1})", F("link", "0.00%"))
    for nm, i in (("MoisK", 0), ("Tm", 2), ("Wm", 3)): B.name(nm, f"'Hypotheses'!$B${m0+i+1}:$S${m0+i+1}")
    ws.write(m0 + 4, 0, "Contrôle : somme des poids = 100 %", F("txt")); ws.write_formula(m0 + 4, 1, f"=SUM(B{m0+4}:S{m0+4})", F("calc", "0.00%")); B.name("CtrlPoids", A("Hypotheses", m0 + 4, 1))
    POS["wm_row"] = m0 + 3
    ws.freeze_panes(3, 1)
    return ws


def build_wbs(B, R):
    ws = B.sheet("WBS_CBS", "WBS, CBS et budget (MAD)", "Budget des lots = répartition des plafonds CBS au prorata des poids, arrondi au millier ; reliquat sur la ligne d'ajustement.", GREEN, [8, 7, 46, 28, 8, 9, 15, 15, 16, 10, 12])
    F = B.F; a = R["acts"]; hdr = FIRST - 1
    for j, t in enumerate(["WBS", "Id", "Lot de travail", "Phase", "CBS", "Poids", "Budget brut", "Arrondi (millier)", "Budget du lot (MAD)", "Ligne d'ajustement", "% du BAC"]): ws.write(hdr, j, t, F("h"))
    adj = {}
    for cat in ["ETU", "GO", "SO", "EQP"]:
        sub = a[a.cat == cat]; raw = ds._A  # noqa
    # ligne d'ajustement = première ligne de montant arrondi maximal de la catégorie (comme le modèle Python)
    for cat in ["ETU", "GO", "SO", "EQP"]:
        m = (a.cat == cat).values; w = a.loc[m, "budget"].values; idxs = np.where(m)[0]
        wts = np.array([x[4] for x in ds._A])[m]; rawr = np.round(wts / wts.sum() * PMB * CBS_SHARE[cat] / 1000) * 1000
        adj[idxs[int(np.argmax(rawr))]] = 1
    for i, row in enumerate(a.itertuples()):
        rr = FIRST + i; e = rr + 1; wts = ds._A[i][4]; POS.setdefault("act_row", {})[row.id] = rr
        ws.write(rr, 0, row.wbs, F("txt")); ws.write(rr, 1, row.id, F("txt")); ws.write(rr, 2, row.name, F("txt")); ws.write(rr, 3, row.phase.split("-")[1], F("txt")); ws.write(rr, 4, row.cat, F("txt"))
        ws.write(rr, 5, wts, F("inp", "0.0"))
        sh = f"INDEX($D$58:$D$61,MATCH(E{e},$A$58:$A$61,0))"
        ws.write_formula(rr, 6, f"=F{e}/SUMIF($E${FIRST+1}:$E${FIRST+N},E{e},$F${FIRST+1}:$F${FIRST+N})*PMB*{sh}", F("calc", "#,##0"))
        ws.write_formula(rr, 7, f"=ROUND(G{e},-3)", F("calc", "#,##0"))
        ws.write(rr, 9, adj.get(i, 0), F("inp", "0"))
        ws.write_formula(rr, 8, f"=IF(J{e}=1,PMB*{sh}-(SUMIF($E${FIRST+1}:$E${FIRST+N},E{e},$H${FIRST+1}:$H${FIRST+N})-H{e}),H{e})", F("calc", "#,##0", bold=True))
        ws.write_formula(rr, 10, f"=I{e}/PMB", F("calc", "0.0%"))
    t = FIRST + N
    ws.write(t, 2, "TOTAL des lots (= BAC)", F("lbl")); ws.write_formula(t, 8, f"=SUM(I{FIRST+1}:I{t})", F("calc", "#,##0", bold=True)); B.name("BudgetLots", A("WBS_CBS", t, 8))
    ws.write(t + 1, 2, "Contrôle : total des lots − PMB", F("txt")); ws.write_formula(t + 1, 8, "=BudgetLots-PMB", F("calc", "#,##0")); B.name("CtrlBudget", A("WBS_CBS", t + 1, 8))
    ws.write(55, 0, "Structure du coût (CBS)", F("sec"))
    for j, tt in enumerate(["CBS", "Libellé", "", "Part du BAC", "Plafond CBS (MAD)", "Somme des lots", "Écart"]): ws.write(56, j, tt, F("h"))
    for k, (cat, nm) in enumerate([("ETU", "PartETU"), ("GO", "PartGO"), ("SO", "PartSO"), ("EQP", "PartEQP")]):
        rr = 57 + k; e = rr + 1
        ws.write(rr, 0, cat, F("txt")); ws.write(rr, 1, CBS_LABEL[cat], F("txt")); ws.write(rr, 2, "", F("txt"))
        ws.write_formula(rr, 3, f"={nm}", F("link", "0.0%")); ws.write_formula(rr, 4, f"=PMB*D{e}", F("calc", "#,##0"))
        ws.write_formula(rr, 5, f"=SUMIF($E${FIRST+1}:$E${FIRST+N},A{e},$I${FIRST+1}:$I${FIRST+N})", F("calc", "#,##0")); ws.write_formula(rr, 6, f"=F{e}-E{e}", F("calc", "#,##0"))
    ws.write(62, 1, "Contingence", F("txt")); ws.write_formula(62, 4, "=Contingence", F("link", "#,##0"))
    ws.write(63, 1, "Baseline des coûts", F("lbl")); ws.write_formula(63, 4, "=BaseCout", F("link", "#,##0", bold=True))
    ws.write(64, 1, "Réserve de management (hors baseline)", F("txt")); ws.write_formula(64, 4, "=ReserveMgmt", F("link", "#,##0"))
    ws.write(65, 1, "Enveloppe de financement", F("lbl")); ws.write_formula(65, 4, "=Enveloppe", F("link", "#,##0", bold=True))
    ws.write(67, 0, "Budget par phase", F("sec"))
    for j, tt in enumerate(["Phase", "", "", "", "Budget (MAD)", "Nombre de lots"]): ws.write(68, j, tt, F("h"))
    for k, ph in enumerate(pmbok.PROJECT_PHASES):
        rr = 69 + k; nm = ph.split("-")[1]
        ws.write(rr, 0, nm, F("txt")); [ws.write(rr, c, "", F("txt")) for c in (1, 2, 3)]
        ws.write_formula(rr, 4, f'=SUMIF($D${FIRST+1}:$D${FIRST+N},A{rr+1},$I${FIRST+1}:$I${FIRST+N})', F("calc", "#,##0")); ws.write_formula(rr, 5, f'=COUNTIF($D${FIRST+1}:$D${FIRST+N},A{rr+1})', F("calc", "0"))
    ws.freeze_panes(FIRST, 3)
    POS["phase_rows"] = (69, 69 + len(pmbok.PROJECT_PHASES))


def _cpm_block(ws, F, c0, durcol, rows, preds, succs, T_cell, cols=("ES", "EF", "LS", "LF", "TF", "FF", "Crit"), fmt="0.0"):
    """Écrit ES/EF/LS/LF/TF/FF/Crit avec références directes aux cellules (pas d'INDEX/MATCH => pas de circularité)."""
    cES, cEF, cLS, cLF, cTF, cFF, cCr = [c0 + i for i in range(7)]
    for i, id_ in enumerate(rows):
        rr = rows[id_]; e = rr + 1; d = f"{cn(durcol)}{e}"
        pr = [f"{cn(cEF)}{rows[p]+1}" for p in preds[id_]]; sc = [f"{cn(cLS)}{rows[s]+1}" for s in succs[id_]]; sc_es = [f"{cn(cES)}{rows[s]+1}" for s in succs[id_]]
        ws.write_formula(rr, cES, "=MAX(0" + "".join("," + p for p in pr) + ")", F("calc", fmt))
        ws.write_formula(rr, cEF, f"={cn(cES)}{e}+{d}", F("calc", fmt))
        ws.write_formula(rr, cLF, "=MIN(" + ",".join(sc + [T_cell]) + ")" if not sc else "=MIN(" + ",".join(sc) + ")", F("calc", fmt))
        ws.write_formula(rr, cLS, f"={cn(cLF)}{e}-{d}", F("calc", fmt))
        ws.write_formula(rr, cTF, f"={cn(cLS)}{e}-{cn(cES)}{e}", F("calc", fmt))
        ws.write_formula(rr, cFF, "=MIN(" + ",".join(sc_es + ([T_cell] if not sc_es else [])) + f")-{cn(cEF)}{e}", F("calc", fmt))
        ws.write_formula(rr, cCr, f"=IF(ABS({cn(cTF)}{e})<0.000001,1,0)", F("calc", "0"))


def build_schedule(B, R):
    ws = B.sheet("Echeancier", "Échéancier : PERT / CPM (ES, EF, LS, LF, marges, chemin critique)", "Relations fin→début sans décalage. Les passes avant/arrière utilisent des références directes (aucune circularité).", ORANGE,
                 [6, 40, 22, 16, 14, 5, 5, 5, 7, 8, 7, 8, 7, 7, 7, 7, 7, 7, 6, 7, 7, 7, 7, 7, 7, 6, 8, 8])
    F = B.F; a = R["acts"]; hdr = FIRST - 1
    ids = list(a.id); rows = {i: FIRST + k for k, i in enumerate(ids)}; POS["sch_row"] = rows
    preds = {r.id: [p for p in r.preds.split(",") if p] for r in a.itertuples()}; succs = {i: [j for j in ids if i in preds[j]] for i in ids}
    ws.merge_range(hdr - 1, 12, hdr - 1, 18, "CPM baseline (durée = M)", F("h2")); ws.merge_range(hdr - 1, 19, hdr - 1, 25, "CPM sur durées espérées PERT (te)", F("h2")); ws.merge_range(hdr - 1, 26, hdr - 1, 27, "Réel / prévisionnel", F("h2"))
    heads = ["Id", "Activité", "Prédécesseurs", "Successeurs", "", "O", "M", "P", "te", "Variance", "Δ réel", "Durée réelle", "ES", "EF", "LS", "LF", "MT", "ML", "Crit.", "ES", "EF", "LS", "LF", "MT", "ML", "Crit.", "ES réel", "EF réel"]
    heads[4] = "Phase"
    for j, t in enumerate(heads): ws.write(hdr, j, t, F("h"))
    TB, TT, TF_ = "$D$3", "$H$3", "$L$3"
    for i, r_ in enumerate(a.itertuples()):
        rr = rows[r_.id]; e = rr + 1; o = ds._A[i]
        ws.write(rr, 0, r_.id, F("txt")); ws.write(rr, 1, r_.name, F("txt")); ws.write(rr, 2, r_.preds, F("txt")); ws.write(rr, 3, ",".join(succs[r_.id]), F("txt")); ws.write(rr, 4, r_.phase.split("-")[1][:12], F("txt"))
        ws.write(rr, 5, r_.O, F("inp", "0")); ws.write(rr, 6, r_.M, F("inp", "0")); ws.write(rr, 7, r_.P, F("inp", "0"))
        ws.write_formula(rr, 8, f"=(F{e}+4*G{e}+H{e})/6", F("calc", "0.00")); ws.write_formula(rr, 9, f"=((H{e}-F{e})/6)^2", F("calc", "0.000"))
        ws.write(rr, 10, r_.delta, F("inp", "0")); ws.write_formula(rr, 11, f"=G{e}+K{e}", F("calc", "0"))
    _cpm_block(ws, F, 12, 6, rows, preds, succs, TB)
    _cpm_block(ws, F, 19, 8, rows, preds, succs, TT)
    for r_ in a.itertuples():
        rr = rows[r_.id]; e = rr + 1; pr = [f"AB{rows[p]+1}" for p in preds[r_.id]]
        ws.write_formula(rr, 26, "=MAX(0" + "".join("," + p for p in pr) + ")", F("calc", "0.0")); ws.write_formula(rr, 27, f"=AA{e}+L{e}", F("calc", "0.0"))
    f0, f1 = FIRST + 1, FIRST + N
    # --- synthèse (ligne 3)
    ws.write(2, 0, "T baseline", F("lbl")); ws.write_formula(2, 3, f"=MAX(N{f0}:N{f1})", F("calc", "0.0", bold=True)); B.name("T_Base", A("Echeancier", 2, 3))
    ws.write(2, 6, "T (te)", F("lbl")); ws.write_formula(2, 7, f"=MAX(U{f0}:U{f1})", F("calc", "0.0", bold=True)); B.name("T_TE", A("Echeancier", 2, 7))
    ws.write(2, 10, "T prévisionnel", F("lbl")); ws.write_formula(2, 11, f"=MAX(AB{f0}:AB{f1})", F("calc", "0.0", bold=True)); B.name("T_Prev", A("Echeancier", 2, 11))
    ws.write(2, 14, "Activités critiques", F("lbl")); ws.write_formula(2, 16, f"=SUM(S{f0}:S{f1})", F("calc", "0", bold=True)); B.name("N_Crit", A("Echeancier", 2, 16))
    # --- statistiques PERT sous la table
    t0 = FIRST + N + 2
    ws.write(t0, 0, "Statistiques PERT (chemin critique du CPM sur durées espérées)", F("sec"))
    items = [("Durée espérée μ (semaines)", f"=SUMPRODUCT(Z{f0}:Z{f1},I{f0}:I{f1})", "0.00", "PERT_mu"), ("Variance du chemin critique", f"=SUMPRODUCT(Z{f0}:Z{f1},J{f0}:J{f1})", "0.000", "PERT_var"),
             ("Écart-type σ", "=SQRT(PERT_var)", "0.00", "PERT_sd"), ("P(fin ≤ date contractuelle de 78 sem.)", "=NORM.S.DIST((DureeSem-PERT_mu)/PERT_sd,TRUE)", "0.0%", "PERT_p78"),
             ("Durée à 80 % de confiance (semaines)", "=PERT_mu+NORM.S.INV(0.8)*PERT_sd", "0.0", "PERT_p80"), ("Retard prévisionnel (semaines)", "=T_Prev-T_Base", "0.0", "Retard_Prev")]
    for k, (l, fo, nf, nm) in enumerate(items):
        ws.merge_range(t0 + 1 + k, 0, t0 + 1 + k, 2, l, F("txt")); ws.write_formula(t0 + 1 + k, 3, fo, F("calc", nf, bold=True)); B.name(nm, A("Echeancier", t0 + 1 + k, 3))
    ws.write(t0 + 8, 0, "Chemin critique (baseline)", F("lbl"))
    ws.merge_range(t0 + 8, 3, t0 + 8, 18, "", F("txt"))
    ws.write_array_formula(t0 + 8, 3, t0 + 8, 3, f'{{=TEXTJOIN(" → ",TRUE,IF(S{f0}:S{f1}=1,A{f0}:A{f1},""))}}', F("txt"))
    ws.freeze_panes(FIRST, 2)
    ws.conditional_format(FIRST, 18, FIRST + N - 1, 18, {"type": "cell", "criteria": "==", "value": 1, "format": B.f(bg_color="#FECACA", bold=True)})
    ws.conditional_format(FIRST, 25, FIRST + N - 1, 25, {"type": "cell", "criteria": "==", "value": 1, "format": B.f(bg_color="#FECACA", bold=True)})
    return rows


def build_gantt(B, R):
    ws = B.sheet("Gantt", "Diagramme de Gantt dynamique (baseline, prévisionnel, chemin critique)", "Gris = baseline ; bleu = prévisionnel actualisé ; rouge = prévisionnel critique ; colonne dorée = date d'état. Mis à jour par les formules de l'échéancier.", ORANGE, [6, 40, 6])
    F = B.F; hdr = 4; w0 = 3; NW = 92; rows = POS["sch_row"]
    ws.write(hdr, 0, "Id", F("h")); ws.write(hdr, 1, "Activité", F("h")); ws.write(hdr, 2, "Crit.", F("h"))
    ws.set_column(w0, w0 + NW - 1, 1.6)
    for k in range(NW): ws.write(hdr, w0 + k, k, B.f(font_size=7, rotation=90, align="center", bold=True, font_color="white", bg_color=NAVY))
    ws.set_row(hdr, 26)
    for id_, er in rows.items():
        rr = er; e = er + 1
        ws.write_formula(rr, 0, f"=Echeancier!A{e}", F("link")); ws.write_formula(rr, 1, f"=Echeancier!B{e}", F("link")); ws.write_formula(rr, 2, f"=Echeancier!S{e}", F("link", "0"))
        for k in range(NW):
            c = cn(w0 + k)
            ws.write_formula(rr, w0 + k, f"=({c}${hdr+1}>=Echeancier!$M{e})*({c}${hdr+1}<Echeancier!$N{e})+2*({c}${hdr+1}>=Echeancier!$AA{e})*({c}${hdr+1}<Echeancier!$AB{e})", B.f(num_format=";;;", border=1, border_color="#E2E8F0"))
    rng = (FIRST, w0, FIRST + N - 1, w0 + NW - 1); tl = rc(FIRST, w0)
    ws.conditional_format(*rng, {"type": "formula", "criteria": f"=AND({tl}>=2,$C{FIRST+1}=1)", "format": B.f(bg_color=RED, font_color=RED), "stop_if_true": True})
    ws.conditional_format(*rng, {"type": "cell", "criteria": ">=", "value": 2, "format": B.f(bg_color=BLUE, font_color=BLUE), "stop_if_true": True})
    ws.conditional_format(*rng, {"type": "cell", "criteria": "==", "value": 1, "format": B.f(bg_color=MGREY, font_color=MGREY), "stop_if_true": True})
    ws.conditional_format(*rng, {"type": "formula", "criteria": f"={cn(w0)}${hdr+1}=SemEtat", "format": B.f(bg_color="#FDE68A")})
    ws.freeze_panes(FIRST, 3)
    ws.write(2, 0, "Semaine d'état :", F("lbl")); ws.write_formula(2, 2, "=SemEtat", F("link", "0"))


def build_resources(B, R):
    ws = B.sheet("Ressources", "Ressources : RBS, charge hebdomadaire, surcharges et matrice RACI", "Charge = somme des unités des activités actives (baseline). Rouge = dépassement de capacité.", "#8B5CF6", [10, 44, 22, 10, 12, 12, 12, 12, 12, 12, 12, 12, 12])
    F = B.F; a = R["acts"]; rows = POS["sch_row"]
    for j, t in enumerate(["Id", "Ressource", "Type", "Capacité (unités)", "Coût / unité-sem. (MAD)", "Pic de charge", "Semaines en surcharge", "Statut"]): ws.write(3, j, t, F("h"))
    NR = len(ds.RESOURCES); L0 = 3 + NR + 4; U0 = L0 + NR + 4; NW = 80
    for i, (rid, nm, ty, cap, cost) in enumerate(ds.RESOURCES):
        rr = 4 + i; e = rr + 1; lr = L0 + 1 + i + 1
        ws.write(rr, 0, rid, F("txt")); ws.write(rr, 1, nm, F("txt")); ws.write(rr, 2, ty, F("txt")); ws.write(rr, 3, cap, F("inp", "0.0")); ws.write(rr, 4, cost, F("inp", "#,##0"))
        ws.write_formula(rr, 5, f"=MAX(D{lr}:{cn(3+NW-1)}{lr})", F("calc", "0.0")); ws.write_formula(rr, 6, f"=SUMPRODUCT(--(D{lr}:{cn(3+NW-1)}{lr}>D{e}))", F("calc", "0"))
        ws.write_formula(rr, 7, f'=IF(G{e}>0,"Surcharge","OK")', F("calc"))
    ws.conditional_format(4, 7, 3 + NR, 7, {"type": "cell", "criteria": "==", "value": '"Surcharge"', "format": B.f(bg_color="#FECACA", font_color="#991B1B")})
    ws.write(L0 - 1, 0, "Charge hebdomadaire par ressource (unités) – semaine = index 0-based", F("sec"))
    ws.write(L0, 0, "Id", F("h")); ws.write(L0, 1, "Ressource", F("h")); ws.write(L0, 2, "Capacité", F("h"))
    for k in range(NW): ws.write(L0, 3 + k, k, B.f(font_size=7, bold=True, font_color="white", bg_color=NAVY, align="center"))
    ws.set_column(3, 3 + NW - 1, 4.2)
    fr, lr_ = FIRST + 1, FIRST + N
    # matrice des unités (feuille elle-même)
    ws.write(U0 - 1, 0, "Matrice d'affectation : unités par lot de travail (saisies)", F("sec"))
    ws.write(U0, 0, "Id", F("h")); ws.write(U0, 1, "Activité", F("h")); ws.write(U0, 2, "", F("h"))
    for j, (rid, *_x) in enumerate(ds.RESOURCES): ws.write(U0, 3 + j, rid, F("h"))
    usage = {r.id: {kv.split(":")[0]: float(kv.split(":")[1]) for kv in r.res.split(",") if kv} for r in a.itertuples()}
    for i, r_ in enumerate(a.itertuples()):
        rr = U0 + 1 + i; ws.write(rr, 0, r_.id, F("txt")); ws.write(rr, 1, r_.name, F("txt")); ws.write(rr, 2, "", F("txt"))
        for j, (rid, *_x) in enumerate(ds.RESOURCES): ws.write(rr, 3 + j, usage[r_.id].get(rid, 0), F("inp", "0.0"))
    u1, u2 = U0 + 2, U0 + 1 + N
    for i, (rid, nm, ty, cap, cost) in enumerate(ds.RESOURCES):
        rr = L0 + 1 + i; ws.write(rr, 0, rid, F("txt")); ws.write(rr, 1, nm, F("txt")); ws.write_formula(rr, 2, f"=D{5+i}", F("link", "0.0"))
        ucol = cn(3 + i)
        for k in range(NW):
            c = cn(3 + k)
            ws.write_formula(rr, 3 + k, f"=SUMPRODUCT(${ucol}${u1}:${ucol}${u2},(ROUND(Echeancier!$M${fr}:$M${lr_},0)<={c}${L0+1})*(ROUND(Echeancier!$N${fr}:$N${lr_},0)>{c}${L0+1}))", B.f(num_format="0.0;;", font_size=8, border=1, border_color="#E2E8F0"))
    ws.conditional_format(L0 + 1, 3, L0 + NR, 3 + NW - 1, {"type": "formula", "criteria": f"=D{L0+2}>$C{L0+2}", "format": B.f(bg_color=RED, font_color="white")})
    POS["load_rows"] = (L0 + 1, L0 + NR); POS["load_w"] = NW
    # RACI
    r0 = U0 + N + 4
    ws.write(r0 - 1, 0, "Matrice RACI (R = réalise, A = approuve, C = consulté, I = informé) – contrôle : exactement un « A » par ligne", F("sec"))
    ws.write(r0, 0, "", F("h")); ws.write(r0, 1, "Lot / processus", F("h")); ws.write(r0, 2, "", F("h"))
    for j, role in enumerate(ds.ROLES): ws.write(r0, 3 + j, role, B.f(bold=True, font_color="white", bg_color=NAVY, text_wrap=True, align="center", font_size=8, border=1))
    ws.write(r0, 3 + len(ds.ROLES), "Nb de A", F("h")); ws.set_row(r0, 48)
    for i, (lot, v) in enumerate(ds.RACI.items()):
        rr = r0 + 1 + i; ws.write(rr, 0, i + 1, F("txt")); ws.write(rr, 1, lot, F("txt")); ws.write(rr, 2, "", F("txt"))
        for j, x in enumerate(v.split(",")): ws.write(rr, 3 + j, "" if x == "-" else x, B.f(align="center", bold=True, border=1, border_color=MGREY))
        ws.write_formula(rr, 3 + len(ds.ROLES), f'=COUNTIF(D{rr+1}:{cn(2+len(ds.ROLES))}{rr+1},"A")', F("calc", "0"))
    rr1, rr2 = r0 + 2, r0 + 1 + len(ds.RACI); cc = cn(3 + len(ds.ROLES))
    for t, col in (("R", "#10B981"), ("A", "#EF4444"), ("C", "#F59E0B"), ("I", "#CBD5E1")):
        ws.conditional_format(r0 + 1, 3, rr2 - 1, 2 + len(ds.ROLES), {"type": "cell", "criteria": "==", "value": f'"{t}"', "format": B.f(bg_color=col, font_color="white" if t in "RA" else NAVY)})
    ws.write(rr2 + 1, 1, "Contrôle RACI : toutes les lignes ont exactement un A", F("lbl")); ws.write_formula(rr2 + 1, 3, f'=IF(COUNTIF({cc}{rr1}:{cc}{rr2},1)=ROWS({cc}{rr1}:{cc}{rr2}),"OK","ERREUR")', F("calc")); B.name("CtrlRACI", A("Ressources", rr2 + 1, 3))
    ws.freeze_panes(4, 2)


def build_evm(B, R):
    ws = B.sheet("EVM", "Maîtrise des coûts et des délais : EVM (valeur acquise) à la date d'état", "PV = budget × avancement planifié ; EV = budget × avancement réel (arrondi à 0,001) ; AC = EV × facteur de coût réel. EAC par 4 méthodes.", RED, [6, 40, 14, 8, 8, 8, 8, 8, 8, 14, 9, 14, 14, 14, 3, 38, 18, 52])
    F = B.F; a = R["acts"]; hdr = FIRST - 1; rows = POS["sch_row"]
    for j, t in enumerate(["Id", "Activité", "Budget (BAC lot)", "ES", "Durée", "ES réel", "Durée réelle", "k réel", "k reste", "PV", "% réel", "EV", "AC", "ETC ré-estimé"]): ws.write(hdr, j, t, F("h"))
    for i, r_ in enumerate(a.itertuples()):
        rr = FIRST + i; e = rr + 1; er = rows[r_.id] + 1; wr = POS["act_row"][r_.id] + 1
        ws.write_formula(rr, 0, f"=Echeancier!A{er}", F("link")); ws.write_formula(rr, 1, f"=Echeancier!B{er}", F("link")); ws.write_formula(rr, 2, f"=WBS_CBS!I{wr}", F("link", "#,##0"))
        ws.write_formula(rr, 3, f"=Echeancier!M{er}", F("link", "0")); ws.write_formula(rr, 4, f"=Echeancier!G{er}", F("link", "0")); ws.write_formula(rr, 5, f"=Echeancier!AA{er}", F("link", "0")); ws.write_formula(rr, 6, f"=Echeancier!L{er}", F("link", "0"))
        ws.write(rr, 7, r_.k_act, F("inp", "0.00")); ws.write(rr, 8, r_.k_fc, F("inp", "0.00"))
        ws.write_formula(rr, 9, f"=C{e}*MAX(0,MIN(1,(SemEtat-D{e})/E{e}))", F("calc", "#,##0"))
        ws.write_formula(rr, 10, f"=ROUND(MAX(0,MIN(1,(SemEtat-F{e})/G{e})),3)", F("calc", "0.0%"))
        ws.write_formula(rr, 11, f"=C{e}*K{e}", F("calc", "#,##0")); ws.write_formula(rr, 12, f"=L{e}*H{e}", F("calc", "#,##0")); ws.write_formula(rr, 13, f"=C{e}*(1-K{e})*I{e}", F("calc", "#,##0"))
    f0, f1 = FIRST + 1, FIRST + N
    tr = FIRST + N; ws.write(tr, 1, "TOTAL", F("lbl"))
    for c in (2, 9, 11, 12, 13): ws.write_formula(tr, c, f"=SUM({cn(c)}{f0}:{cn(c)}{f1})", F("calc", "#,##0", bold=True))
    # indicateurs (colonnes P:R)
    ws.write(3, 15, "Indicateurs de performance", F("h")); ws.write(3, 16, "Valeur", F("h")); ws.write(3, 17, "Lecture", F("h"))
    ind = [("BAC", "=PMB", "#,##0", "EV_BAC", "Budget à terminaison (baseline EVM, hors contingence)"), ("PV – valeur planifiée", f"=J{tr+1}", "#,##0", "EV_PV", "Travail prévu à date"), ("EV – valeur acquise", f"=L{tr+1}", "#,##0", "EV_EV", "Travail réalisé valorisé au budget"),
           ("AC – coût réel", f"=M{tr+1}", "#,##0", "EV_AC", "Dépenses réelles à date"), ("CV = EV − AC", "=EV_EV-EV_AC", "#,##0", "EV_CV", "< 0 : dépassement de coût"), ("SV = EV − PV", "=EV_EV-EV_PV", "#,##0", "EV_SV", "< 0 : retard"),
           ("CPI = EV / AC", "=EV_EV/EV_AC", "0.000", "EV_CPI", "< 1 : on dépense plus que prévu par unité de travail"), ("SPI = EV / PV", "=EV_EV/EV_PV", "0.000", "EV_SPI", "< 1 : on avance moins vite que prévu"),
           ("Avancement planifié", "=EV_PV/EV_BAC", "0.0%", "EV_pPV", ""), ("Avancement physique", "=EV_EV/EV_BAC", "0.0%", "EV_pEV", ""), ("Avancement financier", "=EV_AC/EV_BAC", "0.0%", "EV_pAC", ""),
           ("EAC – écarts typiques (BAC/CPI)", "=EV_BAC/EV_CPI", "#,##0", "EAC_typ", "L'efficience observée se poursuit"), ("EAC – écart atypique (AC + BAC − EV)", "=EV_AC+EV_BAC-EV_EV", "#,##0", "EAC_aty", "Écart considéré comme exceptionnel"),
           ("EAC – CPI × SPI", "=EV_AC+(EV_BAC-EV_EV)/(EV_CPI*EV_SPI)", "#,##0", "EAC_cs", "Délai et coût influencent l'achèvement"), ("EAC – ré-estimation ascendante (retenu)", f"=EV_AC+N{tr+1}", "#,##0", "EAC_bu", "AC + reste à faire ré-estimé lot par lot"),
           ("ETC (retenu)", "=EAC_bu-EV_AC", "#,##0", "ETC_bu", ""), ("VAC = BAC − EAC (retenu)", "=EV_BAC-EAC_bu", "#,##0", "VAC_bu", "< 0 : dépassement prévu du BAC"),
           ("TCPI (vers le BAC)", "=(EV_BAC-EV_EV)/(EV_BAC-EV_AC)", "0.000", "TCPI_BAC", "Efficience requise pour finir au BAC"), ("TCPI (vers l'EAC retenu)", "=(EV_BAC-EV_EV)/(EAC_bu-EV_AC)", "0.000", "TCPI_EAC", ""),
           ("EAC / BAC − 1", "=EAC_bu/EV_BAC-1", "0.0%", "EAC_sur_BAC", ""), ("Contingence consommée", "=MAX(EAC_bu-EV_BAC,0)", "#,##0", "Cont_Util", ""), ("Contingence restante", "=Contingence-Cont_Util", "#,##0", "Cont_Rest", ""),
           ("Date de fin prévisionnelle (semaines)", "=T_Prev", "0.0", "EV_Tprev", "CPM sur durées réelles/prévues")]
    for k, (l, fo, nf, nm, note) in enumerate(ind):
        rr = 4 + k; ws.write(rr, 15, l, F("txt")); ws.write_formula(rr, 16, fo, F("calc", nf, bold=True)); ws.write(rr, 17, note, F("note")); B.name(nm, A("EVM", rr, 16))
    POS["evm_tr"] = tr
    ws.freeze_panes(FIRST, 2)


def build_evm_monthly(B, R):
    ws = B.sheet("EVM_Mensuel", "EVM mensuel : matrices PV / EV / AC par lot et courbes en S", "Alimente la courbe en S, les poids de décaissement du CAPEX (feuille Hypotheses) et les graphiques.", RED, [6, 36] + [11] * 19 + [3, 8, 14, 14, 14, 9, 9])
    F = B.F; rows = POS["sch_row"]; a = R["acts"]
    blocks = [("PV – valeur planifiée par lot (MAD)", 3, PV_SUM, "pv"), ("EV – valeur acquise par lot (MAD)", 46, EV_SUM, "ev"), ("AC – coût réel par lot (MAD)", 89, AC_SUM, "ac")]
    # en-têtes : (ligne titre, ligne mois, ligne t) = (r-2, r-1, r) relatifs au bloc
    starts = {"pv": 5, "ev": 50, "ac": 95}
    for title, hr, sumrow, kind in blocks:
        s0 = starts[kind]
        ws.write(s0 - 3, 0, title, F("sec")); ws.write(s0 - 2, 0, "Id", F("h")); ws.write(s0 - 2, 1, "Activité", F("h")); ws.write(s0 - 1, 1, "Semaine t = m × semaines/mois", F("lbl"))
        for m in range(19):
            ws.write(s0 - 2, 2 + m, m, F("h")); ws.write_formula(s0 - 1, 2 + m, f"={cn(2+m)}{s0-1}*SemParMois", F("calc", "0.0"))
        for i, r_ in enumerate(a.itertuples()):
            rr = s0 + i; er = POS["sch_row"][r_.id] + 1; ev = FIRST + i + 1
            ws.write_formula(rr, 0, f"=Echeancier!A{er}", F("link")); ws.write_formula(rr, 1, f"=Echeancier!B{er}", F("link"))
            for m in range(19):
                c = cn(2 + m); t = f"{c}${s0}"
                if kind == "pv": fo = f"=EVM!$C{ev}*MAX(0,MIN(1,({t}-EVM!$D{ev})/EVM!$E{ev}))"
                elif kind == "ev": fo = f"=EVM!$C{ev}*ROUND(MAX(0,MIN(1,({t}-EVM!$F{ev})/EVM!$G{ev})),3)"
                else: fo = f"=EVM!$C{ev}*ROUND(MAX(0,MIN(1,({t}-EVM!$F{ev})/EVM!$G{ev})),3)*EVM!$H{ev}"
                ws.write_formula(rr, 2 + m, fo, B.f(num_format="#,##0", font_size=9, border=1, border_color="#E2E8F0"))
        ws.write(sumrow, 1, "TOTAL (MAD)", F("lbl"))
        for m in range(19):
            c = cn(2 + m); rng = f"{c}{s0+1}:{c}{s0+N}"
            if kind == "pv": ws.write_formula(sumrow, 2 + m, f"=SUM({rng})", F("calc", "#,##0", bold=True))
            else: ws.write_formula(sumrow, 2 + m, f"=IF({c}${s0-1}>MoisEtat,NA(),SUM({rng}))", F("calc", "#,##0", bold=True))
    # courbes verticales (X:AC)
    ws.write(3, 23, "Courbes mensuelles", F("sec"))
    for j, t in enumerate(["Mois", "PV (M MAD)", "EV (M MAD)", "AC (M MAD)", "CPI", "SPI"]): ws.write(4, 23 + j, t, F("h"))
    for m in range(19):
        rr = 5 + m; c = cn(2 + m)
        ws.write(rr, 23, m, F("calc", "0")); ws.write_formula(rr, 24, f"={c}{PV_SUM+1}/1000000", F("calc", "0.00")); ws.write_formula(rr, 25, f"={c}{EV_SUM+1}/1000000", F("calc", "0.00")); ws.write_formula(rr, 26, f"={c}{AC_SUM+1}/1000000", F("calc", "0.00"))
        ws.write_formula(rr, 27, f"=IFERROR(Z{rr+1}/AA{rr+1},NA())", F("calc", "0.000")); ws.write_formula(rr, 28, f"=IFERROR(Z{rr+1}/Y{rr+1},NA())", F("calc", "0.000"))
    ws.freeze_panes(3, 2)
    POS["curve_rows"] = (5, 23)
