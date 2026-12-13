"""Système d'alertes et de recommandations À RÈGLES DÉTERMINISTES (aucune IA générative, aucun apprentissage).

Chaque règle compare un indicateur calculé à deux seuils (attention / critique). La même table de règles alimente
l'onglet Alertes du classeur Excel (formules équivalentes via la colonne `xl`), l'application Dash, le PowerPoint et le rapport.
Convention : mode « lower » = mauvais quand la valeur est inférieure au seuil ; « upper » = mauvais quand elle est supérieure
(comparaisons strictes : v < seuil ou v > seuil).
"""
import numpy as np, pandas as pd
from .config import THRESHOLDS as T, CONTINGENCY
from . import dataset as ds

# (id, domaine PMBOK, libellé, mode, seuil attention, seuil critique, format, expression Excel, recommandation)
RULES = [
 ("AL01", "Coûts", "CPI (indice de performance des coûts)", "lower", T["cpi_warn"], T["cpi_crit"], "0.00", "EV_CPI", "Analyser les dépassements lot par lot, geler les engagements non essentiels, renégocier les lots non encore attribués."),
 ("AL02", "Échéancier", "SPI (indice de performance des délais)", "lower", T["spi_warn"], T["spi_crit"], "0.00", "EV_SPI", "Revoir le chemin critique ; envisager fast-tracking ou crashing des activités à plus faible coût marginal."),
 ("AL03", "Coûts", "EAC / BAC − 1 (dépassement prévisionnel)", "upper", T["eac_over_bac_warn"], T["eac_over_bac_crit"], "0.0%", "EAC_sur_BAC", "Plan correctif chiffré et validation du CODIR avant tout déblocage de contingence."),
 ("AL04", "Coûts", "Contingence consommée (EAC − BAC) / contingence", "upper", T["contingency_burn_warn"], 1.0, "0.0%", "Cont_Util/Contingence", "Gouverner la contingence : toute utilisation passe par une demande de changement ; envisager la réserve de management."),
 ("AL05", "Échéancier", "Retard prévisionnel de fin (semaines)", "upper", 2.0, 6.0, "0.0", "Retard_Prev", "Traiter en priorité les causes du retard (permis, purges de sol) et renégocier les jalons contractuels."),
 ("AL06", "Échéancier", "Probabilité de terminer dans les 78 semaines (PERT)", "lower", 0.5, 0.2, "0.0%", "PERT_p78", "Ne pas s'engager sur 78 semaines : annoncer une date P80 et prévoir une réserve de délai."),
 ("AL07", "Coûts", "TCPI (sur BAC) : performance requise pour finir au budget", "upper", 1.05, 1.10, "0.00", "TCPI_BAC", "Un TCPI > 1,10 est irréaliste : réviser le budget (EAC) plutôt que de promettre un rattrapage."),
 ("AL08", "Risques", "Risques résiduels de score ≥ seuil critique", "upper", 0, 3, "0", "N_RisqCritRes", "Revoir les plans de réponse des risques critiques et nommer un responsable pour chacun."),
 ("AL09", "Risques", "EMV résiduelle / contingence restante", "upper", 0.7, 1.0, "0.00", "EMV_Res/Cont_Rest", "L'exposition attendue dépasse la contingence disponible : renforcer la contingence ou transférer des risques (assurance, forfait)."),
 ("AL10", "Financement", "DSCR minimal (couverture du service de la dette)", "lower", 1.30, T["dscr_min"], "0.00", "DSCRmin", "Renégocier le différé ou l'échéancier de la dette ; vérifier le covenant avec la banque."),
 ("AL11", "Rentabilité", "VAN / CAPEX (scénario actif)", "lower", 0.05, 0.0, "0.0%", "VAN_Sel/CAPEX_Sel", "Revoir le dimensionnement, les loyers ou le CAPEX ; la VAN doit rester positive sous stress."),
 ("AL12", "Risques", "Probabilité de VAN négative (Monte Carlo)", "upper", 0.30, 0.50, "0.0%", "MC_pneg", "Réduire l'incertitude (contrats à prix ferme, pré-commercialisation) avant l'engagement financier final."),
 ("AL13", "Coûts", "P(coût final > baseline avec contingence) (Monte Carlo)", "upper", 0.20, 0.40, "0.0%", "MC_pbase", "Relever la contingence au niveau P80 ou réduire le périmètre."),
 ("AL14", "Qualité", "Taux de conformité au premier contrôle", "lower", 0.95, 0.90, "0.0%", "TauxConf", "Renforcer l'autocontrôle et les points d'arrêt sur les lots les moins conformes (voir Pareto)."),
 ("AL15", "Qualité", "Capabilité Cpk de la résistance du béton", "lower", 1.33, 1.0, "0.00", "Cpk", "Revoir la formulation et la mise en œuvre du béton ; surveiller la carte de contrôle I-MR."),
 ("AL16", "Parties prenantes", "Écart moyen d'engagement (souhaité − actuel)", "upper", 0.8, 1.5, "0.00", "EcartEngagement", "Plan d'engagement ciblé pour les parties prenantes à écart ≥ 2 (rencontres, reporting dédié)."),
 ("AL17", "Intégration", "Contingence absorbée par les changements approuvés", "upper", 0.30, 0.60, "0.0%", "Chg_PctCont", "Resserrer le contrôle intégré des modifications ; arbitrer au CCB avant approbation."),
 ("AL18", "Qualité", "Coût de non-qualité / dépenses réelles", "upper", 0.03, 0.06, "0.0%", "COQ_NC_pct", "Investir en prévention (formation, plans qualité) pour réduire les défaillances internes et externes."),
]
LEVELS = ["OK", "ATTENTION", "CRITIQUE"]


