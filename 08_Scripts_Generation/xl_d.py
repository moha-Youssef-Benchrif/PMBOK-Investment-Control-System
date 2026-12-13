"""Feuilles Excel D : alertes à règles, KPI (avec sparklines) et quatre tableaux de bord natifs."""
from xl_core import *
from xl_a import POS, FIRST, N
from models.config import *
from models import rules as RL

AL0 = 5                      # première ligne (0-based) du tableau d'alertes
NA = len(RL.RULES)
THR_LINK = {"AL01": ("Seuil_CPI_att", "Seuil_CPI_crit"), "AL02": ("Seuil_SPI_att", "Seuil_SPI_crit"), "AL03": ("Seuil_EAC_att", "Seuil_EAC_crit"), "AL04": ("Seuil_Cont", None), "AL10": (None, "Seuil_DSCR")}
STATUS_FMT = {"CRITIQUE": dict(bg_color="#FECACA", font_color="#991B1B", bold=True), "ATTENTION": dict(bg_color="#FEF3C7", font_color="#92400E", bold=True), "OK": dict(bg_color="#D1FAE5", font_color="#065F46", bold=True)}


def _status_cf(B, ws, r1, c1, r2, c2):
    for k, d in STATUS_FMT.items(): ws.conditional_format(r1, c1, r2, c2, {"type": "cell", "criteria": "==", "value": f'"{k}"', "format": B.f(**d)})


def build_alerts(B, R):
    ws = B.sheet("Alertes", "Alertes et recommandations à règles déterministes", "Aucune IA générative : chaque règle compare un indicateur à deux seuils (modifiables, cellules jaunes). Les liens verts reprennent les seuils de la feuille Hypotheses.", RED,
                 [7, 16, 50, 13, 8, 12, 12, 13, 70, 9])
    F = B.F; h = AL0 - 1
    for j, t in enumerate(["Id", "Domaine PMBOK", "Indicateur", "Valeur", "Sens", "Seuil attention", "Seuil critique", "Statut", "Recommandation (si statut ≠ OK)", "Clé tri"]): ws.write(h, j, t, F("h"))
    ws.set_row(h, 30)
    a1, a2 = AL0 + 1, AL0 + NA
    for i, (rid, dom, lab, mode, w, c, fmt, xl, reco) in enumerate(RL.RULES):
        rr = AL0 + i; e = rr + 1
        ws.write(rr, 0, rid, F("txt")); ws.write(rr, 1, dom, F("txt")); ws.write(rr, 2, lab, F("txt")); ws.write_formula(rr, 3, "=" + xl, F("link", fmt, bold=True)); ws.write(rr, 4, "< (bas)" if mode == "lower" else "> (haut)", F("txt"))
        tl = THR_LINK.get(rid, (None, None))
        for col, (val, nm) in zip((5, 6), ((w, tl[0]), (c, tl[1]))):
            if nm: ws.write_formula(rr, col, "=" + nm, F("link", fmt))
            else: ws.write(rr, col, val, F("inp", fmt))
        ws.write_formula(rr, 7, f'=IF(E{e}="< (bas)",IF(D{e}<G{e},"CRITIQUE",IF(D{e}<F{e},"ATTENTION","OK")),IF(D{e}>G{e},"CRITIQUE",IF(D{e}>F{e},"ATTENTION","OK")))', F("calc", bold=True, align="center"))
        ws.write_formula(rr, 8, f'=IF(H{e}="OK","Aucune action : indicateur dans la cible.","{reco}")', F("txt"))
        ws.write_formula(rr, 9, f'=IF(H{e}="CRITIQUE",1,IF(H{e}="ATTENTION",2,3))*100+{i+1}', F("calc", "0"))
        ws.set_row(rr, 30)
    _status_cf(B, ws, AL0, 7, AL0 + NA - 1, 7)
    t = AL0 + NA + 1
    for i, (l, k, nm) in enumerate([("Alertes critiques", "CRITIQUE", "N_AlertCrit"), ("Alertes d'attention", "ATTENTION", "N_AlertWarn"), ("Indicateurs dans la cible", "OK", "N_AlertOK")]):
        ws.write(t + i, 2, l, F("lbl")); ws.write_formula(t + i, 3, f'=COUNTIF($H${a1}:$H${a2},"{k}")', F("calc", "0", bold=True)); B.name(nm, A("Alertes", t + i, 3))
    ws.write(t + 4, 2, "Note : les valeurs financières suivent le scénario actif (Accueil) ; les seuils de santé du projet (CPI, SPI, EAC) sont ceux de la feuille Hypotheses.", F("note"))
    ws.freeze_panes(AL0, 3); ws.autofilter(h, 0, AL0 + NA - 1, 9)
    POS["alerts"] = (a1, a2)


