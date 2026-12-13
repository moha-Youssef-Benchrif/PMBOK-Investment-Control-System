"""Feuilles Excel B : flux de trésorerie, financement, rentabilité, scénarios, sensibilité, Monte Carlo."""
import numpy as np
from xl_core import *
from xl_a import POS
from models.config import *

C0 = 2                    # première colonne de données (C)
NCOL = 28                 # 18 mois de CAPEX + 10 années d'exploitation


def fin_block(B, ws, r0, P, title, sheetname):
    """Modèle de flux horizontal pour un jeu de paramètres P (références de cellules). Retourne le dictionnaire des positions."""
    F = B.F; pos = {}
    ws.write(r0, 0, title, F("sec")); [ws.write(r0, c, "", F("sec")) for c in range(1, 8)]
    prm = [("CAPEX (MAD)", f"=BaseCout*{P['capex']}", "#,##0", "capex"), ("Retard de mise en service (mois)", f"={P['delay']}", "0.0", "delay"), ("Prix (×)", f"={P['prix']}", "0.00", "pm"), ("Volume (×)", f"={P['vol']}", "0.00", "vm"),
           ("Opex (×)", f"={P['opex']}", "0.00", "om"), ("Valeur résiduelle (×)", f"={P['rv']}", "0.00", "rv"),
           ("WACC appliqué", f"=WACC0+PartDette*(1-TauxIS)*{P['kd']}+{P['wacc']}", "0.00%", "r"), ("Coût de la dette appliqué", f"=CoutDette+{P['kd']}", "0.00%", "kd")]
    for i, (l, fo, nf, k) in enumerate(prm):
        ws.write(r0 + 1 + i, 0, l, F("txt")); ws.write_formula(r0 + 1 + i, 2, fo, F("calc", nf, bold=True)); pos[k] = f"$C${r0+2+i}"
    h = r0 + 10; pos["h"] = h
    labels = ["Période", "Jours depuis le démarrage", "t (années)", "Date", "Chiffre d'affaires", "Charges d'exploitation", "EBITDA", "Amortissement", "Impôt sur EBITDA − amortissement", "Variation du BFR",
              "Flux terminal (BFR + revente − impôt)", "Décaissement de CAPEX", "FLUX DE TRÉSORERIE LIBRE (FCF)", "Facteur d'actualisation", "FCF actualisé", "FCF cumulé", "FCF actualisé cumulé"]
    for i, l in enumerate(labels): ws.write(h + i, 0, l, F("lbl" if i in (0, 6, 12) else "txt"))
    ws.set_column(0, 0, 44); ws.set_column(1, 1, 3); ws.set_column(C0, C0 + NCOL - 1, 12.5)
    rowi = {k: h + i for i, k in enumerate(["per", "days", "t", "date", "rev", "opex", "ebitda", "dep", "tax", "dbfr", "term", "capexf", "fcf", "df", "pv", "cum", "cumpv"])}; pos["rows"] = rowi
    cp, dl, pm, vm, om, rv, r, cx = (pos[k] for k in ("capex", "delay", "pm", "vm", "om", "rv", "r", "capex"))
    for j in range(NCOL):
        c = C0 + j; L = cn(c); isop = j >= 18; k = j - 17 if isop else None
        E = lambda key: f"{L}{rowi[key]+1}"
        ws.write(rowi["per"], c, (f"A{k}" if isop else f"M{j+1}"), F("h2" if isop else "h"))
        ws.write_formula(rowi["days"], c, (f"=ROUND(365*(DureeMois+{dl})/12,0)+365*{k}" if isop else f"=ROUND(365*{j+1}/12,0)"), F("calc", "0"))
        ws.write_formula(rowi["t"], c, f"={E('days')}/365", F("calc", "0.0000")); ws.write_formula(rowi["date"], c, f"=DateDebut+{E('days')}", F("calc", "dd/mm/yy"))
        if isop:
            ws.write_formula(rowi["rev"], c, f"={pm}*{vm}*INDEX(OpR,{k})", F("calc", "#,##0")); ws.write_formula(rowi["opex"], c, f"={om}*(INDEX(OpF,{k})+{vm}*INDEX(OpV,{k}))", F("calc", "#,##0"))
            ws.write_formula(rowi["ebitda"], c, f"={E('rev')}-{E('opex')}", F("calc", "#,##0", bold=True)); ws.write_formula(rowi["dep"], c, f"={cx}*TxAmort", F("calc", "#,##0"))
            ws.write_formula(rowi["tax"], c, f"=TauxIS*({E('ebitda')}-{E('dep')})", F("calc", "#,##0")); ws.write_formula(rowi["dbfr"], c, f"=BFRpct*{pm}*{vm}*INDEX(OpDR,{k})", F("calc", "#,##0"))
            if k == 10:
                vr = f"{rv}*VRpct*PartBat*{cx}"
                ws.write_formula(rowi["term"], c, f"=BFRpct*{pm}*{vm}*INDEX(OpR,10)+{vr}-TauxIS*({vr}-VNCpct*PartBat*{cx})", F("calc", "#,##0"))
            else: ws.write(rowi["term"], c, 0, F("calc", "#,##0"))
            ws.write(rowi["capexf"], c, 0, F("calc", "#,##0"))
        else:
            for key in ("rev", "opex", "ebitda", "dep", "tax", "dbfr", "term"): ws.write(rowi[key], c, 0, F("calc", "#,##0"))
            ws.write_formula(rowi["capexf"], c, f"=-{cx}*INDEX(Wm,{j+1})", F("calc", "#,##0"))
        ws.write_formula(rowi["fcf"], c, f"={E('ebitda')}-{E('tax')}-{E('dbfr')}+{E('capexf')}+{E('term')}", F("calc", "#,##0", bold=True, bg_color="#EFF6FF"))
        ws.write_formula(rowi["df"], c, f"=(1+{r})^(-{E('t')})", F("calc", "0.0000")); ws.write_formula(rowi["pv"], c, f"={E('fcf')}*{E('df')}", F("calc", "#,##0"))
        ws.write_formula(rowi["cum"], c, f"=SUM(${cn(C0)}{rowi['fcf']+1}:{E('fcf')})", F("calc", "#,##0")); ws.write_formula(rowi["cumpv"], c, f"=SUM(${cn(C0)}{rowi['pv']+1}:{E('pv')})", F("calc", "#,##0"))
    # --- indicateurs
    i0 = h + len(labels) + 1; ws.write(i0, 0, "Indicateurs de rentabilité", F("sec")); [ws.write(i0, c, "", F("sec")) for c in range(1, 8)]
    ra = lambda key, a, b: f"{cn(C0+a)}{rowi[key]+1}:{cn(C0+b)}{rowi[key]+1}"
    allr = lambda key: ra(key, 0, NCOL - 1)
    # lignes d'aide pour délais de récupération (années d'exploitation uniquement)
    hp = i0 + 20
    ws.write(hp, 0, "Aide : cumul net du CAPEX (non actualisé)", F("txt")); ws.write(hp + 1, 0, "Aide : contribution au délai de récupération", F("txt"))
    ws.write(hp + 2, 0, "Aide : cumul net du CAPEX (actualisé)", F("txt")); ws.write(hp + 3, 0, "Aide : contribution au délai actualisé", F("txt"))
    for k in range(1, 11):
        c = C0 + 17 + k; L = cn(c); Lp = cn(c - 1); f_ = f"{L}{rowi['fcf']+1}"; p_ = f"{L}{rowi['pv']+1}"
        prev1 = f"(-{cx})" if k == 1 else f"{Lp}{hp+1}"; prev3 = f"(SUM({ra('pv',0,17)}))" if k == 1 else f"{Lp}{hp+3}"
        ws.write_formula(hp, c, f"={prev1}+{f_}", F("calc", "#,##0")); ws.write_formula(hp + 1, c, f"=IF(AND({prev1}<0,{L}{hp+1}>=0),{k-1}+(-{prev1})/{f_},0)", F("calc", "0.00"))
        ws.write_formula(hp + 2, c, f"={prev3}+{p_}", F("calc", "#,##0")); ws.write_formula(hp + 3, c, f"=IF(AND({prev3}<0,{L}{hp+3}>=0),{k-1}+(-{prev3})/{p_},0)", F("calc", "0.00"))
    op = lambda key: ra(key, 18, 27)
    E4 = lambda key: f"{cn(C0+21)}{rowi[key]+1}"          # année 4
    pbr = f"{cn(C0+18)}{hp+2}:{cn(C0+27)}{hp+2}"; pbdr = f"{cn(C0+18)}{hp+4}:{cn(C0+27)}{hp+4}"
    ind = [("VAN (MAD) – à t0 = démarrage", f"=SUM({allr('pv')})", "#,##0", "npv"), ("TRI (XIRR)", f"=XIRR({allr('fcf')},{allr('date')})", "0.00%", "irr"),
           ("Valeur actuelle du CAPEX", f"=-SUM({ra('pv',0,17)})", "#,##0", "pvcap"), ("Valeur actuelle des flux d'exploitation", f"=SUM({op('pv')})", "#,##0", "pvop"),
           ("Indice de profitabilité IP = VA exploitation / VA CAPEX", "=<pvop>/<pvcap>", "0.000", "pi"),
           ("Délai de récupération (années après mise en service)", f"=IF(SUM({pbr})=0,NA(),SUM({pbr}))", "0.00", "pb"),
           ("Délai de récupération actualisé (années)", f"=IF(SUM({pbdr})=0,NA(),SUM({pbdr}))", "0.00", "pbd"),
           ("ROI total = (Σ FCF d'exploitation − CAPEX) / CAPEX", f"=(SUM({op('fcf')})-{cx})/{cx}", "0.0%", "roi"), ("ROI annuel moyen", "=<roi>/10", "0.0%", "roia"),
           ("ROIC année 4 = NOPAT / capital investi", f"=({E4('ebitda')}-{E4('dep')})*(1-TauxIS)/({cx}+BFRpct*{E4('rev')})", "0.0%", "roic"), ("EBITDA année 4", f"={E4('ebitda')}", "#,##0", "eb4"),
           ("Marge d'EBITDA année 4", f"={E4('ebitda')}/{E4('rev')}", "0.0%", "mg4"),
           ("Seuil de rentabilité d'exploitation (occupation, année 4)", f"={om}*INDEX(OpF,4)/({pm}*INDEX(OpR,4)-{om}*INDEX(OpV,4))*INDEX(Ramp,4)", "0.0%", "be"),
           ("Occupation d'équilibre de la VAN (régime de croisière)", "=-(<n0>)/((<n1>)-(<n0>))*INDEX(Ramp,4)", "0.0%", "bevan"),
           ("Contrôle : VAN forme fermée (SUMPRODUCT) − VAN tableau", "=(<npvc>)-<npv>", "0.00", "chk")]
    n0 = npv_formula(cx, dl, pm, "0", om, r, rv); n1 = npv_formula(cx, dl, pm, "1", om, r, rv); npvc = npv_formula(cx, dl, pm, vm, om, r, rv)
    for k, (l, fo, nf, key) in enumerate(ind): pos[key] = f"$C${i0+2+k}"
    for k, (l, fo, nf, key) in enumerate(ind):
        rr = i0 + 1 + k
        for kk in ("pvop", "pvcap", "roi", "npv"): fo = fo.replace(f"<{kk}>", pos[kk])
        fo = fo.replace("<n0>", n0).replace("<n1>", n1).replace("<npvc>", npvc)
        ws.write(rr, 0, l, F("txt")); ws.write_formula(rr, 2, fo, F("calc", nf, bold=True))
    pos["i0"] = i0; pos["ind_n"] = len(ind)
    return pos


