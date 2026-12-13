"""Audit des documents d'origine : reproduction des calculs (cas 5 M DH) et liste des anomalies."""
import numpy as np, pandas as pd
from scipy.optimize import brentq

CF0 = np.array([-5e6, 1.2e6, 1.35e6, 1.5e6, 1.5e6, 1.5e6])
def npv(r, cf): return float(sum(c / (1 + r) ** t for t, c in enumerate(cf)))
def irr(cf): return brentq(lambda r: npv(r, cf), -0.5, 1.0)

def original_case():
    cf = CF0; r = 0.10; dis = np.array([c / (1 + r) ** t for t, c in enumerate(cf)]); cum = cf.cumsum(); cumd = dis.cumsum()
    pb = 3 + 950000 / 1.5e6; dpb = 4 + (-cumd[4]) / dis[5]
    res = dict(npv=npv(r, cf), irr=irr(cf), payback=pb, payback_disc=dpb, pi=1 + npv(r, cf) / 5e6, cum=cum, disc=dis, cumd=cumd,
               margin_pct=npv(r, cf) / 5e6)
    BAC = 5e6; PV = BAC * 6 / 18; EV = PV * 0.9; AC = PV * 1.05
    cpi, spi = EV / AC, EV / PV
    res["evm"] = dict(BAC=BAC, PV=PV, EV=EV, AC=AC, CV=EV - AC, SV=EV - PV, CPI=cpi, SPI=spi, EAC_typical=BAC / cpi, EAC_atypical=AC + BAC - EV,
                      EAC_cpi_spi=AC + (BAC - EV) / (cpi * spi), TCPI=(BAC - EV) / (BAC - AC), VAC=BAC - BAC / cpi)
    return res

def sensitivity_corrected():
    cf = CF0.copy(); out = []
    def add(name, c, r, doc_van, doc_tri):
        out.append(dict(scenario=name, van=npv(r, c), tri=irr(c), doc_van=doc_van, doc_tri=doc_tri))
    add("Cas de base", cf, .10, 289486, .122)
    c = cf.copy(); c[0] = -5.5e6; add("CAPEX +10 %", c, .10, -210514, .091)
    c = cf.copy(); c[1:] *= .9; add("Flux annuels −10 %", c, .10, -42300, .097)
    add("Taux d'actualisation 12 %", cf, .12, -68200, None)
    c = cf.copy(); c[1:] *= 1.1; add("Flux +10 %", c, .10, 614280, .148)
    c = cf.copy(); c[0] = -5833333; add("EAC EVM (+16,7 % de CAPEX)", c, .10, -544000, .075)
    df = pd.DataFrame(out); df["ecart_van"] = df.van - df.doc_van; df["status"] = np.where(df.ecart_van.abs() < 2000, "Exact", "Erroné")
    return df