def status(v, mode, warn, crit):
    if mode == "lower": return "CRITIQUE" if v < crit else ("ATTENTION" if v < warn else "OK")
    return "CRITIQUE" if v > crit else ("ATTENTION" if v > warn else "OK")


def values(R):
    """Valeurs des indicateurs (scénario central pour les indicateurs financiers)."""
    e, c, ev = R["evm"], R["ind"]["Central"], R["evm"]
    chg_ok = sum(x[3] for x in ds.CHANGES if x[5] == "Approuvé")
    cf = R["conf"]; stk = R["stake"]; rk = R["risks"]
    return {
     "AL01": e["CPI"], "AL02": e["SPI"], "AL03": e["EAC_selected"] / e["BAC"] - 1, "AL04": e["contingency_used"] / CONTINGENCY,
     "AL05": R["state"]["T_forecast"] - R["T"], "AL06": R["pert"]["p_on_time"], "AL07": e["TCPI_BAC"], "AL08": float((rk.score_res >= T["risk_critical_score"]).sum()),
     "AL09": float(rk.emv_res.sum() / e["contingency_left"]), "AL10": c["dscr_min"], "AL11": c["npv"] / c["capex"], "AL12": R["mc"]["p_npv_neg"],
     "AL13": R["mc"]["p_cost_gt_baseline"], "AL14": float(cf.conformes.sum() / cf.inspections.sum()), "AL15": R["imr"]["cpk"], "AL16": float(stk.gap.mean()),
     "AL17": chg_ok / CONTINGENCY, "AL18": R["coq"]["failure_pct_of_ac"]}


def evaluate(R):
    v = values(R); rows = []
    for (rid, dom, lab, mode, w, c, fmt, xl, reco) in RULES:
        s = status(v[rid], mode, w, c)
        rows.append(dict(id=rid, domain=dom, indicator=lab, value=float(v[rid]), mode=mode, warn=w, crit=c, fmt=fmt, status=s, recommendation=reco if s != "OK" else "Aucune action : indicateur dans la cible."))
    df = pd.DataFrame(rows); df["rank"] = df.status.map({"CRITIQUE": 0, "ATTENTION": 1, "OK": 2})
    return df.sort_values(["rank", "id"]).reset_index(drop=True)