def build_flux(B, R):
    ws = B.sheet("Flux_Tresorerie", "Flux de trésorerie libres et rentabilité – scénario actif", "Construction mensuelle (18 mois) puis 10 années d'exploitation. Flux avant frais financiers (actualisés au WACC : pas de double comptage).", GREEN)
    P = dict(capex="Sc_capex", delay="Sc_delay", prix="Sc_prix", vol="Sc_vol", opex="Sc_opex", rv="Sc_rv", wacc="Sc_wacc", kd="Sc_kd")
    ws.write(2, 0, "Scénario actif :", B.F("lbl")); ws.write_formula(2, 2, "=Scenario", B.F("link", bold=True))
    pos = fin_block(B, ws, 4, P, "Modèle de flux du scénario actif", "Flux_Tresorerie")
    POS["flux"] = pos
    for nm, key in (("VAN_Sel", "npv"), ("TRI_Sel", "irr"), ("IP_Sel", "pi"), ("Payback_Sel", "pb"), ("PaybackAct_Sel", "pbd"), ("ROI_Sel", "roi"), ("ROIC_Sel", "roic"), ("EBITDA4_Sel", "eb4"), ("Marge4_Sel", "mg4"), ("CAPEX_Sel", "capex"), ("BE_Occ_Sel", "be"), ("ChkVAN", "chk")):
        B.name(nm, A("Flux_Tresorerie", int(pos[key].split("$")[-1]) - 1, 2))
    B.name("RowFCF", f"'Flux_Tresorerie'!${cn(C0)}${pos['rows']['fcf']+1}:${cn(C0+NCOL-1)}${pos['rows']['fcf']+1}")
    ws.freeze_panes(pos["h"] + 1, 3)
    return ws