def build_kpi(B, R):
    ws = B.sheet("KPI", "Indicateurs de performance par domaine PMBOK®", "Valeur en direct, cible, statut (lié aux règles de la feuille Alertes) et tendance mensuelle (sparklines).", "#8B5CF6", [18, 46, 16, 12, 28, 14, 18])
    F = B.F; h = 3
    for j, t in enumerate(["Domaine", "Indicateur", "Valeur", "Unité", "Cible / seuil", "Statut", "Tendance (mois 0 à 18)"]): ws.write(h, j, t, F("h"))
    cr = POS["curve_rows"]; sp = lambda col: f"'EVM_Mensuel'!{col}{cr[0]+1}:{col}{cr[1]+1}"
    K = [("Intégration", "Contingence absorbée par les changements", "=Chg_PctCont", "0.0%", "%", "< 30 %", "AL17", None),
         ("Périmètre", "Exigences rattachées à un lot du WBS", "=N_ExigTracees", "0", "exig.", "égal au nombre d'exigences", None, None),
         ("Échéancier", "Durée baseline (CPM)", "=T_Base", "0.0", "semaines", "78 semaines", None, None), ("Échéancier", "Fin prévisionnelle", "=T_Prev", "0.0", "semaines", "≤ 78", "AL05", None),
         ("Échéancier", "SPI", "=EV_SPI", "0.00", "ratio", "≥ 0,95", "AL02", "AC"), ("Échéancier", "P(fin ≤ 78 sem.) – PERT", "=PERT_p78", "0.0%", "%", "≥ 50 %", "AL06", None),
         ("Coûts", "CPI", "=EV_CPI", "0.00", "ratio", "≥ 0,95", "AL01", "AB"), ("Coûts", "EAC ascendant (retenu)", "=EAC_bu", "#,##0", "MAD", "≤ baseline (88 M)", "AL03", None),
         ("Coûts", "TCPI sur BAC", "=TCPI_BAC", "0.00", "ratio", "≤ 1,05", "AL07", None), ("Coûts", "Contingence consommée", "=Cont_Util/Contingence", "0.0%", "%", "< 60 %", "AL04", None),
         ("Coûts", "PV cumulée (M MAD)", "=EV_PV/1000000", "0.0", "M MAD", "", None, "Y"), ("Coûts", "EV cumulée (M MAD)", "=EV_EV/1000000", "0.0", "M MAD", "", None, "Z"), ("Coûts", "AC cumulé (M MAD)", "=EV_AC/1000000", "0.0", "M MAD", "", None, "AA"),
         ("Qualité", "Conformité au premier contrôle", "=TauxConf", "0.0%", "%", "≥ 95 %", "AL14", None), ("Qualité", "Cpk de la résistance du béton", "=Cpk", "0.00", "ratio", "≥ 1,33", "AL15", None),
         ("Qualité", "Coût de non-qualité / AC", "=COQ_NC_pct", "0.0%", "%", "< 3 %", "AL18", None),
         ("Risques", "EMV résiduelle", "=EMV_Res", "#,##0", "MAD", "≤ contingence restante", "AL09", None), ("Risques", "Risques résiduels critiques", "=N_RisqCritRes", "0", "nb", "0", "AL08", None),
         ("Risques", "P(VAN < 0) – Monte Carlo", "=MC_pneg", "0.0%", "%", "< 30 %", "AL12", None), ("Risques", "P(coût > baseline) – Monte Carlo", "=MC_pbase", "0.0%", "%", "< 20 %", "AL13", None),
         ("Parties prenantes", "Écart moyen d'engagement", "=EcartEngagement", "0.00", "niveaux", "< 0,8", "AL16", None),
         ("Achats", "Offre recommandée (scoring)", "=AO_Gagnant", "@", "", "rang 1", None, None),
         ("Finance", "VAN (scénario actif)", "=VAN_Sel", "#,##0", "MAD", "> 0", "AL11", None), ("Finance", "TRI", "=TRI_Sel", "0.00%", "%", "> WACC", None, None), ("Finance", "WACC appliqué", "=WACC_Sel", "0.00%", "%", "", None, None),
         ("Finance", "DSCR minimal", "=DSCRmin", "0.00", "ratio", "≥ 1,20", "AL10", None)]
    a1, a2 = POS["alerts"]
    for i, (dom, lab, fo, nf, unit, tgt, rid, spk) in enumerate(K):
        rr = h + 1 + i
        ws.write(rr, 0, dom, F("txt")); ws.write(rr, 1, lab, F("txt")); ws.write_formula(rr, 2, fo, F("link", nf, bold=True)); ws.write(rr, 3, unit, F("txt")); ws.write(rr, 4, tgt, F("txt"))
        if rid: ws.write_formula(rr, 5, f'=INDEX(Alertes!$H${a1}:$H${a2},MATCH("{rid}",Alertes!$A${a1}:$A${a2},0))', F("calc", bold=True, align="center"))
        else: ws.write(rr, 5, "—", F("txt", align="center"))
        ws.write(rr, 6, "", F("txt"))
        if spk: ws.add_sparkline(rr, 6, {"range": sp(spk), "type": "line", "markers": True, "high_point": False, "series_color": BLUE, "negative_points": False, "show_hidden": False})
        ws.set_row(rr, 20)
    _status_cf(B, ws, h + 1, 5, h + len(K), 5)
    ws.freeze_panes(h + 1, 2); ws.autofilter(h, 0, h + len(K), 6)