ANOMALIES = [  # id, gravité, document, constat, correction
("A01", "Critique", "PPTX d.3 / DOCX §1.1 / calculs", "Trois budgets incompatibles : 8–12 M€ (diapo 3), 5–12 M DH (rapport §1.1) et 5 M DH dans tous les calculs (VAN, EVM). 5 M DH pour 15 000 m² = 333 DH/m², soit environ 10 fois sous le coût de construction d'un entrepôt.", "Budget rebasé à 80 M DH (BAC) + 8 M DH de contingence = 88 M DH (≈ 8,1 M€, cohérent avec 8–12 M€) ; le cas 5 M DH est conservé et audité à part."),
("A02", "Critique", "DOCX §3.4 (tableau de sensibilité)", "3 VAN sur 6 sont fausses : flux −10 % → −239 463 DH (et non −42 300) ; taux 12 % → la VAN reste positive, +19 728 DH (et non −68 200 « non rentable ») ; flux +10 % → +818 435 DH (et non +614 280). Les 5 TRI des scénarios dérivés sont inexacts (9,1 / 9,7 / 14,8 / 7,5 % affichés contre 8,5 / 8,2 / 16,0 / 6,4 % exacts).", "Recalcul exact (voir feuille Audit) ; le point mort du CAPEX est +5,79 %, celui des flux −5,47 %."),
("A03", "Majeure", "PPTX d.18 / DOCX §2.1", "Chronologie incohérente : l'investissement de 5 M DH est placé à l'année 0 alors que le chantier dure 18 mois ; le flux de l'année 1 est donc perçu avant la livraison de l'entrepôt.", "Modèle à décaissements mensuels (courbe en S) puis flux d'exploitation décalés de la date de mise en service."),
("A04", "Majeure", "DOCX §2.1 / PPTX d.18", "Les flux annuels (1,2 → 1,5 M DH) sont donnés sans construction : pas de chiffre d'affaires, de charges, d'amortissement, d'impôt, de BFR ni de valeur résiduelle ; le Free Cash Flow n'est pas démontré.", "Compte d'exploitation prévisionnel complet (revenus, opex, IS 20 %, BFR, valeur résiduelle) et Free Cash Flow."),
("A05", "Majeure", "PPTX d.8 vs d.18", "Horizon d'analyse « 10 ans » (diapo 8) contre 5 ans dans les calculs (diapo 18, rapport) ; ROI cible « 15–20 % sur 5 ans » non défini et incompatible avec le ROI calculé (41 % cumulé sur 5 ans).", "Horizon unique de 10 ans + valeur résiduelle ; ROI, ROIC et délai de récupération actualisé définis explicitement."),
("A06", "Majeure", "DOCX §2.1 / §3.1", "Seul le délai de récupération simple (3,63 ans) est donné ; le délai actualisé (4,69 ans) et l'indice de profitabilité (1,058) sont absents ; le WACC de 10 % est « estimé » sans calcul.", "WACC calculé par le MEDAF (Ke) et le coût de la dette après impôt ; DRCI et IP ajoutés."),
("A07", "Majeure", "PPTX d.19 / DOCX §2.2", "EVM : une seule formule d'EAC (BAC/CPI) ; EV et AC dérivées de PV par des coefficients (×0,90 ; ×1,05) au lieu d'un avancement physique ; PV calculée linéairement (M6/M18) au lieu de la courbe en S ; TCPI et variantes d'EAC absents.", "EVM construit lot par lot (40 activités), PV selon la courbe en S, 4 variantes d'EAC, TCPI et seuils d'alerte."),
("A08", "Moyenne", "DOCX §2.4 vs PPTX d.8", "Deux structures de CAPEX incompatibles : 45/25/20/10 % (diapo 8) contre 50/30/10/10 % (rapport).", "CBS unique : études & PM 8,5 %, gros œuvre 45 %, second œuvre 18,5 %, équipements 28 % du budget de lots + contingence 10 %."),
("A09", "Moyenne", "PPTX d.11 vs DOCX §2.3", "Deux matrices de risques différentes (qualitative en diapo 11 ; probabilités chiffrées dans le rapport) ; le « Dépassement CAPEX » est à la fois un risque et une conséquence ; aucun calcul d'exposition.", "Registre unique de 25 risques (P×I, EMV, risque résiduel) et simulation Monte Carlo."),
("A10", "Moyenne", "PPTX d.14 vs d.15", "Cadres réglementaires mélangés : PLU, ICPE, Natura 2000, PPSPS, DO (France) en diapo 14 ; loi 12-03, loi 65-99, DOC, Rokhas (Maroc) en diapo 15.", "Cadre marocain unique (Rokhas, loi 12-03, loi 65-99, DOC art. 769, RPS 2000, Protection civile)."),
("A11", "Mineure", "PPTX d.3", "Libellé « 18 M » pour la durée (au lieu de 18 mois) ; pieds de page 2025/2026 incohérents (d.13, d.16, d.21) ; titre du rapport « DECONSTRUCTION » (espace manquant).", "Corrigé dans les nouveaux livrables."),
("A12", "Mineure", "PPTX d.19 / DOCX", "Terminologie IPC/IPD au lieu des acronymes PMBOK CPI/SPI ; l'« écart planning » SV est exprimé en DH sans équivalent en semaines.", "CPI/SPI (IPC/IPD en français) et durée à terminaison (EDAC) ajoutés."),
("A13", "Mineure", "DOCX §3.1", "« Standards du secteur immobilier logistique (< 5 ans) » : affirmation non sourcée ; l'impact d'un dépassement EVM sur la VAN est présenté comme une conséquence directe sans modèle.", "Seuils paramétrables et justifiés ; lien EVM→VAN modélisé par le CAPEX final."),
]