def build_financement(B, R):
    ws = B.sheet("Financement", "Plan de financement, dette, DSCR et TRI actionnaires – scénario actif", "Intérêts intercalaires capitalisés pendant la construction ; 1 an de différé puis annuités constantes ; DSCR = CFADS / service de la dette.", "#14B8A6")
    F = B.F; fx = POS["flux"]; rw = fx["rows"]; ws.set_column(0, 0, 44); ws.set_column(1, 1, 3); ws.set_column(C0, C0 + NCOL - 1, 12.5)
    ws.write(2, 0, "Scénario actif :", F("lbl")); ws.write_formula(2, 2, "=Scenario", F("link", bold=True))
    cx = f"Flux_Tresorerie!{fx['capex']}"; kd = f"Flux_Tresorerie!{fx['kd']}"
    h = 4
    for i, l in enumerate(["Période", "Date", "Tirage de dette", "Intérêts intercalaires", "Solde de dette", "Capital restant dû – début d'année", "Intérêts de l'année", "Remboursement du capital", "Service de la dette",
                           "Capital restant dû – fin d'année", "CFADS = EBITDA − impôt − ΔBFR", "DSCR", "Flux actionnaires (apports − FCF + service de la dette)"]): ws.write(h + i, 0, l, F("lbl" if i in (0, 11, 12) else "txt"))
    R_ = {k: h + i for i, k in enumerate(["per", "date", "draw", "int", "bal", "open", "intr", "princ", "pay", "close", "cfads", "dscr", "eq"])}
    ws.write(h + 15, 0, "Annuité constante (années 2 à N)", F("txt")); ws.write_formula(h + 15, 2, f"=-PMT({kd},DureeDette-1,{cn(C0+17)}{R_['bal']+1})", F("calc", "#,##0", bold=True)); amort = f"$C${h+16}"
    for j in range(NCOL):
        c = C0 + j; L = cn(c); Lp = cn(c - 1); isop = j >= 18; k = j - 17
        ws.write_formula(R_["per"], c, f"=Flux_Tresorerie!{L}{rw['per']+1}", F("h2" if isop else "h")); ws.write_formula(R_["date"], c, f"=Flux_Tresorerie!{L}{rw['date']+1}", F("link", "dd/mm/yy"))
        if not isop:
            ws.write_formula(R_["draw"], c, f"=PartDette*{cx}*INDEX(Wm,{j+1})", F("calc", "#,##0"))
            ws.write_formula(R_["int"], c, ("=0" if j == 0 else f"={Lp}{R_['bal']+1}*{kd}/12"), F("calc", "#,##0"))
            ws.write_formula(R_["bal"], c, (f"={L}{R_['draw']+1}+{L}{R_['int']+1}" if j == 0 else f"={Lp}{R_['bal']+1}+{L}{R_['int']+1}+{L}{R_['draw']+1}"), F("calc", "#,##0", bold=True))
            ws.write_formula(R_["eq"], c, f"=-PartFP*{cx}*INDEX(Wm,{j+1})" + (f"-FraisDossier*PartDette*{cx}" if j == 0 else ""), F("calc", "#,##0", bold=True))
        else:
            ws.write_formula(R_["open"], c, (f"={cn(C0+17)}{R_['bal']+1}" if k == 1 else f"={Lp}{R_['close']+1}"), F("calc", "#,##0"))
            ws.write_formula(R_["intr"], c, f"={L}{R_['open']+1}*{kd}", F("calc", "#,##0")); ws.write_formula(R_["princ"], c, ("=0" if k == 1 else f"={amort}-{L}{R_['intr']+1}"), F("calc", "#,##0"))
            ws.write_formula(R_["pay"], c, f"={L}{R_['intr']+1}+{L}{R_['princ']+1}", F("calc", "#,##0", bold=True)); ws.write_formula(R_["close"], c, f"={L}{R_['open']+1}-{L}{R_['princ']+1}", F("calc", "#,##0"))
            ws.write_formula(R_["cfads"], c, f"=Flux_Tresorerie!{L}{rw['ebitda']+1}-Flux_Tresorerie!{L}{rw['tax']+1}-Flux_Tresorerie!{L}{rw['dbfr']+1}", F("calc", "#,##0"))
            ws.write_formula(R_["dscr"], c, f"={L}{R_['cfads']+1}/{L}{R_['pay']+1}", F("calc", "0.00", bold=True)); ws.write_formula(R_["eq"], c, f"=Flux_Tresorerie!{L}{rw['fcf']+1}-{L}{R_['pay']+1}", F("calc", "#,##0", bold=True))
    c1, c2 = cn(C0 + 18), cn(C0 + 27)
    ws.conditional_format(R_["dscr"], C0 + 18, R_["dscr"], C0 + 27, {"type": "cell", "criteria": "<", "value": "Seuil_DSCR", "format": B.f(bg_color="#FECACA", font_color="#991B1B")})
    s0 = h + 18; ws.write(s0, 0, "Emplois et ressources", F("sec")); [ws.write(s0, c, "", F("sec")) for c in range(1, 6)]
    su = [("Dette à la mise en service (CAPEX financé + intérêts intercalaires)", f"={cn(C0+17)}{R_['bal']+1}", "#,##0", "Dette0"), ("Intérêts intercalaires capitalisés", f"=SUM({cn(C0)}{R_['int']+1}:{cn(C0+17)}{R_['int']+1})", "#,##0", "IDC"),
          ("Frais de dossier bancaire", f"=FraisDossier*PartDette*{cx}", "#,##0", "Frais"), ("Total des emplois = CAPEX + IDC + frais", f"={cx}+C{s0+3}+C{s0+4}", "#,##0", "Emplois"),
          ("Apport en fonds propres = part FP × CAPEX + frais", f"=PartFP*{cx}+C{s0+4}", "#,##0", "FP"), ("Contrôle : dette + fonds propres − emplois", f"=C{s0+2}+C{s0+6}-C{s0+5}", "#,##0.00", "ChkFin"),
          ("DSCR minimum", f"=MIN({c1}{R_['dscr']+1}:{c2}{R_['dscr']+1})", "0.00", "DSCRmin"), ("DSCR moyen", f"=AVERAGE({c1}{R_['dscr']+1}:{c2}{R_['dscr']+1})", "0.00", "DSCRavg"),
          ("TRI des fonds propres (XIRR)", f"=XIRR({cn(C0)}{R_['eq']+1}:{c2}{R_['eq']+1},{cn(C0)}{R_['date']+1}:{c2}{R_['date']+1})", "0.00%", "TRIeq"), ("Covenant DSCR respecté ?", f'=IF(C{s0+8}>=Seuil_DSCR,"OUI","NON")', "@", "CovDSCR")]
    for k, (l, fo, nf, nm) in enumerate(su):
        ws.write(s0 + 1 + k, 0, l, F("txt")); ws.write_formula(s0 + 1 + k, 2, fo, F("calc", nf, bold=True)); B.name(nm, A("Financement", s0 + 1 + k, 2))
    POS["fin_rows"] = R_
    ws.freeze_panes(h + 1, 3)