def _chart(B, kind, title, series, size=(520, 300), sub=None, xname=None, yname=None, legend="bottom", yfmt=None):
    ch = B.wb.add_chart({"type": kind, **({"subtype": sub} if sub else {})})
    for s in series: ch.add_series(s)
    ch.set_title({"name": title, "name_font": {"size": 11, "bold": True, "color": NAVY}})
    ch.set_x_axis({"name": xname or "", "num_font": {"size": 8}, "major_gridlines": {"visible": False}}); ya = {"name": yname or "", "num_font": {"size": 8}, "major_gridlines": {"visible": True, "line": {"color": "#E2E8F0"}}}
    if yfmt: ya["num_format"] = yfmt
    ch.set_y_axis(ya)
    if legend: ch.set_legend({"position": legend, "font": {"size": 8}})
    else: ch.set_legend({"none": True})
    ch.set_size({"width": size[0], "height": size[1]}); ch.set_chartarea({"border": {"color": "#CBD5E1"}})
    return ch


def _cards(B, ws, r0, items, per_row=6):
    F = B.F
    for i, (lab, fo, nf) in enumerate(items):
        rr = r0 + (i // per_row) * 3; c = (i % per_row) * 2
        ws.merge_range(rr, c, rr, c + 1, "", F("kpi", nf)); ws.write_formula(rr, c, fo, F("kpi", nf)); ws.merge_range(rr + 1, c, rr + 1, c + 1, lab, F("kpil")); ws.set_row(rr, 36)


def build_dash_exec(B, R):
    ws = B.sheet("Dash_Executif", "Tableau de bord exécutif", "Vue CODIR : performance, prévisions, exposition et alertes – pilotée par le scénario choisi sur l'Accueil.", NAVY, [12] * 16)
    F = B.F
    ws.write(2, 0, "Scénario actif :", F("lbl")); ws.write_formula(2, 2, "=Scenario", F("link", bold=True)); ws.write(2, 4, "Mois d'état :", F("lbl")); ws.write_formula(2, 6, "=MoisEtat", F("link", "0", bold=True))
    _cards(B, ws, 4, [("VAN (M MAD)", "=VAN_Sel/1000000", "0.0"), ("TRI", "=TRI_Sel", "0.0%"), ("WACC", "=WACC_Sel", "0.0%"), ("CPI", "=EV_CPI", "0.00"), ("SPI", "=EV_SPI", "0.00"), ("EAC retenu (M MAD)", "=EAC_bu/1000000", "0.0"),
                      ("P(VAN < 0)", "=MC_pneg", "0%"), ("DSCR minimal", "=DSCRmin", "0.00"), ("Retard prévu (sem.)", "=Retard_Prev", "0.0"), ("Contingence restante (M MAD)", "=Cont_Rest/1000000", "0.0"), ("Alertes critiques", "=N_AlertCrit", "0"), ("Alertes d'attention", "=N_AlertWarn", "0")])
    ws.merge_range(10, 0, 11, 11, "", F("txt"))
    ws.write_formula(10, 0, '="Lecture : au mois "&MoisEtat&", CPI = "&ROUND(EV_CPI,2)&" et SPI = "&ROUND(EV_SPI,2)&" ; l\'EAC ascendant atteint "&ROUND(EAC_bu/1000000,1)&" M MAD ("&ROUND(EAC_sur_BAC*100,1)&" % au-dessus du BAC) et la fin est prévue en semaine "&ROUND(T_Prev,0)&" contre "&ROUND(T_Base,0)&" prévue ; VAN du scénario "&Scenario&" : "&ROUND(VAN_Sel/1000000,1)&" M MAD (TRI "&ROUND(TRI_Sel*100,1)&" %)."', F("txt", font_size=10))
    cr = POS["curve_rows"]; rg = lambda c: f"='EVM_Mensuel'!${c}${cr[0]+1}:${c}${cr[1]+1}"
    ch = _chart(B, "line", "Courbes en S : PV, EV, AC (M MAD)", [dict(name="PV (valeur planifiée)", categories=rg("X"), values=rg("Y"), line={"color": BLUE, "width": 2.25}), dict(name="EV (valeur acquise)", categories=rg("X"), values=rg("Z"), line={"color": GREEN, "width": 2.25}),
                                                         dict(name="AC (coût réel)", categories=rg("X"), values=rg("AA"), line={"color": RED, "width": 2.25})], xname="Mois", size=(560, 300))
    ws.insert_chart(13, 0, ch)
    sm = POS["scn_summary"]; r_npv = sm[1]["npv"] + 1
    ch2 = _chart(B, "column", "VAN par scénario (MAD)", [dict(name="VAN", categories="='Scenarios'!$C$4:$E$4", values=f"='Scenarios'!$C${r_npv}:$E${r_npv}", fill={"color": BLUE}, invert_if_negative=True, invert_if_negative_color=RED, data_labels={"value": True, "num_format": '#,##0.0,,"M"', "font": {"size": 8}})],
                 legend=None, size=(460, 300), yfmt='#,##0,,"M"')
    ws.insert_chart(13, 8, ch2)
    t0 = 30; ws.write(t0 - 1, 0, "Alertes les plus graves (tri automatique)", F("sec")); [ws.write(t0 - 1, c, "", F("sec")) for c in range(1, 13)]
    for j, (t, c0, c1) in enumerate([("Id", 0, 0), ("Statut", 1, 2), ("Indicateur", 3, 8), ("Recommandation", 9, 15)]):
        (ws.merge_range(t0, c0, t0, c1, t, F("h")) if c1 > c0 else ws.write(t0, c0, t, F("h")))
    a1, a2 = POS["alerts"]
    for k in range(1, 7):
        rr = t0 + k; m = f"MATCH(SMALL(Alertes!$J${a1}:$J${a2},{k}),Alertes!$J${a1}:$J${a2},0)"
        ws.write_formula(rr, 0, f"=INDEX(Alertes!$A${a1}:$A${a2},{m})", F("calc")); ws.merge_range(rr, 1, rr, 2, "", F("calc", align="center")); ws.write_formula(rr, 1, f"=INDEX(Alertes!$H${a1}:$H${a2},{m})", F("calc", bold=True, align="center"))
        ws.merge_range(rr, 3, rr, 8, "", F("txt")); ws.write_formula(rr, 3, f"=INDEX(Alertes!$C${a1}:$C${a2},{m})", F("txt")); ws.merge_range(rr, 9, rr, 15, "", F("txt", font_size=9)); ws.write_formula(rr, 9, f"=INDEX(Alertes!$I${a1}:$I${a2},{m})", F("txt", font_size=9)); ws.set_row(rr, 38)
    _status_cf(B, ws, t0 + 1, 1, t0 + 6, 2)
    ws.write(t0 + 8, 0, "Offre recommandée (XLOOKUP, Microsoft 365) :", F("lbl")); e1, e2 = POS["ao"]
    ws.write_formula(t0 + 8, 5, f"=XLOOKUP(1,Approvisionnements!$T${e1}:$T${e2},Approvisionnements!$A${e1}:$A${e2},\"n/d\")", F("link", bold=True)); ws.write(t0 + 8, 8, "(équivalent INDEX/MATCH : feuille Approvisionnements)", F("note"))


def build_dash_fin(B, R):
    ws = B.sheet("Dash_Financier", "Tableau de bord financier", "Rentabilité, financement, sensibilité et incertitude (Monte Carlo) – recalculés à chaque changement d'hypothèse.", GREEN, [12] * 18)
    F = B.F; sm = POS["scn_summary"]; hdr = sm[0]
    for j, t in enumerate(["Indicateur", "", "", "Pessimiste", "Central", "Optimiste"]):
        if j == 0: ws.merge_range(3, 0, 3, 2, "Indicateur", F("h"))
        elif j >= 3: ws.write(3, j, t, F("h"))
    keys = [("VAN (MAD)", "npv", "#,##0"), ("TRI", "irr", "0.00%"), ("WACC appliqué", "r", "0.00%"), ("CAPEX (MAD)", "capex", "#,##0"), ("Indice de profitabilité", "pi", "0.000"), ("Délai de récupération (ans)", "pb", "0.00"), ("Délai actualisé (ans)", "pbd", "0.00"), ("ROI total", "roi", "0.0%"), ("ROIC année 4", "roic", "0.0%")]
    for i, (l, k, nf) in enumerate(keys):
        rr = 4 + i; ws.merge_range(rr, 0, rr, 2, l, F("txt"))
        for j, col in enumerate("CDE"): ws.write_formula(rr, 3 + j, f'=IFERROR(Scenarios!{col}{sm[1][k]+1},"non atteint")', F("link", nf, bold=(k == "npv")))
    ws.conditional_format(4, 3, 4, 5, {"type": "cell", "criteria": "<", "value": 0, "format": B.f(font_color="#991B1B", bg_color="#FECACA", bold=True)})
    ws.merge_range(4, 7, 12, 17, "", F("txt")); ws.write_formula(4, 7, '="Scénario actif : "&Scenario&" – VAN "&ROUND(VAN_Sel/1000000,1)&" M MAD ; TRI "&ROUND(TRI_Sel*100,2)&" % ; IP "&ROUND(IP_Sel,2)&" ; récupération "&ROUND(Payback_Sel,1)&" ans (actualisée : "&ROUND(PaybackAct_Sel,1)&" ans). DSCR minimal "&ROUND(DSCRmin,2)&" ; TRI actionnaires "&ROUND(TRIeq*100,1)&" %. Probabilité de VAN négative (Monte Carlo conditionné) : "&ROUND(MC_pneg*100,0)&" % ; VAN P10 "&ROUND(MC_p10/1000000,1)&" M MAD, P90 "&ROUND(MC_p90/1000000,1)&" M MAD."', F("txt", font_size=10))
    fx = POS["flux"]["rows"]; per = f"='Flux_Tresorerie'!${cn(2)}${fx['per']+1}:${cn(29)}${fx['per']+1}"; cum = f"='Flux_Tresorerie'!${cn(2)}${fx['cum']+1}:${cn(29)}${fx['cum']+1}"; cumpv = f"='Flux_Tresorerie'!${cn(2)}${fx['cumpv']+1}:${cn(29)}${fx['cumpv']+1}"
    r0 = 15
    ws.insert_chart(r0, 0, _chart(B, "line", "Flux cumulés (MAD) – scénario actif", [dict(name="Cumul des FCF", categories=per, values=cum, line={"color": BLUE, "width": 2.25}), dict(name="Cumul actualisé", categories=per, values=cumpv, line={"color": ORANGE, "width": 2.25, "dash_type": "dash"})], size=(560, 300), yfmt='#,##0,,"M"', xname="Période (mois puis années)"))
    n1, n2 = POS["npv_rate"]
    chn = (_chart(B, "scatter", "VAN en fonction du taux d'actualisation (M MAD)", [dict(name="VAN", categories=f"='Sensibilite'!$A${n1+1}:$A${n2+1}", values=f"='Sensibilite'!$B${n1+1}:$B${n2+1}", line={"color": GREEN, "width": 2.25}, marker={"type": "circle", "size": 5, "fill": {"color": GREEN}})], legend=None, size=(560, 300), xname="Taux", sub="straight_with_markers"))
    chn.set_x_axis({"name": "Taux", "label_position": "low", "num_format": "0%", "num_font": {"size": 8}, "min": 0.04, "max": 0.16}); chn.set_y_axis({"num_font": {"size": 8}, "major_gridlines": {"visible": True, "line": {"color": "#E2E8F0"}}}); ws.insert_chart(r0, 7, chn)
    t1, t2 = POS["tornado"]
    ch = _chart(B, "bar", "Tornado : VAN selon variation de chaque variable (MAD)", [dict(name="Hypothèse défavorable", categories=f"='Sensibilite'!$A${t1+1}:$A${t2+1}", values=f"='Sensibilite'!$C${t1+1}:$C${t2+1}", fill={"color": RED}), dict(name="Hypothèse favorable", categories=f"='Sensibilite'!$A${t1+1}:$A${t2+1}", values=f"='Sensibilite'!$E${t1+1}:$E${t2+1}", fill={"color": GREEN})], size=(560, 320), yfmt='#,##0,,"M"')
    ch.set_y_axis({"reverse": True, "label_position": "low", "num_font": {"size": 8}}); ch.set_x_axis({"num_format": '#,##0,,"M"', "num_font": {"size": 8}, "major_gridlines": {"visible": True, "line": {"color": "#E2E8F0"}}}); ws.insert_chart(r0 + 16, 0, ch)
    fr = POS["fin_rows"]; per2 = f"='Financement'!${cn(20)}${fr['per']+1}:${cn(29)}${fr['per']+1}"; ds_ = f"='Financement'!${cn(20)}${fr['dscr']+1}:${cn(29)}${fr['dscr']+1}"
    ch = _chart(B, "column", "DSCR par année d'exploitation vs covenant", [dict(name="DSCR", categories=per2, values=ds_, fill={"color": CYAN}, data_labels={"value": True, "num_format": "0.00", "font": {"size": 8}})], legend="bottom", size=(560, 320))
    ws.write(80, 0, "Données du graphique DSCR (seuil du covenant)", F("sec")); [ws.write(80, c, "", F("sec")) for c in range(1, 11)]
    for k in range(10): ws.write_formula(81, 1 + k, "=Seuil_DSCR", F("link", "0.00"))
    ws.write(81, 0, "Seuil DSCR", F("txt"))
    ln = B.wb.add_chart({"type": "line"}); ln.add_series({"name": "Covenant minimal", "categories": per2, "values": "='Dash_Financier'!$B$82:$K$82", "line": {"color": RED, "width": 2, "dash_type": "dash"}})
    ch.combine(ln); ch.set_legend({"position": "bottom", "font": {"size": 8}})
    ws.insert_chart(r0 + 16, 7, ch)
    h1, h2 = POS["mc_hist"]
    ch = _chart(B, "column", "Distribution de la VAN – Monte Carlo (effectifs par classe de 2,5 M MAD)", [dict(name="Effectif", categories=f"='Monte_Carlo'!$L${h1+1}:$L${h2+1}", values=f"='Monte_Carlo'!$M${h1+1}:$M${h2+1}", fill={"color": BLUE}, gap=20)], legend=None, size=(1120, 300), xname="Borne inférieure de classe (M MAD)")
    ws.insert_chart(r0 + 33, 0, ch)


def build_dash_proj(B, R):
    ws = B.sheet("Dash_Projet", "Tableau de bord projet : délais, coûts et avancement", "Indicateurs EVM, prévisions d'achèvement et répartition du budget.", ORANGE, [12] * 18)
    F = B.F
    _cards(B, ws, 3, [("PV (M MAD)", "=EV_PV/1000000", "0.0"), ("EV (M MAD)", "=EV_EV/1000000", "0.0"), ("AC (M MAD)", "=EV_AC/1000000", "0.0"), ("CV (M MAD)", "=EV_CV/1000000", "0.0"), ("SV (M MAD)", "=EV_SV/1000000", "0.0"), ("TCPI (BAC)", "=TCPI_BAC", "0.00"),
                      ("Durée baseline (sem.)", "=T_Base", "0"), ("Fin prévue (sem.)", "=T_Prev", "0"), ("Activités critiques", "=N_Crit", "0"), ("P(fin ≤ 78 sem.)", "=PERT_p78", "0.0%"), ("Durée PERT μ (sem.)", "=PERT_mu", "0.0"), ("Écart-type σ (sem.)", "=PERT_sd", "0.0")])
    cr = POS["curve_rows"]; rg = lambda c: f"='EVM_Mensuel'!${c}${cr[0]+1}:${c}${cr[1]+1}"
    r0 = 10
    ws.insert_chart(r0, 0, _chart(B, "line", "CPI et SPI mensuels (seuil d'attention 0,95)", [dict(name="CPI", categories=rg("X"), values=rg("AB"), line={"color": BLUE, "width": 2.25}, marker={"type": "circle", "size": 5}), dict(name="SPI", categories=rg("X"), values=rg("AC"), line={"color": ORANGE, "width": 2.25}, marker={"type": "square", "size": 5})], xname="Mois", size=(560, 300), yfmt="0.00"))
    # tableau EAC
    t0 = r0 + 16; ws.write(t0 - 1, 7, "Prévisions à l'achèvement (MAD)", F("sec")); [ws.write(t0 - 1, c, "", F("sec")) for c in range(8, 12)]
    ws.write(t0, 7, "Méthode", F("h")); ws.merge_range(t0, 8, t0, 9, "EAC", F("h")); ws.merge_range(t0, 10, t0, 11, "VAC = BAC − EAC", F("h"))
    for i, (l, nm) in enumerate([("BAC / CPI (typique)", "EAC_typ"), ("AC + BAC − EV (atypique)", "EAC_aty"), ("AC + (BAC − EV)/(CPI×SPI)", "EAC_cs"), ("Ré-estimation ascendante (retenue)", "EAC_bu")]):
        rr = t0 + 1 + i; ws.write(rr, 7, l, F("txt")); ws.merge_range(rr, 8, rr, 9, "", F("calc", "#,##0")); ws.write_formula(rr, 8, f"={nm}", F("link", "#,##0", bold=(nm == "EAC_bu"))); ws.merge_range(rr, 10, rr, 11, "", F("calc", "#,##0")); ws.write_formula(rr, 10, f"=EV_BAC-{nm}", F("calc", "#,##0"))
    ws.set_column(7, 7, 38)
    ch = _chart(B, "column", "Estimations à l'achèvement (EAC) par méthode (M MAD)", [dict(name="MAD", categories=f"='Dash_Projet'!$H${t0+2}:$H${t0+5}", values=f"='Dash_Projet'!$I${t0+2}:$I${t0+5}", fill={"color": CYAN}, data_labels={"value": True, "num_format": '#,##0.0,,"M"', "font": {"size": 8}})], legend=None, size=(560, 300), yfmt='#,##0,,"M"')
    ch.set_y_axis({"min": 0, "num_format": '#,##0,,"M"', "num_font": {"size": 8}, "major_gridlines": {"visible": True, "line": {"color": "#E2E8F0"}}}); ws.insert_chart(t0 + 7, 7, ch)
    p1, p2 = POS["phase_rows"]
    ch = _chart(B, "bar", "Budget par phase du cycle de vie (MAD)", [dict(name="Budget", categories=f"='WBS_CBS'!$A${p1+1}:$A${p2}", values=f"='WBS_CBS'!$E${p1+1}:$E${p2}", fill={"color": BLUE}, data_labels={"value": True, "num_format": '#,##0.0,,"M"', "font": {"size": 8}})], legend=None, size=(560, 300), yfmt='#,##0,,"M"')
    ch.set_y_axis({"reverse": True, "num_font": {"size": 8}}); ws.insert_chart(t0, 0, ch)
    ws.write(t0 + 24, 0, "Chemin critique (baseline) : voir feuille Echeancier (colonne Crit.) ; Gantt : feuille Gantt.", F("note"))


def build_dash_risk(B, R):
    ws = B.sheet("Dash_Risques", "Tableau de bord des risques", "Exposition (EMV), niveaux de risque, top 10 et couverture par la contingence.", RED, [12] * 18)
    F = B.F
    _cards(B, ws, 3, [("EMV inhérente (M MAD)", "=EMV_Inh/1000000", "0.0"), ("EMV résiduelle (M MAD)", "=EMV_Res/1000000", "0.0"), ("Contingence (M MAD)", "=Contingence/1000000", "0.0"), ("Contingence restante (M MAD)", "=Cont_Rest/1000000", "0.0"), ("Contingence P80 requise (M MAD)", "=MC_cont80/1000000", "0.0"), ("P(VAN < 0)", "=MC_pneg", "0%")])
    e1, e2, r1, r2 = POS["risk"]; c1, c2, cc0 = POS["risk_cat"]
    ch = _chart(B, "column", "EMV par catégorie : inhérente vs résiduelle (MAD)", [dict(name="EMV inhérente", categories=f"='Risques'!${cn(cc0)}${c1+1}:${cn(cc0)}${c2+1}", values=f"='Risques'!${cn(cc0+1)}${c1+1}:${cn(cc0+1)}${c2+1}", fill={"color": RED}), dict(name="EMV résiduelle", categories=f"='Risques'!${cn(cc0)}${c1+1}:${cn(cc0)}${c2+1}", values=f"='Risques'!${cn(cc0+2)}${c1+1}:${cn(cc0+2)}${c2+1}", fill={"color": GREEN})], size=(560, 300), yfmt='#,##0.0,,"M"')
    ws.insert_chart(7, 0, ch)
    # niveaux
    ws.write(7, 10, "Répartition par niveau", F("sec")); [ws.write(7, c, "", F("sec")) for c in (11, 12, 13)]
    for j, t in enumerate(["Niveau", "Inhérent", "Résiduel"]): ws.write(8, 10 + j, t, F("h"))
    for i, lv in enumerate(["Critique", "Majeur", "Modéré", "Faible"]):
        rr = 9 + i; ws.write(rr, 10, lv, F("txt")); ws.write_formula(rr, 11, f'=COUNTIF(Risques!$AB${e1}:$AB${e2},K{rr+1})', F("calc", "0"))
        ws.write_formula(rr, 12, f'=COUNTIFS(Risques!$Y${e1}:$Y${e2},">="&{[15, 12, 6, 0][i]}' + (f',Risques!$Y${e1}:$Y${e2},"<"&{[99, 15, 12, 6][i]}' if True else "") + ")", F("calc", "0"))
    ws.set_column(10, 10, 14)
    # couverture
    ws.write(15, 10, "Couverture par la contingence (MAD)", F("sec")); [ws.write(15, c, "", F("sec")) for c in (11, 12, 13)]
    cov = [("EMV résiduelle", "=EMV_Res"), ("Contingence restante", "=Cont_Rest"), ("Contingence P80 requise", "=MC_cont80"), ("Contingence prévue", "=Contingence")]
    for i, (l, fo) in enumerate(cov): ws.write(16 + i, 10, l, F("txt")); ws.merge_range(16 + i, 11, 16 + i, 12, "", F("calc", "#,##0")); ws.write_formula(16 + i, 11, fo, F("link", "#,##0", bold=True))
    ch = _chart(B, "column", "Repères de coût final (M MAD) : BAC, baseline, EAC, P50/P80/P90 Monte Carlo", [dict(name="MAD", categories="='Dash_Risques'!$A$57:$A$63", values="='Dash_Risques'!$B$57:$B$63", fill={"color": ORANGE}, data_labels={"value": True, "num_format": '#,##0.0,,"M"', "font": {"size": 8}})], legend=None, size=(560, 300), yfmt='#,##0,,"M"')
    ws.insert_chart(23, 0, ch)
    ws.write(55, 0, "Données du graphique (repères de coût)", F("sec")); ws.write(55, 1, "", F("sec"))
    for i, (l, nm) in enumerate([("BAC", "PMB"), ("EAC ascendant", "EAC_bu"), ("Baseline + contingence", "BaseCout"), ("MC coût P50", "MC_c50"), ("MC coût P80", "MC_c80"), ("MC coût P90", "MC_c90"), ("Enveloppe de financement", "Enveloppe")]):
        ws.write(56 + i, 0, l, F("txt")); ws.write_formula(56 + i, 1, f"={nm}", F("link", "#,##0"))
    # top 10
    t0 = 23; ws.write(t0 - 1, 10, "Top 10 des risques (par EMV inhérente)", F("sec")); [ws.write(t0 - 1, c, "", F("sec")) for c in range(11, 18)]
    for j, (t, c0, c1_) in enumerate([("Rang", 10, 10), ("Id", 11, 11), ("Risque", 12, 15), ("Score", 16, 16), ("EMV inh. (MAD)", 17, 17)]):
        (ws.merge_range(t0, c0, t0, c1_, t, F("h")) if c1_ > c0 else ws.write(t0, c0, t, F("h")))
    ws.set_column(11, 11, 8)
    for k in range(1, 11):
        rr = t0 + k; m = f"MATCH({k},Risques!$Z${e1}:$Z${e2},0)"
        ws.write(rr, 10, k, F("calc", "0")); ws.write_formula(rr, 11, f"=INDEX(Risques!$A${e1}:$A${e2},{m})", F("calc")); ws.merge_range(rr, 12, rr, 15, "", F("txt", font_size=9)); ws.write_formula(rr, 12, f"=INDEX(Risques!$B${e1}:$B${e2},{m})", F("txt", font_size=9))
        ws.write_formula(rr, 16, f"=INDEX(Risques!$X${e1}:$X${e2},{m})", F("calc", "0")); ws.write_formula(rr, 17, f"=INDEX(Risques!$V${e1}:$V${e2},{m})", F("calc", "#,##0")); ws.set_row(rr, 26)
    ws.conditional_format(t0 + 1, 16, t0 + 10, 16, {"type": "cell", "criteria": ">=", "value": 15, "format": B.f(bg_color="#FECACA", bold=True)})