def build_scenarios(B, R):
    ws = B.sheet("Scenarios", "Trois scénarios financiers complets (pessimiste, central, optimiste)", "Chaque bloc est un modèle complet recalculé en direct à partir des hypothèses ; le tableau de synthèse alimente les tableaux de bord.", ORANGE)
    F = B.F; rr = POS["scn_rows"]; keys = dict(capex="capex_mult", delay="delay_m", prix="price_mult", vol="vol_mult", opex="opex_mult", rv="rv_mult", wacc="wacc_shift", kd="kd_shift")
    # synthèse en haut (lignes 4..14), blocs ensuite
    blocks = {}
    for j, nm in enumerate(["Pessimiste", "Central", "Optimiste"]):
        P = {k: f"Hypotheses!${cn(1+j)}${rr[v]+1}" for k, v in keys.items()}
        blocks[nm] = fin_block(B, ws, 24 + j * 62, P, f"Bloc {j+1} – scénario {nm}", "Scenarios")
    POS["scn_blocks"] = blocks
    hdr = 3
    for j, t in enumerate(["Indicateur", "", "Pessimiste", "Central", "Optimiste"]): ws.write(hdr, j, t, F("h"))
    items = [("VAN (MAD)", "npv", "#,##0"), ("TRI", "irr", "0.00%"), ("WACC appliqué", "r", "0.00%"), ("CAPEX (MAD)", "capex", "#,##0"), ("Indice de profitabilité", "pi", "0.000"), ("Délai de récupération (ans)", "pb", "0.00"),
             ("Délai de récupération actualisé (ans)", "pbd", "0.00"), ("ROI total", "roi", "0.0%"), ("ROIC année 4", "roic", "0.0%"), ("EBITDA année 4 (MAD)", "eb4", "#,##0"), ("Marge d'EBITDA année 4", "mg4", "0.0%"), ("Contrôle VAN forme fermée − tableau", "chk", "0.00")]
    for i, (l, k, nf) in enumerate(items):
        ws.write(hdr + 1 + i, 0, l, F("txt")); ws.write(hdr + 1 + i, 1, "", F("txt"))
        for j, nm in enumerate(["Pessimiste", "Central", "Optimiste"]):
            col = blocks[nm][k]; ws.write_formula(hdr + 1 + i, 2 + j, f"={col}", F("calc", nf, bold=(k == "npv")))
    ws.conditional_format(hdr + 1, 2, hdr + 1, 4, {"type": "cell", "criteria": "<", "value": 0, "format": B.f(font_color="#991B1B", bg_color="#FECACA", bold=True)})
    POS["scn_summary"] = (hdr, {k: hdr + 1 + i for i, (l, k, nf) in enumerate(items)})
    B.name("VAN_Scn", f"'Scenarios'!$C${hdr+2}:$E${hdr+2}"); B.name("TRI_Scn", f"'Scenarios'!$C${hdr+3}:$E${hdr+3}")
    ws.set_column(0, 0, 44)
    ws.write(hdr + 14, 0, "Lecture", F("sec"))
    ws.merge_range(hdr + 15, 0, hdr + 17, 6, "", F("txt"))
    ws.write_formula(hdr + 15, 0, '="Le scénario central dégage une VAN de "&ROUND(D5/1000000,1)&" M MAD (TRI "&ROUND(D6*100,1)&" % contre un WACC de "&ROUND(D7*100,1)&" %) ; le scénario pessimiste conduit à "&ROUND(C5/1000000,1)&" M MAD et l\'optimiste à "&ROUND(E5/1000000,1)&" M MAD : la décision dépend de la maîtrise du prix, du taux d\'occupation et du CAPEX."', F("txt"))
    ws.freeze_panes(4, 1)


def build_sensitivity(B, R):
    ws = B.sheet("Sensibilite", "Sensibilité, stress tests et seuils de rentabilité (forme fermée)", "VAN recalculée par la même formule SUMPRODUCT que le Monte Carlo : toute modification d'hypothèse rafraîchit ces tableaux.", "#EAB308", [46, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14])
    F = B.F; rr = POS["scn_rows"]
    cen = {k: f"Hypotheses!$C${rr[v]+1}" for k, v in dict(capex="capex_mult", delay="delay_m", prix="price_mult", vol="vol_mult", opex="opex_mult", rv="rv_mult", wacc="wacc_shift", kd="kd_shift").items()}
    ws.write(2, 0, "Cas de référence = scénario central", F("note"))
    for i, (l, fo, nf, nm) in enumerate([("CAPEX central", f"=BaseCout*{cen['capex']}", "#,##0", "S_cx"), ("Retard central (mois)", f"={cen['delay']}", "0.0", "S_dl"), ("Prix", f"={cen['prix']}", "0.00", "S_pm"), ("Volume", f"={cen['vol']}", "0.00", "S_vm"),
                                         ("Opex", f"={cen['opex']}", "0.00", "S_om"), ("Valeur résiduelle", f"={cen['rv']}", "0.00", "S_rv"), ("WACC central", f"=WACC0+PartDette*(1-TauxIS)*{cen['kd']}+{cen['wacc']}", "0.00%", "S_r")]):
        ws.write(3 + i, 0, l, F("txt")); ws.write_formula(3 + i, 1, fo, F("calc", nf)); B.name(nm, A("Sensibilite", 3 + i, 1))
    ws.write(10, 0, "VAN centrale (forme fermée)", F("lbl")); ws.write_formula(10, 1, "=" + npv_formula("S_cx", "S_dl", "S_pm", "S_vm", "S_om", "S_r", "S_rv"), F("calc", "#,##0", bold=True)); B.name("S_Base", A("Sensibilite", 10, 1))
    # tornado
    t0 = 13; ws.write(t0 - 1, 0, "1. Tornado : variation de la VAN (MAD)", F("sec"))
    for j, t in enumerate(["Variable", "Hypothèse défavorable", "VAN défavorable", "Hypothèse favorable", "VAN favorable", "Amplitude"]): ws.write(t0, j, t, F("h"))
    cases = [("Prix de vente ±10 %", dict(pm="S_pm*0.9"), dict(pm="S_pm*1.1"), "−10 %", "+10 %"), ("Volume / occupation ±10 %", dict(vm="S_vm*0.9"), dict(vm="S_vm*1.1"), "−10 %", "+10 %"),
             ("Coûts d'exploitation ±10 %", dict(om="S_om*1.1"), dict(om="S_om*0.9"), "+10 %", "−10 %"), ("WACC ±1 point", dict(r="S_r+0.01"), dict(r="S_r-0.01"), "+1 pt", "−1 pt"),
             ("CAPEX ±10 %", dict(cx="S_cx*1.1"), dict(cx="S_cx*0.9"), "+10 %", "−10 %"), ("Valeur résiduelle ±20 %", dict(rv="S_rv*0.8"), dict(rv="S_rv*1.2"), "−20 %", "+20 %"),
             ("Retard de mise en service (+3 / −1 mois)", dict(dl="S_dl+3"), dict(dl="MAX(S_dl-1,0)"), "+3 mois", "−1 mois")]
    base = dict(cx="S_cx", dl="S_dl", pm="S_pm", vm="S_vm", om="S_om", r="S_r", rv="S_rv")
    for i, (n, lo, hi, ll, hl) in enumerate(cases):
        rr_ = t0 + 1 + i; a = dict(base); a.update(lo); b = dict(base); b.update(hi)
        ws.write(rr_, 0, n, F("txt")); ws.write(rr_, 1, ll, F("txt")); ws.write(rr_, 3, hl, F("txt"))
        ws.write_formula(rr_, 2, "=" + npv_formula(a["cx"], a["dl"], a["pm"], a["vm"], a["om"], a["r"], a["rv"]), F("calc", "#,##0")); ws.write_formula(rr_, 4, "=" + npv_formula(b["cx"], b["dl"], b["pm"], b["vm"], b["om"], b["r"], b["rv"]), F("calc", "#,##0"))
        ws.write_formula(rr_, 5, f"=ABS(E{rr_+1}-C{rr_+1})", F("calc", "#,##0", bold=True))
    POS["tornado"] = (t0 + 1, t0 + len(cases))
    # grille prix × volume
    g0 = t0 + len(cases) + 4; ws.write(g0 - 1, 0, "2. Matrice de sensibilité de la VAN (M MAD) : prix (colonnes) × occupation (lignes)", F("sec"))
    prices = [0.9, 0.94, 0.97, 1.0, 1.03, 1.06, 1.1]; vols = [0.8, 0.84, 0.9, 0.96, 1.0, 1.04, 1.1]
    ws.write(g0, 0, "Occupation en régime de croisière ↓ / Prix →", F("h"))
    for j, p in enumerate(prices): ws.write(g0, 1 + j, p, F("inp", "0.00"))
    for i, v in enumerate(vols):
        ws.write(g0 + 1 + i, 0, v, F("inp", '0.00" × vol."'))
        for j in range(len(prices)):
            ws.write_formula(g0 + 1 + i, 1 + j, "=(" + npv_formula("S_cx", "S_dl", f"{cn(1+j)}${g0+1}", f"$A{g0+2+i}", "S_om", "S_r", "S_rv") + ")/1000000", F("calc", "0.0"))
    ws.conditional_format(g0 + 1, 1, g0 + len(vols), len(prices), {"type": "3_color_scale", "min_color": "#F87171", "mid_color": "#FDE68A", "max_color": "#34D399", "mid_type": "num", "mid_value": 0})
    POS["grid"] = (g0, len(vols), len(prices))
    # VAN vs taux
    n0 = g0 + len(vols) + 4; ws.write(n0 - 1, 0, "3. Profil de VAN en fonction du taux d'actualisation", F("sec")); ws.write(n0, 0, "Taux", F("h")); ws.write(n0, 1, "VAN (M MAD)", F("h"))
    for i, rt in enumerate(np.arange(0.04, 0.1601, 0.01)):
        ws.write(n0 + 1 + i, 0, float(round(rt, 4)), F("inp", "0.0%")); ws.write_formula(n0 + 1 + i, 1, "=(" + npv_formula("S_cx", "S_dl", "S_pm", "S_vm", "S_om", f"$A{n0+2+i}", "S_rv") + ")/1000000", F("calc", "0.00"))
    POS["npv_rate"] = (n0 + 1, n0 + 13)
    # stress tests
    s0 = n0 + 17; ws.write(s0 - 1, 0, "4. Stress tests (VAN en MAD)", F("sec"))
    for j, t in enumerate(["Scénario de stress", "CAPEX", "Retard (mois)", "Volume ×", "Prix ×", "Opex ×", "WACC", "Val. rés. ×", "VAN (MAD)"]): ws.write(s0, j, t, F("h"))
    stress = [("Choc de coût matière +25 % sur 30 % du GO+SO", f"=S_cx+0.25*{MATERIAL_EXPOSURE}*(PMB*(PartGO+PartSO))", "=S_dl", 1, 1, 1, "=S_r", 1),
              ("Retard de 6 mois + surcoût de prolongation", "=S_cx+6*CoutRetardMois", "=S_dl+6", 1, 1, 1, "=S_r", 1), ("Récession logistique : volume −15 %, prix −5 %", "=S_cx", "=S_dl", 0.85, 0.95, 1, "=S_r", 1),
              ("Choc de taux : WACC + 2 points", "=S_cx", "=S_dl", 1, 1, 1, "=S_r+0.02", 1), ("Scénario combiné sévère", "=S_cx*1.12", "=5", 0.88, 0.95, 1.08, "=S_r+0.015", 0.85)]
    for i, (n, cx, dl, vm, pm, om, r, rv) in enumerate(stress):
        e = s0 + 2 + i; ws.write(s0 + 1 + i, 0, n, F("txt")); ws.write_formula(s0 + 1 + i, 1, cx, F("calc", "#,##0")); ws.write_formula(s0 + 1 + i, 2, dl, F("calc", "0.0"))
        ws.write(s0 + 1 + i, 3, vm, F("inp", "0.00")); ws.write(s0 + 1 + i, 4, pm, F("inp", "0.00")); ws.write(s0 + 1 + i, 5, om, F("inp", "0.00")); ws.write_formula(s0 + 1 + i, 6, r, F("calc", "0.00%")); ws.write(s0 + 1 + i, 7, rv, F("inp", "0.00"))
        ws.write_formula(s0 + 1 + i, 8, "=" + npv_formula(f"B{e}", f"C{e}", f"E{e}", f"D{e}", f"F{e}", f"G{e}", f"H{e}"), F("calc", "#,##0", bold=True))
    POS["stress"] = (s0 + 1, s0 + len(stress))
    ws.conditional_format(s0 + 1, 8, s0 + len(stress), 8, {"type": "cell", "criteria": "<", "value": 0, "format": B.f(font_color="#991B1B", bg_color="#FECACA")})
    # seuils (VAN affine en prix, volume, opex, CAPEX)
    q0 = s0 + len(stress) + 4; ws.write(q0 - 1, 0, "5. Reverse stress test : valeur qui annule la VAN (VAN affine → solution exacte)", F("sec"))
    for j, t in enumerate(["Variable", "VAN(0)", "VAN(1)", "Valeur critique", "Variation vs cas central", "Lecture"]): ws.write(q0, j, t, F("h"))
    aff = [("Multiplicateur de prix", "pm"), ("Multiplicateur de volume / occupation", "vm"), ("Multiplicateur de coûts d'exploitation", "om")]
    for i, (n, key) in enumerate(aff):
        rr_ = q0 + 1 + i; a0 = dict(base); a0[key] = "0"; a1 = dict(base); a1[key] = "1"
        ws.write(rr_, 0, n, F("txt")); ws.write_formula(rr_, 1, "=" + npv_formula(a0["cx"], a0["dl"], a0["pm"], a0["vm"], a0["om"], a0["r"], a0["rv"]), F("calc", "#,##0")); ws.write_formula(rr_, 2, "=" + npv_formula(a1["cx"], a1["dl"], a1["pm"], a1["vm"], a1["om"], a1["r"], a1["rv"]), F("calc", "#,##0"))
        ws.write_formula(rr_, 3, f"=-B{rr_+1}/(C{rr_+1}-B{rr_+1})", F("calc", "0.0000", bold=True)); ws.write_formula(rr_, 4, f"=D{rr_+1}/{ 'S_' + key }-1", F("calc", "0.0%"))
    rr_ = q0 + 4; ws.write(rr_, 0, "CAPEX (MAD)", F("txt"))
    a0 = dict(base); a0["cx"] = "0"; a1 = dict(base); a1["cx"] = "1e8"
    ws.write_formula(rr_, 1, "=" + npv_formula("0", a0["dl"], a0["pm"], a0["vm"], a0["om"], a0["r"], a0["rv"]), F("calc", "#,##0")); ws.write_formula(rr_, 2, "=" + npv_formula("100000000", a1["dl"], a1["pm"], a1["vm"], a1["om"], a1["r"], a1["rv"]), F("calc", "#,##0"))
    ws.write_formula(rr_, 3, f"=-B{rr_+1}*100000000/(C{rr_+1}-B{rr_+1})", F("calc", "#,##0", bold=True)); ws.write_formula(rr_, 4, f"=D{rr_+1}/S_cx-1", F("calc", "0.0%"))
    rr_ = q0 + 5; ws.write(rr_, 0, "Taux d'actualisation = TRI du scénario central", F("txt")); ws.write_formula(rr_, 3, f"=Scenarios!D{POS['scn_summary'][1]['irr']+1}", F("link", "0.00%", bold=True)); ws.write_formula(rr_, 4, "=D%d-S_r" % (rr_ + 1), F("calc", "0.00%"))
    ws.write(q0 + 1, 5, "Prix minimal supportable", F("note")); ws.write(q0 + 2, 5, "Occupation minimale = valeur × 90 %", F("note")); ws.write(q0 + 3, 5, "Plafond de dérive des coûts d'exploitation", F("note")); ws.write(q0 + 4, 5, "CAPEX maximal supportable", F("note")); ws.write(q0 + 5, 5, "WACC maximal supportable", F("note"))
    POS["reverse"] = q0 + 1
    # délais
    d0 = q0 + 9; ws.write(d0 - 1, 0, "6. VAN selon le retard de mise en service", F("sec")); ws.write(d0, 0, "Retard (mois)", F("h")); ws.write(d0, 1, "VAN (M MAD)", F("h"))
    for i, d in enumerate(range(0, 25, 2)):
        ws.write(d0 + 1 + i, 0, d, F("inp", "0")); ws.write_formula(d0 + 1 + i, 1, "=(" + npv_formula("S_cx", f"$A{d0+2+i}", "S_pm", "S_vm", "S_om", "S_r", "S_rv") + ")/1000000", F("calc", "0.00"))
    POS["delay_tbl"] = (d0 + 1, d0 + 13)


def build_mc(B, R):
    import os as _os
    mc = R["mc_df"].head(int(_os.environ.get("XL_MC_ROWS", len(R["mc_df"])))); n = len(mc)
    ws = B.sheet("Monte_Carlo", f"Simulation de Monte Carlo ({n:,} tirages, graine {PROJECT['seed']})".replace(",", " "), "Tirages corrélés (copule gaussienne) générés par le modèle Python et figés ici ; la VAN de chaque ligne est recalculée par formule Excel. Source des tirages : models/montecarlo.py.", "#8B5CF6",
                 [8, 15, 11, 9, 9, 9, 9, 11, 15, 15, 3, 44, 16, 14])
    F = B.F; h = 4
    for j, t in enumerate(["N°", "Coût final (MAD)", "Retard (mois)", "Prix ×", "Volume ×", "Opex ×", "Val. rés. ×", "Δ WACC", "VAN Excel (MAD)", "VAN Python (MAD)"]): ws.write(h, j, t, F("h"))
    fmts = [B.f(num_format="#,##0"), B.f(num_format="0.00"), B.f(num_format="0.000"), B.f(num_format="0.000"), B.f(num_format="0.000"), B.f(num_format="0.000"), B.f(num_format="0.0000%")]
    cols = ["final_cost", "delay_months", "price", "vol", "opex", "rv", "dwacc"]
    vals = mc[cols + ["npv"]].values
    f_npv = B.f(num_format="#,##0", font_color="#1D4ED8"); f_py = B.f(num_format="#,##0", font_color="#64748B")
    for i in range(n):
        rr = h + 1 + i; e = rr + 1
        ws.write_number(rr, 0, i + 1)
        for j in range(7): ws.write_number(rr, 1 + j, float(vals[i, j]), fmts[j])
        ws.write_formula(rr, 8, "=" + npv_formula(f"B{e}", f"C{e}", f"D{e}", f"E{e}", f"F{e}", f"(WACC0+H{e})", f"G{e}"), f_npv)
        ws.write_number(rr, 9, float(vals[i, 7]), f_py)
    a, b = h + 2, h + 1 + n
    rngN, rngC, rngD = f"$I${a}:$I${b}", f"$B${a}:$B${b}", f"$C${a}:$C${b}"
    ws.write(3, 11, "Statistiques (calculées sur les colonnes à gauche)", F("sec"))
    st = [("Nombre de tirages", f"=COUNT({rngN})", "#,##0", "MC_n"), ("VAN moyenne (MAD)", f"=AVERAGE({rngN})", "#,##0", "MC_mean"), ("Écart-type de la VAN", f"=STDEV.S({rngN})", "#,##0", "MC_sd"),
          ("VAN P5", f"=PERCENTILE.INC({rngN},0.05)", "#,##0", "MC_p5"), ("VAN P10", f"=PERCENTILE.INC({rngN},0.1)", "#,##0", "MC_p10"), ("VAN P50 (médiane)", f"=PERCENTILE.INC({rngN},0.5)", "#,##0", "MC_p50"),
          ("VAN P80", f"=PERCENTILE.INC({rngN},0.8)", "#,##0", "MC_p80"), ("VAN P90", f"=PERCENTILE.INC({rngN},0.9)", "#,##0", "MC_p90"), ("VAN P95", f"=PERCENTILE.INC({rngN},0.95)", "#,##0", "MC_p95"),
          ("Probabilité de VAN négative", f'=COUNTIF({rngN},"<0")/MC_n', "0.0%", "MC_pneg"), ("Valeur à risque : VAN P5 − VAN moyenne", "=MC_p5-MC_mean", "#,##0", "MC_var"),
          ("Coût final moyen (MAD)", f"=AVERAGE({rngC})", "#,##0", "MC_cmean"), ("Coût final P50", f"=PERCENTILE.INC({rngC},0.5)", "#,##0", "MC_c50"), ("Coût final P80", f"=PERCENTILE.INC({rngC},0.8)", "#,##0", "MC_c80"),
          ("Coût final P90", f"=PERCENTILE.INC({rngC},0.9)", "#,##0", "MC_c90"), ("P(coût final > BAC)", f'=COUNTIF({rngC},">"&PMB)/MC_n', "0.0%", "MC_pbac"), ("P(coût final > baseline avec contingence)", f'=COUNTIF({rngC},">"&BaseCout)/MC_n', "0.0%", "MC_pbase"),
          ("P(coût final > enveloppe de financement)", f'=COUNTIF({rngC},">"&Enveloppe)/MC_n', "0.0%", "MC_pfund"), ("Retard moyen (mois)", f"=AVERAGE({rngD})", "0.00", "MC_dmean"), ("P(retard > 3 mois)", f'=COUNTIF({rngD},">3")/MC_n', "0.0%", "MC_pd3"),
          ("Contingence recommandée P80 = max(P80 − BAC ; 0)", "=MAX(MC_c80-PMB,0)", "#,##0", "MC_cont80"), ("Contingence recommandée P90", "=MAX(MC_c90-PMB,0)", "#,##0", "MC_cont90"),
          ("Contrôle : écart max |VAN Excel − VAN Python| (MAD)", f"=SUMPRODUCT(MAX(ABS({rngN}-$J${a}:$J${b})))", "0.0000", "MC_chk")]
    for i, (l, fo, nf, nm) in enumerate(st):
        ws.write(4 + i, 11, l, F("txt")); ws.write_formula(4 + i, 12, fo, F("calc", nf, bold=True)); B.name(nm, A("Monte_Carlo", 4 + i, 12))
    # histogramme
    h0 = 4 + len(st) + 3; ws.write(h0 - 1, 11, "Histogramme de la VAN (M MAD)", F("sec")); ws.write(h0, 11, "Borne inférieure (M MAD)", F("h")); ws.write(h0, 12, "Effectif", F("h")); ws.write(h0, 13, "Fréquence cumulée", F("h"))
    edges = list(np.arange(-30, 45.01, 2.5))
    for i, lo in enumerate(edges):
        e_ = h0 + 2 + i; ws.write(h0 + 1 + i, 11, float(lo), F("inp", "0.0"))
        ws.write_formula(h0 + 1 + i, 12, (f'=COUNTIFS({rngN},">="&L{e_}*1000000,{rngN},"<"&L{e_+1}*1000000)' if i < len(edges) - 1 else f'=COUNTIF({rngN},">="&L{e_}*1000000)') if i > 0 else f'=COUNTIFS({rngN},"<"&L{e_+1}*1000000)', F("calc", "0"))
        ws.write_formula(h0 + 1 + i, 13, f"=SUM($M${h0+2}:M{e_})/MC_n", F("calc", "0.0%"))
    POS["mc_hist"] = (h0 + 1, h0 + len(edges)); POS["mc_a"] = (a, b)
    ws.freeze_panes(h + 1, 1)
    return ws
